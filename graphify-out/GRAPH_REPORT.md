# Graph Report - Evidence-Grounded-Misinformation-Verification-with-Conflict-Temporal-and-Uncertainty-Aware-Reasoning  (2026-12-10)

## Corpus Check
- 163 files · ~2,875,889 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1577 nodes · 2791 edges · 99 communities (90 shown, 9 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 128 edges (avg confidence: 0.5)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `82d91108`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- .aggregate
- compute_verification_metrics
- Product Requirements Document (PRD)
- Core Principles
- Documentation Architect
- Capabilities
- TransformerNLIClassifier
- Core Principles
- Capabilities
- .search
- API Design Principles Implementation Playbook
- Core Principles
- VerifyPage.tsx
- Functional Requirements Document (FRD)
- cross_encoder.py
- Evidence-Grounded Misinformation Verification with Conflict, Temporal, and Uncertainty-Aware Reasoning
- Non-Functional Requirements Document (NFRD)
- verifier.py
- logging.py
- manifest.json
- Evidence-Grounded Multimodal Misinformation Verification with Uncertainty-Aware Reasoning
- 3. Detailed Stage Audits
- 3. Functional Software Requirements
- EvidencePassage
- .save_index
- SRS.md
- CorpusManager
- API Design Principles
- 13. BERT-Based Evidence Analysis Module
- System Architecture: Evidence-Grounded Misinformation Verification
- 4. Differentiating Verification Requirements
- 10. Testing Requirements
- ConflictReport
- 1. Introduction
- 5. Data Requirements
- download_model.py
- 2. Overall System Description
- rules/graphify.md
- workflows/graphify.md
- src/__init__.py
- 3. Dataset Suite A: Authentic FEVER Benchmark (`data/processed/`)
- misinfo-verification
- Experimental Validation Report
- prepare_data.py
- Phase One Initial Audit Assessment
- 2. Identified Limitations and Technical Boundaries
- App.tsx
- detector.py
- test_reasoning.py
- routes.py
- build_expanded_corpus.py
- test_query_integrity_and_budgeting.py
- dense.py
- apply_passage_budget
- verification.ts
- package.json
- 3. Functional Requirements (FR)
- compilerOptions
- test_index_integrity.py
- compilerOptions
- MisinformationVerifier
- tsconfig.json
- vite.config.ts
- get_verifier
- create_app
- DenseRetriever
- test_lifecycle_and_concurrency.py
- acquire_wiki_snapshot.py
- load_config
- ThreadSafeModelCache
- RuleBasedClaimDecomposer
- eval_passage_budgets.py
- ._load_model_bundle
- Experimental Reproducibility & Provenance Guide
- download_data.py
- test_benchmark_integrity.py
- app.py
- expanded/manifest.json
- ._retrieve_candidates_multi
- test_validation_and_config_security.py
- BenchmarksPage.tsx
- audits/manifest.json
- compute_retrieval_metrics
- BM25Retriever
- run_experiments.py
- build_provenance_record
- ._resolve_second_clause
- CrossEncoderReranker
- ReasoningAdvice
- config.py
- reset_model_cache
- .segment_passage
- _FakeVerifier
- test_audit_remediation.py
- validate_claim
- test_failing_or_malformed_advisor_handled_gracefully
- .search

## God Nodes (most connected - your core abstractions)
1. `EvidencePassage` - 84 edges
2. `MisinformationVerifier` - 71 edges
3. `ConflictReport` - 44 edges
4. `load_config()` - 43 edges
5. `AggregationResult` - 41 edges
6. `CorpusManager` - 35 edges
7. `DenseRetriever` - 35 edges
8. `TemporalReport` - 35 edges
9. `BM25Retriever` - 32 edges
10. `TransformerNLIClassifier` - 30 edges

## Surprising Connections (you probably didn't know these)
- `test_retrieval_metrics_exact_hit()` --calls--> `compute_retrieval_metrics()`  [EXTRACTED]
  tests/test_metrics.py → src/evaluation/metrics.py
- `test_retrieval_metrics_miss()` --calls--> `compute_retrieval_metrics()`  [EXTRACTED]
  tests/test_metrics.py → src/evaluation/metrics.py
- `test_retrieval_metrics_multiple_acceptable_sets()` --calls--> `compute_retrieval_metrics()`  [EXTRACTED]
  tests/test_metrics.py → src/evaluation/metrics.py
- `_FakeVerifier` --uses--> `ModelLoadError`  [INFERRED]
  tests/test_api_verify.py → src/pipeline/lifecycle.py
- `_FakeVerifier` --uses--> `Verdict`  [INFERRED]
  tests/test_api_verify.py → src/pipeline/schema.py

## Import Cycles
- None detected.

## Communities (99 total, 9 thin omitted)

### Community 1 - "compute_verification_metrics"
Cohesion: 0.13
Nodes (24): evaluate(), main(), Run standalone evaluation on a dataset split and export metrics., compute_abstention_metrics(), compute_calibration_metrics(), compute_verification_metrics(), Compute Expected Calibration Error (ECE) and Brier Score. Supports both: 1.…, Evaluate abstention behavior: coverage, selective accuracy, and selective risk. (+16 more)

### Community 2 - "Product Requirements Document (PRD)"
Cohesion: 0.05
Nodes (37): 10. Source and Evidence Assessment, 11. Temporal Verification, 12. Contradiction-Aware Verification, 13. Multimodal Verification, 14. Uncertainty and Abstention, 15. Verification Audit Trail, 16. Product Differentiation, 17. Research-Oriented Requirements (+29 more)

### Community 3 - "Core Principles"
Cohesion: 0.06
Nodes (33): 10. Content and microcopy, 11. Feedback and error recovery, 12. Data-heavy interfaces, 13. Animation and interaction, 1. Understand, 1. Understand the user and the task, 2. Prioritize usability, 2. Structure (+25 more)

### Community 4 - "Documentation Architect"
Cohesion: 0.06
Nodes (32): 1. Documentation must reflect reality, 2. Optimize for usefulness, not length, 3. Start with the audience and purpose, 4. Use progressive disclosure, 5. Explain important "why", Architecture, Architecture Documentation, Code References (+24 more)

### Community 5 - "Capabilities"
Cohesion: 0.06
Nodes (31): API Contract & Documentation, API Design & Patterns, API Gateway & Load Balancing, Asynchronous Processing, Authentication & Authorization, Backend Architect, Behavioral Traits, Caching Strategies (+23 more)

### Community 6 - "TransformerNLIClassifier"
Cohesion: 0.09
Nodes (25): NLI classifier using pretrained BERT/RoBERTa/DeBERTa models., TransformerNLIClassifier, fixture, Tests for Claim-Evidence NLI classification. Contains both deterministic mocked…, Verify that incomplete or unsupported label configs raise explicit ValueError., Verify batch processing and return schema compatibility., Real inference test: Genuine entailment with factual premise., Real inference test: Genuine contradiction with refuted premise. (+17 more)

### Community 7 - "Core Principles"
Cohesion: 0.08
Nodes (24): 1. Start with requirements, 2. Prefer simplicity, 3. Evaluate technology choices rationally, 4. Design for data integrity, 5. Design schemas around actual access patterns, 6. Treat migrations as production changes, 7. Scale only when justified, 8. Consider the whole system (+16 more)

### Community 8 - "Capabilities"
Cohesion: 0.09
Nodes (22): Application Security Testing, Behavioral Traits, Capabilities, Cloud Security, Compliance & Governance, DevSecOps & Security Automation, Do not use this skill when, Emerging Security Technologies (+14 more)

### Community 10 - "API Design Principles Implementation Playbook"
Cohesion: 0.10
Nodes (19): 1. RESTful Design Principles, 2. GraphQL Design Principles, 3. API Versioning Strategies, API Design Principles Implementation Playbook, Best Practices, Common Pitfalls, Core Concepts, GraphQL APIs (+11 more)

### Community 11 - "Core Principles"
Cohesion: 0.10
Nodes (19): 10. Testing, 11. SEO, 1. Follow the existing project architecture, 2. Build for correctness first, 3. Component design, 4. State and data fetching, 5. Responsive design, 6. Accessibility (+11 more)

### Community 12 - "VerifyPage.tsx"
Cohesion: 0.12
Nodes (25): ERROR_TITLES, INPUT_CATEGORIES, InputCategory, RequestLifecycleState, VerifyPage(), SAMPLE_CLAIMS, SAMPLE_LAYOUT_FIXTURES, ConfigurationsResult (+17 more)

### Community 13 - "Functional Requirements Document (FRD)"
Cohesion: 0.11
Nodes (18): 10. Audit Trail, 11. Verification Report, 12. Adaptive Verification, 13. Error Handling, 14. Research Support, 15. BERT-Based Evidence Analysis Requirements, 15. Research-Differentiating Functional Requirements, 1. Functional Scope (+10 more)

### Community 14 - "cross_encoder.py"
Cohesion: 0.19
Nodes (10): BaseReranker, ABC, EvidencePassage, Base interface for evidence re-ranking., Re-rank candidate evidence passages relative to the query. Args: query: Claim…, Abstract interface for passage re-ranking., Cross-encoder re-ranking engine for candidate evidence passages., Compute numerical sigmoid. (+2 more)

### Community 15 - "Evidence-Grounded Misinformation Verification with Conflict, Temporal, and Uncertainty-Aware Reasoning"
Cohesion: 0.10
Nodes (20): 10. Audit Documentation Suite, 10. Evaluation Metrics, 11. Configuration Guide, 12. Running Tests, 13. Limitations & Future Work, 1. Problem Statement, 2. Proposed Solution, 3. High-Level Architecture (+12 more)

### Community 16 - "Non-Functional Requirements Document (NFRD)"
Cohesion: 0.12
Nodes (16): 10. Maintainability, 11. Research Reproducibility, 12. Ethical and Responsible Behavior, 13. BERT Component Quality Requirements, 13. Research Differentiation Quality Requirements, 1. Purpose, 2. Reliability, 3. Accuracy and Verification Quality (+8 more)

### Community 17 - "verifier.py"
Cohesion: 0.08
Nodes (33): Enum, EvidenceAggregator, Evidence aggregation engine synthesizing multiple evidence passages., Synthesizes passage-level NLI classifications into a coherent claim-level…, Args: temperature: Softmax / power temperature scaling for relevance weighting.…, Evidence aggregation module., NLILabel, Structured data models for the verification pipeline. (+25 more)

### Community 18 - "logging.py"
Cohesion: 0.14
Nodes (12): Logger, BaseNLIClassifier, ABC, EvidencePassage, Base interface for Natural Language Inference (NLI) classifiers., Classify a list of (claim, evidence) pairs into NLI distributions. Returns list…, Evaluate evidence passages against a claim and update passage NLI fields in-…, Abstract interface for claim-evidence NLI classification. (+4 more)

### Community 19 - "manifest.json"
Cohesion: 0.06
Nodes (31): aggregate_snapshot_sha256, counts, disambiguation, failed, fetched, redirected, selected, unavailable (+23 more)

### Community 20 - "Evidence-Grounded Multimodal Misinformation Verification with Uncertainty-Aware Reasoning"
Cohesion: 0.15
Nodes (12): Adaptive Verification with BERT, BERT's Role in the Proposed Methodology, Evidence-Grounded Multimodal Misinformation Verification with Uncertainty-Aware Reasoning, Final Project Positioning, Literature Alignment and Research Gap, Methodological Differentiation, Methodological Stages, Methodology (+4 more)

### Community 21 - "3. Detailed Stage Audits"
Cohesion: 0.10
Nodes (19): 1. Executive Summary, 2. Component-by-Component Implementation Mapping, 3.10 Calibrated Uncertainty Estimation, 3.11 Decision Engine & Selective Abstention, 3.12 LLM Reasoning Advisor, 3.1 Claim Decomposition, 3.2 Lexical Retrieval (BM25), 3.3 Dense Semantic Retrieval (+11 more)

### Community 22 - "3. Functional Software Requirements"
Cohesion: 0.17
Nodes (12): 3.10 Reporting Module, 3.11 Audit Module, 3.1 Input Module, 3.2 Claim Processing Module, 3.3 Retrieval Module, 3.4 Evidence Assessment Module, 3.5 Temporal Module, 3.6 Multimodal Module (+4 more)

### Community 23 - "EvidencePassage"
Cohesion: 0.08
Nodes (31): EvidencePassage, BaseModel, ClaimValidationError, ValueError, Raised when a submitted claim fails input validation., EvidenceSegmenter, Configurable segmenter decomposing long documents into granular evidence units., Args: enabled: If False, passes documents through without segmentation. unit:… (+23 more)

### Community 24 - ".save_index"
Cohesion: 0.15
Nodes (10): migrate_legacy_bm25_pickle(), EvidencePassage, Path, Load and validate BM25 JSON index from disk (never deserializes pickle)., Search BM25 index for the given query., Explicit opt-in migration utility for trusted legacy BM25 pickle indexes. Never…, Simple alphanumeric lowercasing tokenizer for BM25., Build BM25 index from corpus manager documents. (+2 more)

### Community 25 - "SRS.md"
Cohesion: 0.20
Nodes (9): 11. Traceability, 12. Open Design Decisions, 13. Current Research Differentiation Statement, 5. External System Requirements, 6. Security Requirements, 7. Performance Requirements, 9. Research and Evaluation Requirements, Project Title (+1 more)

### Community 26 - "CorpusManager"
Cohesion: 0.09
Nodes (19): build_indexes(), main(), Build and save BM25 and Dense retrieval indexes with corpus integrity metadata., CorpusManager, Any, EvidencePassage, Path, Manages passage loading, lookup, and metadata for the evidence corpus. (+11 more)

### Community 27 - "API Design Principles"
Cohesion: 0.25
Nodes (7): API Design Principles, Description:, Do not use this skill when, Instructions, Name: api-design-principles, Resources, Use this skill when

### Community 28 - "13. BERT-Based Evidence Analysis Module"
Cohesion: 0.25
Nodes (8): 13.1 Purpose, 13.2 Functional Requirements, 13.3 Interaction with the LLM, 13.4 Adaptive Verification, 13.5 BERT Ablation, 13.6 Model Selection, 13.7 Research Boundary, 13. BERT-Based Evidence Analysis Module

### Community 29 - "System Architecture: Evidence-Grounded Misinformation Verification"
Cohesion: 0.29
Nodes (6): 1. High-Level Overview, 2. Major Components & Services, 3. Communication and Data Flows, 4. Primary Data Stores & Artifacts, 5. Major External Dependencies & AI Components, System Architecture: Evidence-Grounded Misinformation Verification

### Community 30 - "4. Differentiating Verification Requirements"
Cohesion: 0.29
Nodes (7): 4.1 Conflict-Aware Evidence Model, 4.2 Temporal Assessment, 4.3 Uncertainty and Abstention, 4.4 Adaptive Verification, 4.5 M-RAV Baseline Boundary, 4.6 LLM Role, 4. Differentiating Verification Requirements

### Community 31 - "10. Testing Requirements"
Cohesion: 0.33
Nodes (6): 10. Testing Requirements, Failure Testing, Integration Testing, Research Evaluation, Robustness Testing, Unit Testing

### Community 32 - "ConflictReport"
Cohesion: 0.08
Nodes (44): AggregationResult, BaseModel, ConflictReport, BaseModel, Verdict, Decision engine and abstention policy for final verdict assignment., Evaluates evidence aggregations, conflict reports, and uncertainty to decide…, Determine verdict and produce an auditable explanation. Returns: Tuple of… (+36 more)

### Community 33 - "1. Introduction"
Cohesion: 0.50
Nodes (4): 1.1 Purpose, 1.2 Scope, 1.3 Definitions, 1. Introduction

### Community 34 - "5. Data Requirements"
Cohesion: 0.50
Nodes (4): 4.1 Claim Record, 4.2 Evidence Record, 4.3 Verification Record, 5. Data Requirements

### Community 35 - "download_model.py"
Cohesion: 0.67
Nodes (3): download_with_progress(), main(), Helper to download model files with resume support and progress logging.

### Community 36 - "2. Overall System Description"
Cohesion: 0.67
Nodes (3): 2.1 Product Perspective, 2.2 User Classes, 2. Overall System Description

### Community 40 - "3. Dataset Suite A: Authentic FEVER Benchmark (`data/processed/`)"
Cohesion: 0.15
Nodes (12): 1. Executive Summary, 2. Dataset Suite Overview, 3.1 Provenance and Source, 3.2 Label Schema & Canonical Mapping, 3.3 Corpus Construction Methodology & Zero Test-Peeking, 3.4 Evidence Structure and Retrieval Evaluation Protocol, 3.5 Evidence Coverage Breakdown by Label (100-Document Corpus), 3.6 Limitations of Restricted Sample Scope (+4 more)

### Community 43 - "Experimental Validation Report"
Cohesion: 0.15
Nodes (12): 1.1 Evaluated Ablation Pipeline, 1.2 Mathematical Metric Formulations, 1. Experimental Methodology and Setup, 2. Benchmark Evaluation on Authentic FEVER Test Split ($N=60$), 3. Benchmark Evaluation on Controlled Scenarios ($N=9$), 4.1 Root Cause Analysis of Retrieval Metrics (Recall@5 = 0.2250, MRR = 0.2250), 4.2 Impact of Conflict and Temporal Logic (B vs. C), 4.3 Efficacy of Uncertainty-Aware Abstention (C vs. D) (+4 more)

### Community 44 - "prepare_data.py"
Cohesion: 0.23
Nodes (13): decode_fever_title(), fetch_wikipedia_articles(), main(), prepare_controlled_suite(), prepare_fever_benchmark(), Path, Preprocess datasets and construct reproducible benchmark and controlled suites.…, Decode FEVER specific escaped characters in Wikipedia titles. (+5 more)

### Community 45 - "Phase One Initial Audit Assessment"
Cohesion: 0.18
Nodes (10): 1. System & Execution Environment, 2. Models & Offline Inference Verification, 3. Dataset & Index State, 4. Findings Classified by Severity, 5. Immediate Action Plan, Critical Findings, High Findings, Low Findings (+2 more)

### Community 46 - "2. Identified Limitations and Technical Boundaries"
Cohesion: 0.20
Nodes (9): 1. Executive Summary, 2.1 External LLM Reasoning Layer (Experiment E), 2.2 Syntactic Rule-Based Claim Decomposition, 2.3 Evidence Corpus Scale, 2.4 Temporal Expression Extraction, 2.5 Cross-Encoder Context Window Limit, 2.6 Domain Transfer & Threshold Sensitivity, 2. Identified Limitations and Technical Boundaries (+1 more)

### Community 47 - "App.tsx"
Cohesion: 0.20
Nodes (11): App(), AppShell(), PRIMARY_NAV, useSectionReveal(), AboutPage(), ROADMAP, HistoryPage(), METHODOLOGY_STAGES (+3 more)

### Community 48 - "detector.py"
Cohesion: 0.18
Nodes (10): ConflictDetector, EvidencePassage, Conflict detection and consensus analysis across evidence passages., Analyzes evidence pool for contradictory and opposing claims., Args: balance_threshold: Minimum ratio of minority-to-majority mass to declare…, Conflict analysis module., Unit tests for conflict analysis module., test_mixed_conflicting_evidence() (+2 more)

### Community 49 - "test_reasoning.py"
Cohesion: 0.16
Nodes (18): BaseReasoningEngine, get_reasoning_engine(), HeuristicReasoningAdvisor, LLMReasoningAdvisor, ABC, Any, Pluggable, decoupled LLM reasoning advisor. Supports OpenAI-compatible REST…, Factory creating reasoning engine based on configuration. (+10 more)

### Community 50 - "routes.py"
Cohesion: 0.11
Nodes (34): get, post, Request, build_configurations_response(), Configuration classification, CORS settings, and concurrency guard helpers., Validate that the requested profile is allowed for public API verification., Build sanitized profile metadata directly from validated allowlisted…, validate_verify_profile() (+26 more)

### Community 51 - "build_expanded_corpus.py"
Cohesion: 0.36
Nodes (8): build_expanded_corpus(), main(), Any, Path, Construct the expanded, deduplicated, leakage-free evidence corpus from a…, Return verified Unicode NFC/NFD slug variants of a FEVER decoded title., _slugify_title(), _unicode_variant_doc_ids()

### Community 52 - "test_query_integrity_and_budgeting.py"
Cohesion: 0.11
Nodes (17): TDD regression tests for Phase 3.3.2: Query Integrity & Pre-Rerank Passage…, Phase 3.3.1 failure: 'Emmanuelle Charpentier and Jennifer Doudna won...' must…, Even when valid subclaims are generated, the original claim is also queried., Full MisinformationVerifier pipeline works identically on Verdict with…, Both registered configs load with max_passages_for_rerank=None by default., Conjoined predicates/objects without two full clauses must remain intact., Phase 3.3.1 failure: 'Roman Atwood was born... and he produces videos' must…, Semicolon compound claim with pronoun resolves subject context. (+9 more)

### Community 53 - "dense.py"
Cohesion: 0.18
Nodes (15): Corpus management and document loading., Dense semantic retrieval engine using Sentence Transformers with safe loading., atomic_write_with_temp(), build_index_metadata(), compute_file_sha256(), Any, Path, Corpus hashing, index metadata validation, and atomic persistence helpers. (+7 more)

### Community 54 - "apply_passage_budget"
Cohesion: 0.19
Nodes (12): apply_passage_budget(), EvidencePassage, Deterministically cap passages sent to CrossEncoder while preserving document…, _tokenize_for_budget(), _make_passages(), EvidencePassage, Every retrieved document gets representation and relevant sentences are…, When budget is None or <= 0, all passages are returned unchanged. (+4 more)

### Community 55 - "verification.ts"
Cohesion: 0.13
Nodes (20): EvidenceCard(), ConflictBadge(), NLIStanceBadge(), VerdictBadge(), EvidenceFilter, VerificationReportView(), VerificationReportViewProps, AggregationMetadata (+12 more)

### Community 56 - "package.json"
Cohesion: 0.05
Nodes (36): dependencies, gsap, @gsap/react, lucide-react, react, react-dom, react-router-dom, devDependencies (+28 more)

### Community 57 - "3. Functional Requirements (FR)"
Cohesion: 0.08
Nodes (24): 1. Product Definition, 2. Target Users, 3. Functional Requirements (FR), 4. Non-Functional Requirements (NFR), 5. Primary User Workflows, 6. Required Interaction States Matrix, 7. Scope Boundaries & Roadmap, 8. Acceptance Criteria Verification (+16 more)

### Community 58 - "compilerOptions"
Cohesion: 0.08
Nodes (23): compilerOptions, allowImportingTsExtensions, isolatedModules, jsx, lib, module, moduleDetection, moduleResolution (+15 more)

### Community 59 - "test_index_integrity.py"
Cohesion: 0.14
Nodes (19): _make_mini_corpus(), Path, Regression and security tests for Phase 3.2.1: Safe Index Serialization &…, 5. Modifying the source corpus must trigger a SHA-256 mismatch error on index…, 6. Indexes missing required metadata must be rejected., 7. Dense index loader must reject mismatched tensor row counts or embedding…, 8. Both standard (FEVER) and controlled indexes load cleanly with integrity…, 1. Successful BM25 JSON save/load preserves exact retrieval results and scores. (+11 more)

### Community 60 - "compilerOptions"
Cohesion: 0.11
Nodes (18): compilerOptions, allowImportingTsExtensions, isolatedModules, lib, module, moduleDetection, moduleResolution, noEmit (+10 more)

### Community 61 - "MisinformationVerifier"
Cohesion: 0.08
Nodes (18): main(), CLI entry point to verify a single claim using the verification pipeline., MisinformationVerifier, VerificationResult, Eagerly initialize lazy ML models in a thread-safe manner., Release per-instance references during lifecycle shutdown., Execute verification pipeline on a single atomic claim proposition., Main verification entrypoint for any textual claim. (+10 more)

### Community 64 - "get_verifier"
Cohesion: 0.26
Nodes (10): get_verifier(), _normalize_config_key(), Any, Path, Resolve and canonicalize a verifier configuration into a deterministic key., Return an existing verifier for the resolved config or initialize one safely., Remove and close a specific verifier instance if present., Convenience accessor for the default VerifierRegistry. (+2 more)

### Community 66 - "create_app"
Cohesion: 0.14
Nodes (26): create_app(), Create and configure the FastAPI application., FastAPI application package for the misinformation verification system., ModelLoadError, Raised when a model or tokenizer cannot be initialized safely., Tests for the Phase 4.2 FastAPI application skeleton., _StubVerifier, test_configurations_endpoint_classifications_and_no_paths() (+18 more)

### Community 67 - "DenseRetriever"
Cohesion: 0.16
Nodes (11): SentenceTransformer, DenseRetriever, EvidencePassage, Path, Atomically save embeddings, doc_ids, and integrity metadata to disk., Safely load embeddings using weights_only=True and validate metadata & tensor…, Dense retriever using bi-encoder sentence embeddings., Search dense embeddings using cosine similarity. (+3 more)

### Community 68 - "test_lifecycle_and_concurrency.py"
Cohesion: 0.10
Nodes (23): is_offline_mode(), Thread-safe model caching, offline detection, and verifier lifecycle management., Thread-safe registry managing reusable MisinformationVerifier instances. -…, Return True when Hugging Face / Transformers offline mode is enabled., Return registry summary statistics., Clear the default VerifierRegistry (intended for tests and shutdown cleanup)., reset_verifier_registry(), VerifierRegistry (+15 more)

### Community 69 - "acquire_wiki_snapshot.py"
Cohesion: 0.20
Nodes (19): decode_fever_title(), fetch_single_article(), _get_session(), main(), Any, Path, Acquire an immutable, provenance-tracked Wikipedia snapshot via Wikimedia API.…, Fetch full plain-text extract + revision/url/disambiguation metadata for one… (+11 more)

### Community 70 - "load_config"
Cohesion: 0.11
Nodes (21): parametrize, Script to verify and inspect representative end-to-end claims across all…, run_representative_inspections(), load_config(), Path, Load and validate an allowlisted configuration profile., Resolve an allowlisted config name or canonical relative alias inside…, resolve_config_path() (+13 more)

### Community 71 - "ThreadSafeModelCache"
Cohesion: 0.11
Nodes (12): RLock, Return diagnostic information about cached models., Thread-safe cache for shared ML models keyed by (model_type, model_name,…, Return a cached model or initialize it safely once across threads., Return a per-device lock for CUDA inference, or a no-op context on CPU., Remove a specific cached model entry., ThreadSafeModelCache, T (+4 more)

### Community 72 - "RuleBasedClaimDecomposer"
Cohesion: 0.21
Nodes (11): BaseClaimDecomposer, ABC, Claim processing and atomic proposition decomposition., Abstract interface for claim decomposition., Deterministic rule-based claim decomposer. Splits compound propositions on…, RuleBasedClaimDecomposer, Claim processing module., Unit tests for claim processing and decomposition. (+3 more)

### Community 73 - "eval_passage_budgets.py"
Cohesion: 0.28
Nodes (13): evaluate_budget(), main(), Any, Path, Reusable pre-reranking passage budget evaluation script. Adapted from the Phase…, compute_ndcg_at_k(), evaluate_profile(), load_jsonl() (+5 more)

### Community 74 - "._load_model_bundle"
Cohesion: 0.14
Nodes (10): NLILabel, Any, EvidencePassage, Thread-safe lazy load of tokenizer, model, and label index mapping., Classify pairs into NLI distributions. Args: pairs: List of (claim,…, Classify each evidence passage relative to the claim., Classify an explicit premise-hypothesis pair into an NLI distribution. Args:…, Infer canonical NLILabel mapping from a loaded model's configuration. (+2 more)

### Community 75 - "Experimental Reproducibility & Provenance Guide"
Cohesion: 0.17
Nodes (11): 1. Datasets and Corpus Scope, 2. Configuration Profiles, 3. Offline Environment & Hardware Notes, 4. Index Verification and Rebuilding, 5. Reusable Evaluation & Profiling Scripts, 6. Metric Definitions, 7. Result Artifacts & Provenance Policy, Authentic FEVER Benchmark Subset (+3 more)

### Community 76 - "download_data.py"
Cohesion: 0.47
Nodes (5): download_file(), main(), Path, Download FEVER dataset files or create verified benchmark subsets. Supports…, Download a file with fallback handling.

### Community 77 - "test_benchmark_integrity.py"
Cohesion: 0.14
Nodes (13): Regression tests for benchmark integrity: 1. Experiment E missing results /…, Verify that test split contains claims whose gold evidence is NOT in the corpus…, Verify Experiment E result file has explicit nulls/NOT_EVALUATED and no…, Verify Experiment E row in summary_table.csv and summary_table.json has…, Verify conjunctive multi-hop evidence requires all documents for full recall., Verify disjunctive alternative evidence sets (either set satisfies claim)., Verify NOT ENOUGH INFO / empty evidence sets do not skew retrieval recall…, test_experiment_e_explicit_na_in_results() (+5 more)

### Community 78 - "app.py"
Cohesion: 0.21
Nodes (12): FastAPI, lifespan(), FastAPI application factory, exception handlers, and lifespan management., Initialize default verifier on startup and release shared resources on shutdown., _register_exception_handlers(), drain_concurrency_guard(), get_cors_origins(), init_concurrency_guard() (+4 more)

### Community 79 - "expanded/manifest.json"
Cohesion: 0.33
Nodes (5): artifacts, category, note, referenced_outputs_in_audits, schema_version

### Community 80 - "._retrieve_candidates_multi"
Cohesion: 0.50
Nodes (3): EvidencePassage, Retrieve candidate passages using the active retrieval strategy., Retrieve and merge candidates across one or more queries, keeping max score per…

### Community 81 - "test_validation_and_config_security.py"
Cohesion: 0.14
Nodes (17): _make_stub_verifier(), Regression and security tests for Phase 3.2.2: Input Validation & Config…, Create a lightweight MisinformationVerifier without loading ML models., 7. Invalid claim must not invoke decomposer or retrieval., 12. Missing registered config file produces ConfigurationError (no silent…, 13. Malformed YAML in a registered config file is rejected., 1. Empty string claim must be rejected., 2. Whitespace-only claim must be rejected. (+9 more)

### Community 82 - "BenchmarksPage.tsx"
Cohesion: 0.22
Nodes (10): BenchmarksPage(), formatMetric(), BenchmarkSuiteBundle, BenchmarkSuiteKey, EXPERIMENT_FILES, ExperimentDetail, loadBenchmarkSuite(), PerClassMetric (+2 more)

### Community 83 - "audits/manifest.json"
Cohesion: 0.40
Nodes (4): artifacts, category, note, schema_version

### Community 84 - "compute_retrieval_metrics"
Cohesion: 0.26
Nodes (9): canonicalize_doc_ids(), compute_retrieval_metrics(), Evaluation metrics for verification, retrieval, uncertainty calibration, and…, Compute Recall@k, Precision@k, and MRR for evidence retrieval. Supports both…, Map document IDs to canonical IDs and deduplicate while preserving rank order., Tests for Phase 3.3.4 expanded corpus construction and alias-aware evaluation., test_alias_aware_evaluation_matches_duplicate_pageid_and_unicode_and_redirect(), test_canonicalize_doc_ids_preserves_order_and_deduplicates() (+1 more)

### Community 85 - "BM25Retriever"
Cohesion: 0.18
Nodes (16): BaseRetriever, ABC, Base interface for evidence retrieval components., Abstract base class for evidence retrieval engines., BM25Retriever, Lexical BM25 retrieval engine with safe JSON serialization and integrity checks., Lexical retriever based on Okapi BM25., HybridRetriever (+8 more)

### Community 86 - "run_experiments.py"
Cohesion: 0.26
Nodes (11): load_dataset(), main(), Any, Path, Run the full benchmark experimental suite (Experiments A, B, C, D, E). Outputs…, Load JSONL dataset split., run_experiment(), merge_configs() (+3 more)

### Community 87 - "build_provenance_record"
Cohesion: 0.36
Nodes (7): build_provenance_record(), get_git_commit(), Any, Path, Provenance metadata builder for reproducible evaluation and profiling scripts., Construct a structured provenance dictionary for evaluation outputs., sha256_file()

### Community 88 - "._resolve_second_clause"
Cohesion: 0.22
Nodes (7): _extract_subject(), _has_predicate(), Heuristic check that a clause contains a verb/predicate and is not a bare…, Extract the leading subject phrase from a declarative first clause., Decompose a textual claim into atomic subclaims., Ensure second clause has an explicit subject and valid predicate., SubClaim

### Community 89 - "CrossEncoderReranker"
Cohesion: 0.28
Nodes (6): CrossEncoder, CrossEncoderReranker, Load CrossEncoder with offline-safe handling and actionable errors., Re-ranks candidate passages using a cross-encoder model., Explicit positive integer budget is accepted, while null sends all passages to…, test_explicit_positive_budget_accepted_and_null_skips_truncation()

### Community 90 - "ReasoningAdvice"
Cohesion: 0.18
Nodes (12): BaseModel, EvidencePassage, Verdict, Parse structured response from LLM output., Analyze evidence and current decision state to provide auditable reasoning…, ReasoningAdvice, An advisor suggesting a differing verdict cannot override decider's SUPPORTED…, An advisor suggesting SUPPORTED cannot override INSUFFICIENT_EVIDENCE. (+4 more)

### Community 91 - "config.py"
Cohesion: 0.23
Nodes (17): Path, _check_bool(), _check_float_range(), _check_int_min(), _check_section_dict(), _check_str(), ConfigurationError, _is_int() (+9 more)

### Community 92 - "reset_model_cache"
Cohesion: 0.22
Nodes (10): load_claims(), main(), profile_profile(), Any, Path, Reusable stage-wise latency profiler for MisinformationVerifier. Adapted from…, Clear all cached models and locks., Reset the shared model cache (intended for tests and shutdown cleanup). (+2 more)

### Community 93 - ".segment_passage"
Cohesion: 0.33
Nodes (4): EvidencePassage, Segment a batch of evidence passages/documents, preserving ordering and…, Split text into sentences while protecting abbreviations and special boundaries., Segment a single document passage into bounded passage units.

### Community 94 - "_FakeVerifier"
Cohesion: 0.33
Nodes (4): _FakeVerifier, _make_sample_result(), Verdict, VerificationResult

### Community 95 - "test_audit_remediation.py"
Cohesion: 0.13
Nodes (16): extract_document_ids(), Any, Extract unique parent document IDs from segmented or unsegmented passages in…, Regression tests for Phase 1.5 Audit Remediation. Covers: 1. Document ID…, When uncertainty.enabled is False, UncertaintyEstimator must be bypassed and…, configs/controlled.yaml threshold keys (confidence, abstention_uncertainty)…, Compound claims (>1 subclaim) must populate aggregation, conflict, temporal,…, Segmented passage IDs (doc#s0, doc#s1) must map back to unique doc_ids in rank… (+8 more)

### Community 96 - "validate_claim"
Cohesion: 0.67
Nodes (3): Any, Validate and normalize a claim string before pipeline execution., validate_claim()

### Community 97 - "test_failing_or_malformed_advisor_handled_gracefully"
Cohesion: 0.67
Nodes (3): RuntimeError, Pipeline survives advisor exceptions or None returns without crashing., test_failing_or_malformed_advisor_handled_gracefully()

## Knowledge Gaps
- **499 isolated node(s):** `snapshot_name`, `created_utc`, `source_file`, `pool`, `dev_pool_claims` (+494 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **9 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `MisinformationVerifier` connect `MisinformationVerifier` to `compute_verification_metrics`, `TransformerNLIClassifier`, `verifier.py`, `EvidencePassage`, `CorpusManager`, `ConflictReport`, `detector.py`, `routes.py`, `test_query_integrity_and_budgeting.py`, `get_verifier`, `create_app`, `DenseRetriever`, `test_lifecycle_and_concurrency.py`, `load_config`, `ThreadSafeModelCache`, `RuleBasedClaimDecomposer`, `eval_passage_budgets.py`, `._retrieve_candidates_multi`, `test_validation_and_config_security.py`, `BM25Retriever`, `run_experiments.py`, `CrossEncoderReranker`, `ReasoningAdvice`, `config.py`, `reset_model_cache`, `test_audit_remediation.py`?**
  _High betweenness centrality (0.065) - this node is a cross-community bridge._
- **Why does `EvidencePassage` connect `EvidencePassage` to `TransformerNLIClassifier`, `cross_encoder.py`, `verifier.py`, `logging.py`, `CorpusManager`, `ConflictReport`, `detector.py`, `test_reasoning.py`, `test_query_integrity_and_budgeting.py`, `dense.py`, `apply_passage_budget`, `MisinformationVerifier`, `create_app`, `DenseRetriever`, `BM25Retriever`, `CrossEncoderReranker`, `ReasoningAdvice`, `_FakeVerifier`, `test_audit_remediation.py`?**
  _High betweenness centrality (0.041) - this node is a cross-community bridge._
- **Why does `TransformerNLIClassifier` connect `TransformerNLIClassifier` to `create_app`, `test_lifecycle_and_concurrency.py`, `ThreadSafeModelCache`, `._load_model_bundle`, `verifier.py`, `logging.py`, `EvidencePassage`, `config.py`, `MisinformationVerifier`?**
  _High betweenness centrality (0.024) - this node is a cross-community bridge._
- **Are the 25 inferred relationships involving `EvidencePassage` (e.g. with `AggregationResult` and `EvidenceAggregator`) actually correct?**
  _`EvidencePassage` has 25 INFERRED edges - model-reasoned connections that need verification._
- **Are the 25 inferred relationships involving `MisinformationVerifier` (e.g. with `ModelLoadError` and `ThreadSafeModelCache`) actually correct?**
  _`MisinformationVerifier` has 25 INFERRED edges - model-reasoned connections that need verification._
- **Are the 11 inferred relationships involving `ConflictReport` (e.g. with `EvidencePassage` and `NLILabel`) actually correct?**
  _`ConflictReport` has 11 INFERRED edges - model-reasoned connections that need verification._
- **Are the 9 inferred relationships involving `AggregationResult` (e.g. with `EvidencePassage` and `NLILabel`) actually correct?**
  _`AggregationResult` has 9 INFERRED edges - model-reasoned connections that need verification._