# Experimental Reproducibility & Provenance Guide

This document specifies how datasets, corpora, indexes, configurations, evaluation scripts, and result artifacts are structured and reproduced in this repository.

## 1. Datasets and Corpus Scope

### Authentic FEVER Benchmark Subset
- **Source:** `data/raw/fever_paper_dev.jsonl` (`9,999` records, SHA-256 `41158707810008747946bf23471e82df53e77a513524b9e3ec1c2e674ef5ef8c`).
- **Evaluation Splits:**
  - `data/processed/dev.jsonl` (`30` claims, SHA-256 `5d9feb0dd564712107c96e9b039fa6fab201dd8ef88301376f9df0514720d9a2`)
  - `data/processed/test.jsonl` (`60` claims: 40 verifiable, 20 NEI; SHA-256 `c4de807e558db814a8c0c3b36bf41367675e80737d028eaf6907ef79a7b0606f`)
- **Baseline Corpus:** `data/processed/corpus.jsonl` (`100` documents, SHA-256 `d5ddc108aa0d7675c1655502fdb938b09f6180d7d11abd31d76b7eb72daa46a8`).

### Expanded Corpus (`dev_pool`-Selected Wikipedia Snapshot)
- **Snapshot:** `data/raw/wiki_snapshots/fever_devpool_1000_seed42/articles.jsonl` (`999` fetched articles, SHA-256 `22129ca4e7693fed966c1a6868efa16db4359daf7de6f6269702933818d832b0`).
- **Expanded Corpus:** `data/expanded/fever_devpool_1000_seed42/corpus.jsonl` (`982` documents, SHA-256 `b8476895c0742d4135c11b604efb1c2fb1cdf28e21aaf4f12b900dd61ace2eb9`).
- **Selection & Construction:** Selected deterministically from `dev_pool` using `seed=42` (descending title frequency, ascending raw title) without accessing `test_pool`, `test.jsonl`, or test gold annotations. Deduplicated by Wikimedia page ID while preserving FEVER document ID aliases, excluding unavailable and disambiguation pages.
- **Scope & Revision Limitations:**
  - **Not unrestricted open-domain coverage:** The expanded corpus is a bounded `982`-document `dev_pool`-selected Wikipedia snapshot.
  - **Revision drift:** Articles were fetched from live Wikipedia (December 2026), which differs from the original 2017 FEVER Wikipedia snapshot.

### Controlled Diagnostic Dataset
- **Corpus:** `data/controlled/corpus.jsonl` (`20` curated/synthetic documents, SHA-256 `fbbf4be90f006d2994036f9f19c51867e2b26f546046509d84`).
- **Splits:** `data/controlled/dev.jsonl`, `data/controlled/test.jsonl` (`9` claims evaluated in `results/controlled/full_system.json`).
- **Distinction:** Controlled scenarios are synthetic/curated test cases for temporal and conflict reasoning and must never be conflated with authentic FEVER benchmark metrics.

## 2. Configuration Profiles

All registered configuration profiles live under `configs/` and are validated by `src/utils/config.py`:

| Profile | Config File | Corpus / Scope | Research Defaults |
| --- | --- | --- | --- |
| `default` | `configs/default.yaml` | Baseline 100-doc FEVER corpus | `max_passages_for_rerank: null`, `llm_enabled: false` (`heuristic_rule_advisor`) |
| `baseline` | `configs/baseline.yaml` | Baseline 100-doc FEVER corpus (ablation settings) | `llm_enabled: false` |
| `controlled` | `configs/controlled.yaml` | Controlled 20-doc diagnostic corpus | `max_passages_for_rerank: null`, `llm_enabled: false` |
| `expanded` | `configs/expanded.yaml` | Expanded 982-doc `dev_pool` Wikipedia corpus | `max_passages_for_rerank: null`, `llm_enabled: false` (`heuristic_rule_advisor`), alias-aware eval enabled |

## 3. Offline Environment & Hardware Notes

To run verification, evaluation, or tests offline using locally cached Hugging Face / SentenceTransformer models, set:

```powershell
$env:HF_HUB_OFFLINE = "1"
$env:TRANSFORMERS_OFFLINE = "1"
```

CrossEncoder reranking and DistilBERT NLI inference run on CUDA when available or CPU otherwise. Concurrency and GPU contention behavior are documented in `results/audits/phase_3_4_3_concurrency.json`.

## 4. Index Verification and Rebuilding

Indexes store corpus SHA-256 hashes and format metadata (`bm25.json`, `dense_index.pt` + metadata) validated at load time:
- **Baseline:** `data/indexes/bm25.json`, `data/indexes/dense_index.pt`
- **Controlled:** `data/controlled/indexes/bm25.json`, `data/controlled/indexes/dense_index.pt`
- **Expanded:** `data/expanded/fever_devpool_1000_seed42/indexes/bm25.json`, `data/expanded/fever_devpool_1000_seed42/indexes/dense_index.pt`

Use `scripts/build_index.py` when rebuilding indexes after an intentional corpus update. Do not overwrite baseline or expanded indexes during routine evaluation.

## 5. Reusable Evaluation & Profiling Scripts

Reusable scripts live in `scripts/evaluation/` and attach provenance metadata via `scripts/evaluation/provenance.py` (`metric_definitions_version = "1.1"`):

1. **Retrieval Profile Comparison:**
   ```powershell
   python scripts/evaluation/eval_retrieval_profiles.py --profiles default expanded --output results/expanded/retrieval_profile_comparison.json
   ```
2. **Passage-Budget Ablation (In-Memory Override):**
   ```powershell
   python scripts/evaluation/eval_passage_budgets.py --profile expanded --budgets null 200 160 120 --output results/expanded/passage_budget_eval.json
   ```
   *(Note: Comparing budgets on `test.jsonl` is exploratory; the research default remains `max_passages_for_rerank: null`.)*
3. **Stage-Wise Pipeline Profiler:**
   ```powershell
   python scripts/evaluation/profile_pipeline.py --profiles default expanded --output results/audits/stage_profile.json
   ```

## 6. Metric Definitions

- **Document-Level Deduplication:** Sentence-level passages are deduplicated by parent document ID before computing `Recall@5`, `Precision@5`, `MRR@5`, `nDCG@5`, and `CandidateRecall@20`.
- **Alias-Aware Evaluation:** Enabled only for the `expanded` profile via `alias_map.json`; gold evidence IDs are mapped to canonical IDs and deduplicated per evidence set so a single retrieved canonical document yields at most one hit.
- **Seeds:** Deterministic corpus selection and evaluation use seed `42`.

## 7. Result Artifacts & Provenance Policy

- **Historical Benchmark Results (`results/*.json`, `results/controlled/full_system.json`):** Preserved byte-identical. Missing run-time metadata (exact `git_commit`, `evaluation_timestamp`, runtime `corpus_sha256`, `environment`) are explicitly recorded as `null` in `results/provenance_sidecar.json` rather than reconstructed.
- **Expanded & Audit Archives (`results/expanded/`, `results/audits/`):** Tracked with `manifest.json` files linking each artifact to its generating script, dataset split, config profile, corpus/index SHA-256 hashes, and scope (`exploratory_research_evaluation`, `diagnostic_profile`, `regression_audit`, `reproducibility_audit`). Audit records must not be presented as benchmark results.
