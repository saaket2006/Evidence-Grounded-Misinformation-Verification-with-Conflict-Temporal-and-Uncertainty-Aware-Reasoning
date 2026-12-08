# Graph Report - Evidence-Grounded-Misinformation-Verification-with-Conflict-Temporal-and-Uncertainty-Aware-Reasoning  (2026-12-07)

## Corpus Check
- 129 files · ~161,356 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1315 nodes · 2254 edges · 81 communities (73 shown, 8 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 111 edges (avg confidence: 0.5)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `e49b25b9`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- ConflictReport
- test_metrics.py
- Product Requirements Document (PRD)
- Core Principles
- Documentation Architect
- Capabilities
- TransformerNLIClassifier
- Core Principles
- Capabilities
- verifier.py
- API Design Principles Implementation Playbook
- Core Principles
- RuleBasedClaimDecomposer
- Functional Requirements Document (FRD)
- CrossEncoderReranker
- Evidence-Grounded Misinformation Verification with Conflict, Temporal, and Uncertainty-Aware Reasoning
- Non-Functional Requirements Document (NFRD)
- EvidencePassage
- test_verifier_advisor_policy.py
- schema.py
- Evidence-Grounded Multimodal Misinformation Verification with Uncertainty-Aware Reasoning
- 3. Detailed Stage Audits
- 3. Functional Software Requirements
- TemporalAnalyzer
- build_index_metadata
- SRS.md
- CorpusManager
- API Design Principles
- 13. BERT-Based Evidence Analysis Module
- System Architecture: Evidence-Grounded Misinformation Verification
- 4. Differentiating Verification Requirements
- 10. Testing Requirements
- test_validation_and_config_security.py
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
- DenseRetriever
- app.py
- test_reasoning.py
- test_end_to_end.py
- compute_retrieval_metrics
- AggregationResult
- ._load_model_bundle
- MisinformationVerifier
- verification.ts
- package.json
- 3. Functional Requirements (FR)
- compilerOptions
- BM25Retriever
- compilerOptions
- .segment_passage
- tsconfig.json
- vite.config.ts
- .search
- test_audit_remediation.py
- is_offline_mode
- lifecycle.py
- get_verifier
- classifier.py
- ThreadSafeModelCache
- logging.py
- VerifierRegistry
- write_json_atomic
- run_experiments.py
- ModelLoadError
- aggregator.py
- .get_or_load
- download_data.py
- analyzer.py

## God Nodes (most connected - your core abstractions)
1. `EvidencePassage` - 84 edges
2. `MisinformationVerifier` - 61 edges
3. `ConflictReport` - 44 edges
4. `AggregationResult` - 41 edges
5. `DenseRetriever` - 35 edges
6. `TemporalReport` - 35 edges
7. `BM25Retriever` - 32 edges
8. `CorpusManager` - 32 edges
9. `TransformerNLIClassifier` - 30 edges
10. `ClaimValidationError` - 27 edges

## Surprising Connections (you probably didn't know these)
- `build_indexes()` --calls--> `BM25Retriever`  [EXTRACTED]
  scripts/build_index.py → src/retrieval/bm25.py
- `build_indexes()` --calls--> `CorpusManager`  [EXTRACTED]
  scripts/build_index.py → src/retrieval/corpus.py
- `build_indexes()` --calls--> `DenseRetriever`  [EXTRACTED]
  scripts/build_index.py → src/retrieval/dense.py
- `build_indexes()` --calls--> `load_config()`  [EXTRACTED]
  scripts/build_index.py → src/utils/config.py
- `evaluate()` --calls--> `compute_abstention_metrics()`  [EXTRACTED]
  scripts/evaluate.py → src/evaluation/metrics.py

## Import Cycles
- None detected.

## Communities (81 total, 8 thin omitted)

### Community 0 - "ConflictReport"
Cohesion: 0.11
Nodes (24): ConflictReport, BaseModel, Conflict detection and consensus analysis across evidence passages., Conflict analysis module., Verdict, Decision engine and abstention policy for final verdict assignment., Evaluates evidence aggregations, conflict reports, and uncertainty to decide…, Determine verdict and produce an auditable explanation. Returns: Tuple of… (+16 more)

### Community 1 - "test_metrics.py"
Cohesion: 0.16
Nodes (19): compute_abstention_metrics(), compute_calibration_metrics(), compute_verification_metrics(), Evaluation metrics for verification, retrieval, uncertainty calibration, and…, Compute Expected Calibration Error (ECE) and Brier Score. Supports both: 1.…, Evaluate abstention behavior: coverage, selective accuracy, and selective risk., Compute Accuracy, Macro-F1, Precision, Recall, and Confusion Matrix across 3…, Metric functions must handle empty/missing inputs gracefully without crashing. (+11 more)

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

### Community 9 - "verifier.py"
Cohesion: 0.15
Nodes (15): End-to-end evidence-grounded misinformation verification pipeline., BaseRetriever, ABC, Base interface for evidence retrieval components., Abstract base class for evidence retrieval engines., Lexical BM25 retrieval engine with safe JSON serialization and integrity checks., Corpus management and document loading., Dense semantic retrieval engine using Sentence Transformers with safe loading. (+7 more)

### Community 10 - "API Design Principles Implementation Playbook"
Cohesion: 0.10
Nodes (19): 1. RESTful Design Principles, 2. GraphQL Design Principles, 3. API Versioning Strategies, API Design Principles Implementation Playbook, Best Practices, Common Pitfalls, Core Concepts, GraphQL APIs (+11 more)

### Community 11 - "Core Principles"
Cohesion: 0.10
Nodes (19): 10. Testing, 11. SEO, 1. Follow the existing project architecture, 2. Build for correctness first, 3. Component design, 4. State and data fetching, 5. Responsive design, 6. Accessibility (+11 more)

### Community 12 - "RuleBasedClaimDecomposer"
Cohesion: 0.11
Nodes (20): BaseClaimDecomposer, ABC, Claim processing and atomic proposition decomposition., Abstract interface for claim decomposition., Decompose a textual claim into atomic subclaims., Deterministic rule-based claim decomposer. Splits compound propositions on…, RuleBasedClaimDecomposer, Claim processing module. (+12 more)

### Community 13 - "Functional Requirements Document (FRD)"
Cohesion: 0.11
Nodes (18): 10. Audit Trail, 11. Verification Report, 12. Adaptive Verification, 13. Error Handling, 14. Research Support, 15. BERT-Based Evidence Analysis Requirements, 15. Research-Differentiating Functional Requirements, 1. Functional Scope (+10 more)

### Community 14 - "CrossEncoderReranker"
Cohesion: 0.13
Nodes (15): CrossEncoder, BaseReranker, ABC, EvidencePassage, Base interface for evidence re-ranking., Re-rank candidate evidence passages relative to the query. Args: query: Claim…, Abstract interface for passage re-ranking., CrossEncoderReranker (+7 more)

### Community 15 - "Evidence-Grounded Misinformation Verification with Conflict, Temporal, and Uncertainty-Aware Reasoning"
Cohesion: 0.10
Nodes (20): 10. Audit Documentation Suite, 10. Evaluation Metrics, 11. Configuration Guide, 12. Running Tests, 13. Limitations & Future Work, 1. Problem Statement, 2. Proposed Solution, 3. High-Level Architecture (+12 more)

### Community 16 - "Non-Functional Requirements Document (NFRD)"
Cohesion: 0.12
Nodes (16): 10. Maintainability, 11. Research Reproducibility, 12. Ethical and Responsible Behavior, 13. BERT Component Quality Requirements, 13. Research Differentiation Quality Requirements, 1. Purpose, 2. Reliability, 3. Accuracy and Verification Quality (+8 more)

### Community 17 - "EvidencePassage"
Cohesion: 0.08
Nodes (34): EvidenceAggregator, Synthesizes passage-level NLI classifications into a coherent claim-level…, Args: temperature: Softmax / power temperature scaling for relevance weighting.…, ConflictDetector, EvidencePassage, Analyzes evidence pool for contradictory and opposing claims., Args: balance_threshold: Minimum ratio of minority-to-majority mass to declare…, EvidencePassage (+26 more)

### Community 18 - "test_verifier_advisor_policy.py"
Cohesion: 0.15
Nodes (15): BaseModel, EvidencePassage, Verdict, Parse structured response from LLM output., Analyze evidence and current decision state to provide auditable reasoning…, ReasoningAdvice, Regression tests for Fix B: Evidence-based verdict and abstention policy…, An advisor suggesting a differing verdict cannot override decider's SUPPORTED… (+7 more)

### Community 19 - "schema.py"
Cohesion: 0.13
Nodes (17): Enum, NLILabel, Structured data models for the verification pipeline., Verdict, VerificationResult, str, scripts/evaluate.py must use evidence_sets, doc_id extraction, and prob_vectors., test_evaluate_script_uses_evidence_sets_and_multiclass_brier() (+9 more)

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

### Community 24 - "build_index_metadata"
Cohesion: 0.14
Nodes (12): migrate_legacy_bm25_pickle(), EvidencePassage, Path, Load and validate BM25 JSON index from disk (never deserializes pickle)., Search BM25 index for the given query., Explicit opt-in migration utility for trusted legacy BM25 pickle indexes. Never…, Simple alphanumeric lowercasing tokenizer for BM25., Build BM25 index from corpus manager documents. (+4 more)

### Community 25 - "SRS.md"
Cohesion: 0.20
Nodes (9): 11. Traceability, 12. Open Design Decisions, 13. Current Research Differentiation Statement, 5. External System Requirements, 6. Security Requirements, 7. Performance Requirements, 9. Research and Evaluation Requirements, Project Title (+1 more)

### Community 26 - "CorpusManager"
Cohesion: 0.13
Nodes (12): CorpusManager, Any, EvidencePassage, Path, Manages passage loading, lookup, and metadata for the evidence corpus., Load corpus JSONL into memory., Retrieve document by ID., Convert a document into a pipeline EvidencePassage object. (+4 more)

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

### Community 32 - "test_validation_and_config_security.py"
Cohesion: 0.06
Nodes (51): Script to verify and inspect representative end-to-end claims across all…, run_representative_inspections(), Path, _check_bool(), _check_float_range(), _check_int_min(), _check_section_dict(), _check_str() (+43 more)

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

### Community 47 - "DenseRetriever"
Cohesion: 0.14
Nodes (15): ClaimValidationError, ValueError, Raised when a submitted claim fails input validation., DenseRetriever, Path, Atomically save embeddings, doc_ids, and integrity metadata to disk., Safely load embeddings using weights_only=True and validate metadata & tensor…, Dense retriever using bi-encoder sentence embeddings. (+7 more)

### Community 48 - "app.py"
Cohesion: 0.16
Nodes (15): cache_resource, Regression tests for Fix C: Safe evidence passage HTML escaping and XSS…, Verify that script tags in retrieved evidence passages are escaped into text., Verify that HTML special characters in source, date, and temporal notes are…, Verify that passages with None / missing metadata are handled without crashing., Verify that ordinary, clean evidence passages format with correct structure and…, test_html_special_chars_escaped_in_metadata(), test_missing_optional_fields_handled_safely() (+7 more)

### Community 49 - "test_reasoning.py"
Cohesion: 0.17
Nodes (19): BaseReasoningEngine, get_reasoning_engine(), HeuristicReasoningAdvisor, LLMReasoningAdvisor, ABC, Any, Reasoning engine and pluggable LLM advisor for complex verification cases., Pluggable, decoupled LLM reasoning advisor. Supports OpenAI-compatible REST… (+11 more)

### Community 50 - "test_end_to_end.py"
Cohesion: 0.25
Nodes (3): fixture, End-to-end integration tests for the full verification pipeline., verifier()

### Community 51 - "compute_retrieval_metrics"
Cohesion: 0.12
Nodes (18): compute_retrieval_metrics(), Compute Recall@k, Precision@k, and MRR for evidence retrieval. Supports both…, Regression tests for benchmark integrity: 1. Experiment E missing results /…, Verify that test split contains claims whose gold evidence is NOT in the corpus…, Verify Experiment E result file has explicit nulls/NOT_EVALUATED and no…, Verify Experiment E row in summary_table.csv and summary_table.json has…, Verify conjunctive multi-hop evidence requires all documents for full recall., Verify disjunctive alternative evidence sets (either set satisfies claim). (+10 more)

### Community 52 - "AggregationResult"
Cohesion: 0.11
Nodes (25): AggregationResult, BaseModel, BaseModel, TemporalReport, EvidencePassage, Computes multi-source uncertainty and calibrated confidence., Compute normalized Shannon entropy in [0, 1] for 3-class distribution., UncertaintyEstimator (+17 more)

### Community 53 - "._load_model_bundle"
Cohesion: 0.14
Nodes (10): NLILabel, Any, EvidencePassage, Thread-safe lazy load of tokenizer, model, and label index mapping., Classify pairs into NLI distributions. Args: pairs: List of (claim,…, Classify each evidence passage relative to the claim., Classify an explicit premise-hypothesis pair into an NLI distribution. Args:…, Infer canonical NLILabel mapping from a loaded model's configuration. (+2 more)

### Community 54 - "MisinformationVerifier"
Cohesion: 0.15
Nodes (11): evaluate(), main(), Run standalone evaluation on a dataset split and export metrics., main(), CLI entry point to verify a single claim using the verification pipeline., MisinformationVerifier, EvidencePassage, Eagerly initialize lazy ML models in a thread-safe manner. (+3 more)

### Community 55 - "verification.ts"
Cohesion: 0.06
Nodes (47): App(), AppShell(), PRIMARY_NAV, EvidenceCard(), ConflictBadge(), NLIStanceBadge(), VerdictBadge(), EvidenceFilter (+39 more)

### Community 56 - "package.json"
Cohesion: 0.06
Nodes (35): dependencies, gsap, @gsap/react, lucide-react, react, react-dom, react-router-dom, devDependencies (+27 more)

### Community 57 - "3. Functional Requirements (FR)"
Cohesion: 0.08
Nodes (24): 1. Product Definition, 2. Target Users, 3. Functional Requirements (FR), 4. Non-Functional Requirements (NFR), 5. Primary User Workflows, 6. Required Interaction States Matrix, 7. Scope Boundaries & Roadmap, 8. Acceptance Criteria Verification (+16 more)

### Community 58 - "compilerOptions"
Cohesion: 0.08
Nodes (23): compilerOptions, allowImportingTsExtensions, isolatedModules, jsx, lib, module, moduleDetection, moduleResolution (+15 more)

### Community 59 - "BM25Retriever"
Cohesion: 0.12
Nodes (25): BM25Retriever, Lexical retriever based on Okapi BM25., _make_mini_corpus(), Path, Regression and security tests for Phase 3.2.1: Safe Index Serialization &…, 5. Modifying the source corpus must trigger a SHA-256 mismatch error on index…, 6. Indexes missing required metadata must be rejected., 7. Dense index loader must reject mismatched tensor row counts or embedding… (+17 more)

### Community 60 - "compilerOptions"
Cohesion: 0.11
Nodes (18): compilerOptions, allowImportingTsExtensions, isolatedModules, lib, module, moduleDetection, moduleResolution, noEmit (+10 more)

### Community 61 - ".segment_passage"
Cohesion: 0.33
Nodes (4): EvidencePassage, Segment a batch of evidence passages/documents, preserving ordering and…, Split text into sentences while protecting abbreviations and special boundaries., Segment a single document passage into bounded passage units.

### Community 66 - "test_audit_remediation.py"
Cohesion: 0.15
Nodes (14): extract_document_ids(), Any, Extract unique parent document IDs from segmented or unsegmented passages in…, Regression tests for Phase 1.5 Audit Remediation. Covers: 1. Document ID…, When uncertainty.enabled is False, UncertaintyEstimator must be bypassed and…, configs/controlled.yaml threshold keys (confidence, abstention_uncertainty)…, Compound claims (>1 subclaim) must populate aggregation, conflict, temporal,…, Segmented passage IDs (doc#s0, doc#s1) must map back to unique doc_ids in rank… (+6 more)

### Community 67 - "is_offline_mode"
Cohesion: 0.15
Nodes (10): SentenceTransformer, is_offline_mode(), Return True when Hugging Face / Transformers offline mode is enabled., EvidencePassage, Search dense embeddings using cosine similarity., Load SentenceTransformer with offline-safe handling and clear errors., Thread-safe lazy load of the sentence transformer model., Encode all documents in the corpus and build dense tensor index. (+2 more)

### Community 68 - "lifecycle.py"
Cohesion: 0.18
Nodes (12): Thread-safe model caching, offline detection, and verifier lifecycle management., Reset the shared model cache (intended for tests and shutdown cleanup)., Close and clear all registered verifier instances., Clear the default VerifierRegistry (intended for tests and shutdown cleanup)., reset_model_cache(), reset_verifier_registry(), _clean_registries(), default_remove_check() (+4 more)

### Community 69 - "get_verifier"
Cohesion: 0.21
Nodes (12): get_verifier(), _normalize_config_key(), Any, Path, Resolve and canonicalize a verifier configuration into a deterministic key., Return an existing verifier for the resolved config or initialize one safely., Remove and close a specific verifier instance if present., Convenience accessor for the default VerifierRegistry. (+4 more)

### Community 70 - "classifier.py"
Cohesion: 0.21
Nodes (8): BaseNLIClassifier, ABC, EvidencePassage, Base interface for Natural Language Inference (NLI) classifiers., Classify a list of (claim, evidence) pairs into NLI distributions. Returns list…, Evaluate evidence passages against a claim and update passage NLI fields in-…, Abstract interface for claim-evidence NLI classification., Claim-Evidence NLI classifier using pretrained transformer models.

### Community 71 - "ThreadSafeModelCache"
Cohesion: 0.15
Nodes (8): Clear all cached models and locks., Return diagnostic information about cached models., Thread-safe cache for shared ML models keyed by (model_type, model_name,…, Return a per-device lock for CUDA inference, or a no-op context on CPU., Remove a specific cached model entry., ThreadSafeModelCache, Requirement 1: Concurrent initialization does not duplicate model loading., test_concurrent_model_cache_loads_once()

### Community 72 - "logging.py"
Cohesion: 0.20
Nodes (9): Logger, build_indexes(), main(), Build and save BM25 and Dense retrieval indexes with corpus integrity metadata., log_stage(), Pipeline stage logger., Log a specific stage in the verification pipeline., Configure and return a structured logger. (+1 more)

### Community 73 - "VerifierRegistry"
Cohesion: 0.20
Nodes (7): Thread-safe registry managing reusable MisinformationVerifier instances. -…, Return registry summary statistics., VerifierRegistry, Requirement 4: Different configurations remain isolated and caller dict…, Requirement 3: Identical configurations reuse the same MisinformationVerifier…, test_verifier_registry_isolates_different_and_mutated_configurations(), test_verifier_registry_reuses_identical_configurations()

### Community 74 - "write_json_atomic"
Cohesion: 0.22
Nodes (9): Compute SHA-256 digest of the source corpus file if it exists on disk., atomic_write_with_temp(), compute_file_sha256(), Any, Path, Write via a sibling temporary file and atomically replace target_path., Atomically write JSON payload to disk., Compute SHA-256 hex digest for a file. (+1 more)

### Community 75 - "run_experiments.py"
Cohesion: 0.43
Nodes (7): load_dataset(), main(), Any, Path, Run the full benchmark experimental suite (Experiments A, B, C, D, E). Outputs…, Load JSONL dataset split., run_experiment()

### Community 76 - "ModelLoadError"
Cohesion: 0.29
Nodes (7): RuntimeError, ModelLoadError, Raised when a model or tokenizer cannot be initialized safely., Requirement 2: Failed initialization does not leave an invalid cached instance., test_failed_initialization_does_not_cache_partial_state(), Pipeline survives advisor exceptions or None returns without crashing., test_failing_or_malformed_advisor_handled_gracefully()

### Community 77 - "aggregator.py"
Cohesion: 0.24
Nodes (4): EvidencePassage, Evidence aggregation engine synthesizing multiple evidence passages., Synthesize evidence passages into aggregate class probabilities and dominant…, Evidence aggregation module.

### Community 78 - ".get_or_load"
Cohesion: 0.33
Nodes (3): RLock, Return a cached model or initialize it safely once across threads., T

### Community 79 - "download_data.py"
Cohesion: 0.47
Nodes (5): download_file(), main(), Path, Download FEVER dataset files or create verified benchmark subsets. Supports…, Download a file with fallback handling.

## Knowledge Gaps
- **447 isolated node(s):** `name`, `private`, `version`, `type`, `dev` (+442 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **8 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `EvidencePassage` connect `EvidencePassage` to `ConflictReport`, `TransformerNLIClassifier`, `verifier.py`, `RuleBasedClaimDecomposer`, `CrossEncoderReranker`, `test_verifier_advisor_policy.py`, `schema.py`, `TemporalAnalyzer`, `CorpusManager`, `DenseRetriever`, `app.py`, `test_reasoning.py`, `AggregationResult`, `MisinformationVerifier`, `BM25Retriever`, `test_audit_remediation.py`, `classifier.py`, `aggregator.py`, `analyzer.py`?**
  _High betweenness centrality (0.078) - this node is a cross-community bridge._
- **Why does `MisinformationVerifier` connect `MisinformationVerifier` to `ConflictReport`, `TransformerNLIClassifier`, `verifier.py`, `RuleBasedClaimDecomposer`, `CrossEncoderReranker`, `EvidencePassage`, `test_verifier_advisor_policy.py`, `schema.py`, `TemporalAnalyzer`, `CorpusManager`, `test_validation_and_config_security.py`, `DenseRetriever`, `app.py`, `test_end_to_end.py`, `AggregationResult`, `BM25Retriever`, `test_audit_remediation.py`, `lifecycle.py`, `get_verifier`, `ThreadSafeModelCache`, `VerifierRegistry`, `run_experiments.py`, `ModelLoadError`?**
  _High betweenness centrality (0.065) - this node is a cross-community bridge._
- **Why does `TransformerNLIClassifier` connect `TransformerNLIClassifier` to `test_validation_and_config_security.py`, `is_offline_mode`, `classifier.py`, `verifier.py`, `ModelLoadError`, `DenseRetriever`, `EvidencePassage`, `schema.py`, `._load_model_bundle`, `MisinformationVerifier`?**
  _High betweenness centrality (0.030) - this node is a cross-community bridge._
- **Are the 24 inferred relationships involving `EvidencePassage` (e.g. with `AggregationResult` and `EvidenceAggregator`) actually correct?**
  _`EvidencePassage` has 24 INFERRED edges - model-reasoned connections that need verification._
- **Are the 25 inferred relationships involving `MisinformationVerifier` (e.g. with `ModelLoadError` and `ThreadSafeModelCache`) actually correct?**
  _`MisinformationVerifier` has 25 INFERRED edges - model-reasoned connections that need verification._
- **Are the 11 inferred relationships involving `ConflictReport` (e.g. with `EvidencePassage` and `NLILabel`) actually correct?**
  _`ConflictReport` has 11 INFERRED edges - model-reasoned connections that need verification._
- **Are the 9 inferred relationships involving `AggregationResult` (e.g. with `EvidencePassage` and `NLILabel`) actually correct?**
  _`AggregationResult` has 9 INFERRED edges - model-reasoned connections that need verification._