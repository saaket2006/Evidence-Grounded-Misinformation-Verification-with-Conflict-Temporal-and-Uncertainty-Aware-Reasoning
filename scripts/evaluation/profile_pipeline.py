"""Reusable stage-wise latency profiler for MisinformationVerifier.

Adapted from the Phase 3.4.1 scratch profiler using repo-relative paths and
CLI arguments without modifying tracked pipeline code.

Required offline environment variables when running without network access:
    HF_HUB_OFFLINE=1
    TRANSFORMERS_OFFLINE=1
"""

import argparse
from collections import defaultdict
import json
from pathlib import Path
import sys
import time
from typing import Any, Dict, List

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))


def load_claims(path: Path) -> List[str]:
    with open(path, "r", encoding="utf-8") as f:
        return [json.loads(line)["claim"] for line in f if line.strip()]


def profile_profile(profile_name: str, split_paths: Dict[str, Path]) -> Dict[str, Any]:
    from scripts.evaluation.provenance import build_provenance_record
    from src.pipeline.lifecycle import reset_model_cache
    from src.pipeline.verifier import MisinformationVerifier
    from src.utils.config import load_config

    reset_model_cache()
    t0 = time.perf_counter()
    verifier = MisinformationVerifier(config_path=profile_name)
    cold_init_s = round(time.perf_counter() - t0, 4)
    t1 = time.perf_counter()
    verifier.warm_up()
    warmup_s = round(time.perf_counter() - t1, 4)

    cfg = load_config(profile_name)
    out: Dict[str, Any] = {
        "provenance": build_provenance_record(
            experiment_id=f"stage_profile_{profile_name}",
            profile=profile_name,
            config=cfg,
            datasets={k: str(v).replace("\\", "/") for k, v in split_paths.items()},
            script_path="scripts/evaluation/profile_pipeline.py",
            scope="diagnostic_profile",
        ),
        "cold_init_s": cold_init_s,
        "warmup_s": warmup_s,
        "splits": {},
    }

    for sname, spath in split_paths.items():
        claims = load_claims(spath)
        v = MisinformationVerifier(config_path=profile_name)
        v.warm_up()
        timings: Dict[str, float] = defaultdict(float)

        orig_ret = v._retrieve_candidates_multi
        orig_seg = v.evidence_segmenter.segment_passages
        orig_rerank = v.reranker.rerank
        orig_nli = v.nli_classifier.evaluate_passages

        def wrap(name, fn):
            def inner(*args, **kwargs):
                ts = time.perf_counter()
                res = fn(*args, **kwargs)
                timings[name] += time.perf_counter() - ts
                return res
            return inner

        v._retrieve_candidates_multi = wrap("retrieval", orig_ret)
        v.evidence_segmenter.segment_passages = wrap("segmentation", orig_seg)
        v.reranker.rerank = wrap("reranking", orig_rerank)
        v.nli_classifier.evaluate_passages = wrap("nli", orig_nli)

        wall0 = time.perf_counter()
        for c in claims:
            v.verify(c)
        wall_s = time.perf_counter() - wall0

        n = len(claims)
        out["splits"][sname] = {
            "num_claims": n,
            "e2e_wall_s": round(wall_s, 4),
            "e2e_per_claim_ms": round((wall_s / n) * 1000.0, 2) if n else 0.0,
            "stages_s": {k: round(val, 4) for k, val in timings.items()},
        }
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description="Profile verification pipeline stages")
    parser.add_argument("--profiles", nargs="+", default=["default", "expanded"])
    parser.add_argument("--dev_path", type=str, default="data/processed/dev.jsonl")
    parser.add_argument("--test_path", type=str, default="data/processed/test.jsonl")
    parser.add_argument("--output", type=str, default="results/audits/stage_profile.json")
    args = parser.parse_args()

    split_paths = {"dev": Path(args.dev_path), "test": Path(args.test_path)}
    payload = {prof: profile_profile(prof, split_paths) for prof in args.profiles}
    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"Saved stage profile to {out_path}")


if __name__ == "__main__":
    main()
