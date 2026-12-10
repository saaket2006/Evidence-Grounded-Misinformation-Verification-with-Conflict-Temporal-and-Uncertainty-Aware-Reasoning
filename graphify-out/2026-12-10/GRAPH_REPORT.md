# Graph Report - Evidence-Grounded-Misinformation-Verification-with-Conflict-Temporal-and-Uncertainty-Aware-Reasoning  (2026-12-10)

## Corpus Check
- 165 files · ~2,877,005 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1594 nodes · 2828 edges · 99 communities (90 shown, 9 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 128 edges (avg confidence: 0.5)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `82d91108`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- AggregationResult
- compute_verification_metrics
- Product Requirements Document (PRD)
- Core Principles
- Documentation Architect
- Capabilities
- test_nli.py
- Core Principles
- Capabilities
- .search
- API Design Principles Implementation Playbook
- Core Principles
- VerifyPage.tsx
- Functional Requirements Document (FRD)
- test_query_integrity_and_budgeting.py
- Evidence-Grounded Misinformation Verification with Conflict, Temporal, and Uncertainty-Aware Reasoning
- Non-Functional Requirements Document (NFRD)
- EvidenceSegmenter
- classifier.py
- manifest.json
- Evidence-Grounded Multimodal Misinformation Verification with Uncertainty-Aware Reasoning
- 3. Detailed Stage Audits
- 3. Functional Software Requirements
- TemporalAnalyzer
- BM25Retriever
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
- EvidencePassage
- test_reasoning.py
- routes.py
- build_expanded_corpus.py
- logging.py
- integrity.py
- test_controlled_scenarios.py
- verification.ts
- package.json
- 3. Functional Requirements (FR)
- compilerOptions
- test_index_integrity.py
- compilerOptions
- MisinformationVerifier
- tsconfig.json
- vite.config.ts
- VerifierRegistry
- create_app
- ._load_model
- test_lifecycle_and_concurrency.py
- acquire_wiki_snapshot.py
- load_config
- ThreadSafeModelCache
- RuleBasedClaimDecomposer
- eval_passage_budgets.py
- ._load_model_bundle
- Experimental Reproducibility & Provenance Guide
- download_data.py
- compute_retrieval_metrics
- api/app.py
- expanded/manifest.json
- ._retrieve_candidates_multi
- test_validation_and_config_security.py
- BenchmarksPage.tsx
- audits/manifest.json
- test_verifier_advisor_policy.py
- DenseRetriever
- run_experiments.py
- build_provenance_record
- ClaimValidationError
- TransformerNLIClassifier
- ReasoningAdvice
- .__init__
- profile_profile
- .classify_pairs
- _FakeVerifier
- extract_document_ids
- aggregator.py
- test_failing_or_malformed_advisor_handled_gracefully
- .search

## God Nodes (most connected - your core abstractions)
1. `EvidencePassage` - 89 edges
2. `MisinformationVerifier` - 73 edges
3. `ConflictReport` - 44 edges
4. `load_config()` - 44 edges
5. `AggregationResult` - 41 edges
6. `CorpusManager` - 35 edges
7. `DenseRetriever` - 35 edges
8. `TemporalReport` - 35 edges
9. `BM25Retriever` - 32 edges
10. `TransformerNLIClassifier` - 30 edges

## Surprising Connections (you probably didn't know these)
- `test_canonicalize_doc_ids_preserves_order_and_deduplicates()` --calls--> `canonicalize_doc_ids()`  [EXTRACTED]
  tests/test_alias_evaluation_and_expanded_corpus.py → src/evaluation/metrics.py
- `test_alias_aware_evaluation_matches_duplicate_pageid_and_unicode_and_redirect()` --calls--> `compute_retrieval_metrics()`  [EXTRACTED]
  tests/test_alias_evaluation_and_expanded_corpus.py → src/evaluation/metrics.py
- `test_retrieval_metrics_exact_hit()` --calls--> `compute_retrieval_metrics()`  [EXTRACTED]
  tests/test_metrics.py → src/evaluation/metrics.py
- `test_retrieval_metrics_miss()` --calls--> `compute_retrieval_metrics()`  [EXTRACTED]
  tests/test_metrics.py → src/evaluation/metrics.py
- `_FakeVerifier` --uses--> `ModelLoadError`  [INFERRED]
  tests/test_api_verify.py → src/pipeline/lifecycle.py

## Import Cycles
- None detected.

## Communities (99 total, 9 thin omitted)

### Community 0 - "AggregationResult"
Cohesion: 0.16
Nodes (16): AggregationResult, BaseModel, EvidencePassage, Synthesize evidence passages into aggregate class probabilities and dominant…, BaseModel, Temporal reasoning and chronological consistency analyzer., TemporalReport, Temporal analysis module. (+8 more)

### Community 1 - "compute_verification_metrics"
Cohesion: 0.13
Nodes (24): evaluate(), main(), Run standalone evaluation on a dataset split and export metrics., compute_abstention_metrics(), compute_calibration_metrics(), compute_verification_metrics(), Evaluation metrics for verification, retrieval, uncertainty calibration, and…, Compute Expected Calibration Error (ECE) and Brier Score. Supports both: 1.… (+16 more)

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

### Community 6 - "test_nli.py"
Cohesion: 0.12
Nodes (15): fixture, Tests for Claim-Evidence NLI classification. Contains both deterministic mocked…, Verify batch processing and return schema compatibility., Real inference test: Genuine entailment with factual premise., Real inference test: Genuine contradiction with refuted premise., Real inference test: Compatible but distinct topics., Verify that returned probabilities strictly reflect transformer softmax., Verify directional asymmetry: Premise details entail general claim, but not… (+7 more)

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

### Community 14 - "test_query_integrity_and_budgeting.py"
Cohesion: 0.09
Nodes (29): CrossEncoder, BaseReranker, ABC, EvidencePassage, Base interface for evidence re-ranking., Re-rank candidate evidence passages relative to the query. Args: query: Claim…, Abstract interface for passage re-ranking., apply_passage_budget() (+21 more)

### Community 15 - "Evidence-Grounded Misinformation Verification with Conflict, Temporal, and Uncertainty-Aware Reasoning"
Cohesion: 0.10
Nodes (20): 10. Audit Documentation Suite, 10. Evaluation Metrics, 11. Configuration Guide, 12. Running Tests, 13. Limitations & Future Work, 1. Problem Statement, 2. Proposed Solution, 3. High-Level Architecture (+12 more)

### Community 16 - "Non-Functional Requirements Document (NFRD)"
Cohesion: 0.12
Nodes (16): 10. Maintainability, 11. Research Reproducibility, 12. Ethical and Responsible Behavior, 13. BERT Component Quality Requirements, 13. Research Differentiation Quality Requirements, 1. Purpose, 2. Reliability, 3. Accuracy and Verification Quality (+8 more)

### Community 17 - "EvidenceSegmenter"
Cohesion: 0.08
Nodes (29): EvidenceAggregator, Synthesizes passage-level NLI classifications into a coherent claim-level…, Args: temperature: Softmax / power temperature scaling for relevance weighting.…, EvidenceSegmenter, EvidencePassage, Segment a batch of evidence passages/documents, preserving ordering and…, Configurable segmenter decomposing long documents into granular evidence units., Args: enabled: If False, passes documents through without segmentation. unit:… (+21 more)

### Community 18 - "classifier.py"
Cohesion: 0.21
Nodes (8): BaseNLIClassifier, ABC, EvidencePassage, Base interface for Natural Language Inference (NLI) classifiers., Classify a list of (claim, evidence) pairs into NLI distributions. Returns list…, Evaluate evidence passages against a claim and update passage NLI fields in-…, Abstract interface for claim-evidence NLI classification., Claim-Evidence NLI classifier using pretrained transformer models.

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

### Community 23 - "TemporalAnalyzer"
Cohesion: 0.17
Nodes (11): EvidencePassage, Analyzes temporal context, publication dates, and chronological validity., Extract explicit 4-digit calendar years from text., Extract year from an ISO date string or year string., Assess temporal alignment between claim and retrieved evidence., TemporalAnalyzer, Unit tests for temporal reasoning module., test_conflicting_temporal_evidence() (+3 more)

### Community 24 - "BM25Retriever"
Cohesion: 0.15
Nodes (14): BM25Retriever, migrate_legacy_bm25_pickle(), EvidencePassage, Path, Load and validate BM25 JSON index from disk (never deserializes pickle)., Search BM25 index for the given query., Explicit opt-in migration utility for trusted legacy BM25 pickle indexes. Never…, Simple alphanumeric lowercasing tokenizer for BM25. (+6 more)

### Community 25 - "SRS.md"
Cohesion: 0.20
Nodes (9): 11. Traceability, 12. Open Design Decisions, 13. Current Research Differentiation Statement, 5. External System Requirements, 6. Security Requirements, 7. Performance Requirements, 9. Research and Evaluation Requirements, Project Title (+1 more)

### Community 26 - "CorpusManager"
Cohesion: 0.10
Nodes (16): build_indexes(), main(), Build and save BM25 and Dense retrieval indexes with corpus integrity metadata., CorpusManager, Any, EvidencePassage, Path, Manages passage loading, lookup, and metadata for the evidence corpus. (+8 more)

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
Cohesion: 0.13
Nodes (18): ConflictReport, BaseModel, EvidencePassage, Conflict detection and consensus analysis across evidence passages., Conflict analysis module., Verdict, Decision engine and abstention policy for final verdict assignment., Determine verdict and produce an auditable explanation. Returns: Tuple of… (+10 more)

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

### Community 48 - "EvidencePassage"
Cohesion: 0.09
Nodes (35): Enum, ConflictDetector, Analyzes evidence pool for contradictory and opposing claims., Args: balance_threshold: Minimum ratio of minority-to-majority mass to declare…, EvidencePassage, NLILabel, BaseModel, Structured data models for the verification pipeline. (+27 more)

### Community 49 - "test_reasoning.py"
Cohesion: 0.17
Nodes (19): BaseReasoningEngine, get_reasoning_engine(), HeuristicReasoningAdvisor, LLMReasoningAdvisor, ABC, Any, Reasoning engine and pluggable LLM advisor for complex verification cases., Pluggable, decoupled LLM reasoning advisor. Supports OpenAI-compatible REST… (+11 more)

### Community 50 - "routes.py"
Cohesion: 0.10
Nodes (37): get, post, Request, build_configurations_response(), Configuration classification, CORS settings, and concurrency guard helpers., Validate that the requested profile is allowed for public API verification., Build sanitized profile metadata directly from validated allowlisted…, validate_verify_profile() (+29 more)

### Community 51 - "build_expanded_corpus.py"
Cohesion: 0.23
Nodes (11): build_expanded_corpus(), main(), Any, Path, Construct the expanded, deduplicated, leakage-free evidence corpus from a…, Return verified Unicode NFC/NFD slug variants of a FEVER decoded title., _slugify_title(), _unicode_variant_doc_ids() (+3 more)

### Community 52 - "logging.py"
Cohesion: 0.20
Nodes (8): Logger, VerificationResult, Main verification entrypoint for any textual claim., log_stage(), Pipeline stage logger., Log a specific stage in the verification pipeline., Configure and return a structured logger., setup_logger()

### Community 53 - "integrity.py"
Cohesion: 0.16
Nodes (14): Path, Atomically save embeddings, doc_ids, and integrity metadata to disk., Safely load embeddings using weights_only=True and validate metadata & tensor…, atomic_write_with_temp(), build_index_metadata(), Any, Path, Corpus hashing, index metadata validation, and atomic persistence helpers. (+6 more)

### Community 54 - "test_controlled_scenarios.py"
Cohesion: 0.20
Nodes (9): controlled_verifier(), fixture, Functional tests for controlled synthetic scenarios (temporal evolution,…, NovaTech claim has contradictory press release vs audit report., Acme Corporation dominance superseded by 2024 market shift., Unfounded Martian hallucination should trigger abstention / insufficient…, test_controlled_conflict_detection(), test_controlled_temporal_evolution() (+1 more)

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
Cohesion: 0.07
Nodes (23): cache_resource, main(), CLI entry point to verify a single claim using the verification pipeline., MisinformationVerifier, Eagerly initialize lazy ML models in a thread-safe manner., Release per-instance references during lifecycle shutdown., Core evidence-grounded misinformation verification system., When uncertainty.enabled is False, UncertaintyEstimator must be bypassed and… (+15 more)

### Community 64 - "VerifierRegistry"
Cohesion: 0.15
Nodes (13): _normalize_config_key(), Any, Path, Resolve and canonicalize a verifier configuration into a deterministic key., Thread-safe registry managing reusable MisinformationVerifier instances. -…, Return an existing verifier for the resolved config or initialize one safely., Remove and close a specific verifier instance if present., Return registry summary statistics. (+5 more)

### Community 66 - "create_app"
Cohesion: 0.16
Nodes (25): create_app(), Create and configure the FastAPI application., ModelLoadError, Raised when a model or tokenizer cannot be initialized safely., Tests for the Phase 4.2 FastAPI application skeleton., _StubVerifier, test_configurations_endpoint_classifications_and_no_paths(), test_cors_defaults_and_custom_origins() (+17 more)

### Community 67 - "._load_model"
Cohesion: 0.22
Nodes (6): SentenceTransformer, EvidencePassage, Search dense embeddings using cosine similarity., Load SentenceTransformer with offline-safe handling and clear errors., Thread-safe lazy load of the sentence transformer model., Encode all documents in the corpus and build dense tensor index.

### Community 68 - "test_lifecycle_and_concurrency.py"
Cohesion: 0.13
Nodes (21): get_verifier(), is_offline_mode(), Thread-safe model caching, offline detection, and verifier lifecycle management., Reset the shared model cache (intended for tests and shutdown cleanup)., Close and clear all registered verifier instances., Return True when Hugging Face / Transformers offline mode is enabled., Convenience accessor for the default VerifierRegistry., Clear the default VerifierRegistry (intended for tests and shutdown cleanup). (+13 more)

### Community 69 - "acquire_wiki_snapshot.py"
Cohesion: 0.20
Nodes (19): decode_fever_title(), fetch_single_article(), _get_session(), main(), Any, Path, Acquire an immutable, provenance-tracked Wikipedia snapshot via Wikimedia API.…, Fetch full plain-text extract + revision/url/disambiguation metadata for one… (+11 more)

### Community 70 - "load_config"
Cohesion: 0.07
Nodes (47): parametrize, Script to verify and inspect representative end-to-end claims across all…, run_representative_inspections(), _check_bool(), _check_float_range(), _check_int_min(), _check_section_dict(), _check_str() (+39 more)

### Community 71 - "ThreadSafeModelCache"
Cohesion: 0.10
Nodes (13): RLock, Clear all cached models and locks., Return diagnostic information about cached models., Thread-safe cache for shared ML models keyed by (model_type, model_name,…, Return a cached model or initialize it safely once across threads., Return a per-device lock for CUDA inference, or a no-op context on CPU., Remove a specific cached model entry., ThreadSafeModelCache (+5 more)

### Community 72 - "RuleBasedClaimDecomposer"
Cohesion: 0.08
Nodes (28): BaseClaimDecomposer, _extract_subject(), _has_predicate(), ABC, Claim processing and atomic proposition decomposition., Heuristic check that a clause contains a verb/predicate and is not a bare…, Extract the leading subject phrase from a declarative first clause., Abstract interface for claim decomposition. (+20 more)

### Community 73 - "eval_passage_budgets.py"
Cohesion: 0.26
Nodes (15): evaluate_budget(), main(), Any, Path, Reusable pre-reranking passage budget evaluation script. Adapted from the Phase…, compute_ndcg_at_k(), evaluate_profile(), load_jsonl() (+7 more)

### Community 74 - "._load_model_bundle"
Cohesion: 0.24
Nodes (6): NLILabel, Any, Thread-safe lazy load of tokenizer, model, and label index mapping., Infer canonical NLILabel mapping from a loaded model's configuration., Infer canonical NLILabel mapping from model configuration., Atomically load tokenizer, model, and validated label mapping.

### Community 75 - "Experimental Reproducibility & Provenance Guide"
Cohesion: 0.17
Nodes (11): 1. Datasets and Corpus Scope, 2. Configuration Profiles, 3. Offline Environment & Hardware Notes, 4. Index Verification and Rebuilding, 5. Reusable Evaluation & Profiling Scripts, 6. Metric Definitions, 7. Result Artifacts & Provenance Policy, Authentic FEVER Benchmark Subset (+3 more)

### Community 76 - "download_data.py"
Cohesion: 0.47
Nodes (5): download_file(), main(), Path, Download FEVER dataset files or create verified benchmark subsets. Supports…, Download a file with fallback handling.

### Community 77 - "compute_retrieval_metrics"
Cohesion: 0.14
Nodes (16): compute_retrieval_metrics(), Compute Recall@k, Precision@k, and MRR for evidence retrieval. Supports both…, Regression tests for benchmark integrity: 1. Experiment E missing results /…, Verify that test split contains claims whose gold evidence is NOT in the corpus…, Verify Experiment E result file has explicit nulls/NOT_EVALUATED and no…, Verify Experiment E row in summary_table.csv and summary_table.json has…, Verify conjunctive multi-hop evidence requires all documents for full recall., Verify disjunctive alternative evidence sets (either set satisfies claim). (+8 more)

### Community 78 - "api/app.py"
Cohesion: 0.17
Nodes (13): FastAPI, lifespan(), FastAPI application factory, exception handlers, and lifespan management., Initialize default verifier on startup and release shared resources on shutdown., _register_exception_handlers(), drain_concurrency_guard(), get_cors_origins(), init_concurrency_guard() (+5 more)

### Community 79 - "expanded/manifest.json"
Cohesion: 0.33
Nodes (5): artifacts, category, note, referenced_outputs_in_audits, schema_version

### Community 80 - "._retrieve_candidates_multi"
Cohesion: 0.50
Nodes (3): EvidencePassage, Retrieve candidate passages using the active retrieval strategy., Retrieve and merge candidates across one or more queries, keeping max score per…

### Community 81 - "test_validation_and_config_security.py"
Cohesion: 0.12
Nodes (21): _make_stub_verifier(), Regression and security tests for Phase 3.2.2: Input Validation & Config…, 6. Claim at exactly max_claim_length is accepted., Create a lightweight MisinformationVerifier without loading ML models., 7. Invalid claim must not invoke decomposer or retrieval., 12. Missing registered config file produces ConfigurationError (no silent…, 13. Malformed YAML in a registered config file is rejected., 1. Empty string claim must be rejected. (+13 more)

### Community 82 - "BenchmarksPage.tsx"
Cohesion: 0.22
Nodes (10): BenchmarksPage(), formatMetric(), BenchmarkSuiteBundle, BenchmarkSuiteKey, EXPERIMENT_FILES, ExperimentDetail, loadBenchmarkSuite(), PerClassMetric (+2 more)

### Community 83 - "audits/manifest.json"
Cohesion: 0.40
Nodes (4): artifacts, category, note, schema_version

### Community 84 - "test_verifier_advisor_policy.py"
Cohesion: 0.15
Nodes (12): mock_verifier(), fixture, Regression tests for Fix B: Evidence-based verdict and abstention policy…, An advisor suggesting a differing verdict cannot override decider's SUPPORTED…, Pipeline operates properly when reasoning engine is None., Create a verifier instance with fast mocked subcomponents., An advisor suggesting SUPPORTED cannot override INSUFFICIENT_EVIDENCE., An advisor suggesting CONTRADICTED cannot override INSUFFICIENT_EVIDENCE. (+4 more)

### Community 85 - "DenseRetriever"
Cohesion: 0.18
Nodes (16): BaseRetriever, ABC, Base interface for evidence retrieval components., Abstract base class for evidence retrieval engines., Lexical BM25 retrieval engine with safe JSON serialization and integrity checks., Corpus management and document loading., DenseRetriever, Dense semantic retrieval engine using Sentence Transformers with safe loading. (+8 more)

### Community 86 - "run_experiments.py"
Cohesion: 0.26
Nodes (11): load_dataset(), main(), Any, Path, Run the full benchmark experimental suite (Experiments A, B, C, D, E). Outputs…, Load JSONL dataset split., run_experiment(), merge_configs() (+3 more)

### Community 87 - "build_provenance_record"
Cohesion: 0.36
Nodes (7): build_provenance_record(), get_git_commit(), Any, Path, Provenance metadata builder for reproducible evaluation and profiling scripts., Construct a structured provenance dictionary for evaluation outputs., sha256_file()

### Community 88 - "ClaimValidationError"
Cohesion: 0.18
Nodes (9): ClaimValidationError, ValueError, Raised when a submitted claim fails input validation., EvidencePassage, Computes multi-source uncertainty and calibrated confidence., Compute normalized Shannon entropy in [0, 1] for 3-class distribution., UncertaintyEstimator, estimator() (+1 more)

### Community 89 - "TransformerNLIClassifier"
Cohesion: 0.18
Nodes (10): NLI classifier using pretrained BERT/RoBERTa/DeBERTa models., TransformerNLIClassifier, Verify that incomplete or unsupported label configs raise explicit ValueError., Verify that evidence is passed as Premise (Seq A) and claim as Hypothesis (Seq…, Verify that known entity pairs and benchmark phrases cannot trigger hardcoded…, Verify correct label mapping across different model class orderings., test_invalid_label_mapping_raises_error(), test_label_mapping_verified_configuration() (+2 more)

### Community 90 - "ReasoningAdvice"
Cohesion: 0.33
Nodes (6): BaseModel, EvidencePassage, Verdict, Parse structured response from LLM output., Analyze evidence and current decision state to provide auditable reasoning…, ReasoningAdvice

### Community 91 - ".__init__"
Cohesion: 0.22
Nodes (6): Evaluates evidence aggregations, conflict reports, and uncertainty to decide…, VerificationDecider, Decision and abstention module., Path, decider(), fixture

### Community 92 - "profile_profile"
Cohesion: 0.48
Nodes (6): load_claims(), main(), profile_profile(), Any, Path, Reusable stage-wise latency profiler for MisinformationVerifier. Adapted from…

### Community 93 - ".classify_pairs"
Cohesion: 0.29
Nodes (4): EvidencePassage, Classify pairs into NLI distributions. Args: pairs: List of (claim,…, Classify each evidence passage relative to the claim., Classify an explicit premise-hypothesis pair into an NLI distribution. Args:…

### Community 94 - "_FakeVerifier"
Cohesion: 0.33
Nodes (4): _FakeVerifier, _make_sample_result(), Verdict, VerificationResult

### Community 95 - "extract_document_ids"
Cohesion: 0.40
Nodes (5): extract_document_ids(), Any, Extract unique parent document IDs from segmented or unsegmented passages in…, Multi-hop conjunctive evidence_sets must score 1.0 when segmented passages come…, test_retrieval_metrics_with_segmented_evidence()

### Community 97 - "test_failing_or_malformed_advisor_handled_gracefully"
Cohesion: 0.67
Nodes (3): RuntimeError, Pipeline survives advisor exceptions or None returns without crashing., test_failing_or_malformed_advisor_handled_gracefully()

## Knowledge Gaps
- **499 isolated node(s):** `snapshot_name`, `created_utc`, `source_file`, `pool`, `dev_pool_claims` (+494 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **9 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `MisinformationVerifier` connect `MisinformationVerifier` to `AggregationResult`, `compute_verification_metrics`, `test_query_integrity_and_budgeting.py`, `EvidenceSegmenter`, `TemporalAnalyzer`, `BM25Retriever`, `CorpusManager`, `ConflictReport`, `EvidencePassage`, `routes.py`, `logging.py`, `test_controlled_scenarios.py`, `VerifierRegistry`, `create_app`, `test_lifecycle_and_concurrency.py`, `load_config`, `ThreadSafeModelCache`, `RuleBasedClaimDecomposer`, `eval_passage_budgets.py`, `._retrieve_candidates_multi`, `test_validation_and_config_security.py`, `test_verifier_advisor_policy.py`, `DenseRetriever`, `run_experiments.py`, `ClaimValidationError`, `TransformerNLIClassifier`, `ReasoningAdvice`, `.__init__`, `profile_profile`?**
  _High betweenness centrality (0.071) - this node is a cross-community bridge._
- **Why does `EvidencePassage` connect `EvidencePassage` to `AggregationResult`, `test_nli.py`, `test_query_integrity_and_budgeting.py`, `EvidenceSegmenter`, `classifier.py`, `TemporalAnalyzer`, `BM25Retriever`, `CorpusManager`, `ConflictReport`, `test_reasoning.py`, `MisinformationVerifier`, `create_app`, `test_verifier_advisor_policy.py`, `DenseRetriever`, `ClaimValidationError`, `TransformerNLIClassifier`, `ReasoningAdvice`, `_FakeVerifier`, `extract_document_ids`, `aggregator.py`?**
  _High betweenness centrality (0.042) - this node is a cross-community bridge._
- **Why does `TransformerNLIClassifier` connect `TransformerNLIClassifier` to `create_app`, `test_lifecycle_and_concurrency.py`, `load_config`, `ThreadSafeModelCache`, `test_nli.py`, `._load_model_bundle`, `EvidencePassage`, `classifier.py`, `MisinformationVerifier`, `ClaimValidationError`, `.__init__`, `.classify_pairs`?**
  _High betweenness centrality (0.024) - this node is a cross-community bridge._
- **Are the 25 inferred relationships involving `EvidencePassage` (e.g. with `AggregationResult` and `EvidenceAggregator`) actually correct?**
  _`EvidencePassage` has 25 INFERRED edges - model-reasoned connections that need verification._
- **Are the 25 inferred relationships involving `MisinformationVerifier` (e.g. with `ModelLoadError` and `ThreadSafeModelCache`) actually correct?**
  _`MisinformationVerifier` has 25 INFERRED edges - model-reasoned connections that need verification._
- **Are the 11 inferred relationships involving `ConflictReport` (e.g. with `EvidencePassage` and `NLILabel`) actually correct?**
  _`ConflictReport` has 11 INFERRED edges - model-reasoned connections that need verification._
- **Are the 9 inferred relationships involving `AggregationResult` (e.g. with `EvidencePassage` and `NLILabel`) actually correct?**
  _`AggregationResult` has 9 INFERRED edges - model-reasoned connections that need verification._