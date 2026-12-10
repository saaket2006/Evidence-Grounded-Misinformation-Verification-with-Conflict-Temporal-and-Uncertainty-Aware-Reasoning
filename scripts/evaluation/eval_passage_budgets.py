"""Reusable pre-reranking passage budget evaluation script.

Adapted from the Phase 3.4.2 scratch script with repo-relative defaults,
CLI arguments, and structured provenance tracking.

Required offline environment variables when running without network access:
    HF_HUB_OFFLINE=1
    TRANSFORMERS_OFFLINE=1
"""

import argparse
import copy
import json
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from scripts.evaluation.eval_retrieval_profiles import compute_ndcg_at_k, load_jsonl, normalize_gold_sets


def evaluate_budget(
    budget: Optional[int],
    base_cfg: Dict[str, Any],
    split_paths: Dict[str, Path],
    use_aliases: bool,
) -> Dict[str, Any]:
    from src.evaluation.metrics import (
        canonicalize_doc_ids,
        compute_retrieval_metrics,
        compute_verification_metrics,
        extract_document_ids,
    )
    from src.pipeline.verifier import MisinformationVerifier

    cfg = copy.deepcopy(base_cfg)
    cfg["reranking"]["max_passages_for_rerank"] = budget
    verifier = MisinformationVerifier(config=cfg)
    verifier.warm_up()

    cm = verifier.corpus_manager
    corpus_ids = set(cm.doc_map.keys()) if cm else set()
    alias_map = cm.get_alias_to_canonical() if (cm and use_aliases) else None

    orig_ret = verifier._retrieve_candidates_multi
    orig_rerank = verifier.reranker.rerank
    cur_stats: Dict[str, Any] = {"cand_docs": [], "rerank_in": [], "rerank_s": 0.0}

    def wrapped_ret(*args, **kwargs):
        res = orig_ret(*args, **kwargs)
        cur_stats["cand_docs"] = extract_document_ids(res)
        return res

    def wrapped_rerank(query, passages, top_k=5):
        eff = len(passages) if (budget is None or budget <= 0) else min(len(passages), budget)
        cur_stats["rerank_in"].append(eff)
        t0 = time.perf_counter()
        res = orig_rerank(query, passages, top_k=top_k)
        cur_stats["rerank_s"] += time.perf_counter() - t0
        return res

    verifier._retrieve_candidates_multi = wrapped_ret
    verifier.reranker.rerank = wrapped_rerank

    out: Dict[str, Any] = {"budget": budget, "splits": {}}
    for sname, spath in split_paths.items():
        items = load_jsonl(spath)
        cur_stats["rerank_in"] = []
        cur_stats["rerank_s"] = 0.0
        per_item = []
        t0 = time.perf_counter()
        for it in items:
            cur_stats["cand_docs"] = []
            res = verifier.verify(it["claim"])
            gsets = normalize_gold_sets(it, alias_map)
            in_corpus = bool(gsets) and any(gs.issubset(corpus_ids) for gs in gsets)
            ret_docs = extract_document_ids(res.evidence)
            canon_ret = canonicalize_doc_ids(ret_docs, alias_map) if alias_map else ret_docs
            per_item.append({
                "true_label": it["label"],
                "pred_label": res.verdict.value,
                "verifiable": it["label"] != "INSUFFICIENT_EVIDENCE" and bool(gsets),
                "in_corpus": in_corpus,
                "gold_sets": gsets,
                "cand_docs": cur_stats["cand_docs"],
                "ret_docs": canon_ret,
            })
        e2e_s = time.perf_counter() - t0

        verif_sub = [x for x in per_item if x["verifiable"]]
        gold_raw = [[list(gs) for gs in x["gold_sets"]] for x in verif_sub]
        gsets_list = [x["gold_sets"] for x in verif_sub]
        m20 = compute_retrieval_metrics(gold_raw, [x["cand_docs"] for x in verif_sub], k=20, alias_to_canonical=alias_map)
        m5 = compute_retrieval_metrics(gold_raw, [x["ret_docs"] for x in verif_sub], k=5, alias_to_canonical=alias_map)
        vm_all = compute_verification_metrics([x["true_label"] for x in per_item], [x["pred_label"] for x in per_item])

        rin = cur_stats["rerank_in"]
        out["splits"][sname] = {
            "num_claims": len(items),
            "avg_passages_rerank": round(sum(rin) / len(rin), 2) if rin else 0.0,
            "max_passages_rerank": max(rin) if rin else 0,
            "rerank_total_s": round(cur_stats["rerank_s"], 4),
            "e2e_total_s": round(e2e_s, 4),
            "all_claims_accuracy": vm_all["accuracy"],
            "all_claims_macro_f1": vm_all["macro_f1"],
            "verifiable_candidate_recall@20": m20["recall@20"],
            "verifiable_recall@5": m5["recall@5"],
            "verifiable_precision@5": m5["precision@5"],
            "verifiable_mrr": m5["mrr"],
            "verifiable_ndcg@5": compute_ndcg_at_k(gsets_list, [x["ret_docs"] for x in verif_sub], k=5),
        }
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate pre-reranking passage budgets")
    parser.add_argument("--profile", type=str, default="expanded")
    parser.add_argument("--budgets", nargs="+", default=["null", "200", "160", "120"])
    parser.add_argument("--dev_path", type=str, default="data/processed/dev.jsonl")
    parser.add_argument("--test_path", type=str, default="data/processed/test.jsonl")
    parser.add_argument("--output", type=str, default="results/expanded/passage_budget_eval.json")
    args = parser.parse_args()

    parsed_budgets = [None if b.lower() == "null" else int(b) for b in args.budgets]

    from scripts.evaluation.provenance import build_provenance_record
    from src.utils.config import load_config

    base_cfg = load_config(args.profile)
    split_paths = {"dev": Path(args.dev_path), "test": Path(args.test_path)}

    payload = {
        "provenance": build_provenance_record(
            experiment_id=f"passage_budget_eval_{args.profile}",
            profile=args.profile,
            config=base_cfg,
            datasets={k: str(v).replace("\\", "/") for k, v in split_paths.items()},
            script_path="scripts/evaluation/eval_passage_budgets.py",
            scope="exploratory_research_evaluation",
        ),
        "budgets": {
            ("null" if b is None else str(b)): evaluate_budget(b, base_cfg, split_paths, use_aliases=(args.profile == "expanded"))
            for b in parsed_budgets
        },
    }
    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"Saved passage budget evaluation to {out_path}")


if __name__ == "__main__":
    main()
