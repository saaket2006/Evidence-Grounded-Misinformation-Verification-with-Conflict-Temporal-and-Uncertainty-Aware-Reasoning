"""Reusable retrieval evaluation across registered configuration profiles.

Adapted from the Phase 3.3.4/3.4.4 scratch evaluation script with repo-relative
defaults, CLI arguments, and full provenance metadata.

Required offline environment variables when running without network access:
    HF_HUB_OFFLINE=1
    TRANSFORMERS_OFFLINE=1
"""

import argparse
import json
import math
from pathlib import Path
import sys
import time
from typing import Any, Dict, List, Optional, Set

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))


def load_jsonl(path: Path) -> List[Dict[str, Any]]:
    with open(path, "r", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def normalize_gold_sets(item: Dict[str, Any], alias_map: Optional[Dict[str, str]] = None) -> List[Set[str]]:
    raw_sets = item.get("evidence_sets")
    sets_list = (
        [list(s) for s in raw_sets if s]
        if raw_sets is not None
        else ([list(item.get("evidence_ids", []))] if item.get("evidence_ids") else [])
    )
    if alias_map:
        from src.evaluation.metrics import canonicalize_doc_ids

        return [set(canonicalize_doc_ids(s, alias_map)) for s in sets_list if s]
    return [set(s) for s in sets_list if s]


def compute_ndcg_at_k(
    gold_sets_list: List[List[Set[str]]],
    retrieved_list: List[List[str]],
    k: int = 5,
) -> float:
    ndcgs = []
    for gsets, ret in zip(gold_sets_list, retrieved_list):
        if not gsets:
            continue
        best = 0.0
        top_k = ret[:k]
        for gs in gsets:
            if not gs:
                continue
            dcg = sum(1.0 / math.log2(r + 1) for r, d in enumerate(top_k, 1) if d in gs)
            idcg = sum(1.0 / math.log2(r + 1) for r in range(1, min(len(gs), k) + 1))
            val = dcg / idcg if idcg > 0 else 0.0
            if val > best:
                best = val
        ndcgs.append(best)
    return round(sum(ndcgs) / len(ndcgs), 4) if ndcgs else 0.0


def evaluate_profile(
    profile_name: str,
    split_paths: Dict[str, Path],
    use_aliases: bool,
) -> Dict[str, Any]:
    from scripts.evaluation.provenance import build_provenance_record
    from src.evaluation.metrics import canonicalize_doc_ids, compute_retrieval_metrics, extract_document_ids
    from src.pipeline.verifier import MisinformationVerifier
    from src.utils.config import load_config

    cfg = load_config(profile_name)
    verifier = MisinformationVerifier(config=cfg)
    verifier.warm_up()
    cm = verifier.corpus_manager
    corpus_ids = set(cm.doc_map.keys()) if cm else set()
    alias_map = cm.get_alias_to_canonical() if (cm and use_aliases) else None

    result: Dict[str, Any] = {
        "provenance": build_provenance_record(
            experiment_id=f"retrieval_eval_{profile_name}",
            profile=profile_name,
            config=cfg,
            datasets={k: str(v).replace("\\", "/") for k, v in split_paths.items()},
            script_path="scripts/evaluation/eval_retrieval_profiles.py",
            scope="research_evaluation",
        ),
        "alias_aware": use_aliases,
        "corpus_docs": len(cm) if cm else 0,
        "splits": {},
    }

    for sname, spath in split_paths.items():
        items = load_jsonl(spath)
        verif = [it for it in items if it.get("label") != "INSUFFICIENT_EVIDENCE" and normalize_gold_sets(it)]
        in_corpus_ids: List[str] = []
        cand_lists: List[List[str]] = []
        final_lists: List[List[str]] = []
        seg_counts: List[int] = []
        t_ret = 0.0
        t_rerank = 0.0

        for it in verif:
            q = it["claim"]
            gsets = normalize_gold_sets(it, alias_map)
            if any(gs.issubset(corpus_ids) for gs in gsets):
                in_corpus_ids.append(it["id"])

            t0 = time.perf_counter()
            cands = verifier._retrieve_candidates(q)
            t_ret += time.perf_counter() - t0
            segs = verifier.evidence_segmenter.segment_passages(cands)
            seg_counts.append(len(segs))

            t1 = time.perf_counter()
            rr = verifier.reranker.rerank(q, segs, top_k=verifier.top_k_evidence)
            t_rerank += time.perf_counter() - t1

            cand_lists.append(extract_document_ids(cands))
            final_lists.append(extract_document_ids(rr))

        def summarize(idxs: List[int]) -> Dict[str, Any]:
            sub = [verif[i] for i in idxs]
            gold_raw = [
                it.get("evidence_sets") if it.get("evidence_sets") is not None else [it.get("evidence_ids", [])]
                for it in sub
            ]
            gsets = [normalize_gold_sets(it, alias_map) for it in sub]
            c_sub = [cand_lists[i] for i in idxs]
            f_sub = [final_lists[i] for i in idxs]
            m20 = compute_retrieval_metrics(gold_raw, c_sub, k=20, alias_to_canonical=alias_map)
            m5 = compute_retrieval_metrics(gold_raw, f_sub, k=5, alias_to_canonical=alias_map)
            m5["ndcg@5"] = compute_ndcg_at_k(gsets, [canonicalize_doc_ids(x, alias_map) if alias_map else x for x in f_sub], k=5)
            m5["candidate_recall@20"] = m20["recall@20"]
            return m5

        all_idxs = list(range(len(verif)))
        incorp_set = set(in_corpus_ids)
        incorp_idxs = [i for i, it in enumerate(verif) if it["id"] in incorp_set]

        result["splits"][sname] = {
            "verifiable_claims": len(verif),
            "in_corpus_complete": len(incorp_idxs),
            "avg_segmented_passages": round(sum(seg_counts) / len(seg_counts), 2) if seg_counts else 0.0,
            "retrieval_time_s": round(t_ret, 3),
            "rerank_time_s": round(t_rerank, 3),
            "full_split": summarize(all_idxs),
            "in_corpus": summarize(incorp_idxs) if incorp_idxs else None,
        }

    return result


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate retrieval profiles with provenance tracking")
    parser.add_argument("--profiles", nargs="+", default=["default", "expanded"], help="Config profiles to evaluate")
    parser.add_argument("--dev_path", type=str, default="data/processed/dev.jsonl")
    parser.add_argument("--test_path", type=str, default="data/processed/test.jsonl")
    parser.add_argument("--output", type=str, default="results/expanded/retrieval_profile_comparison.json")
    args = parser.parse_args()

    split_paths = {"dev": Path(args.dev_path), "test": Path(args.test_path)}
    outputs = {}
    for prof in args.profiles:
        outputs[prof] = evaluate_profile(prof, split_paths, use_aliases=(prof == "expanded"))

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(outputs, indent=2), encoding="utf-8")
    print(f"Saved retrieval comparison to {out_path}")


if __name__ == "__main__":
    main()
