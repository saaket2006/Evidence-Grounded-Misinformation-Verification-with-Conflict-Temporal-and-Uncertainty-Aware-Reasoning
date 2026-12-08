# Graph Report - Evidence-Grounded-Misinformation-Verification-with-Conflict-Temporal-and-Uncertainty-Aware-Reasoning  (2026-12-08)

## Corpus Check
- 130 files · ~162,716 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1350 nodes · 2320 edges · 89 communities (73 shown, 16 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 111 edges (avg confidence: 0.5)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `e49b25b9`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- AggregationResult
- test_audit_remediation.py
- Product Requirements Document (PRD)
- Core Principles
- Documentation Architect
- Capabilities
- test_nli.py
- Core Principles
- Capabilities
- dense.py
- API Design Principles Implementation Playbook
- Core Principles
- RuleBasedClaimDecomposer
- Functional Requirements Document (FRD)
- test_lifecycle_and_concurrency.py
- Evidence-Grounded Misinformation Verification with Conflict, Temporal, and Uncertainty-Aware Reasoning
- Non-Functional Requirements Document (NFRD)
- EvidencePassage
- ConflictReport
- test_controlled_scenarios.py
- Evidence-Grounded Multimodal Misinformation Verification with Uncertainty-Aware Reasoning
- 3. Detailed Stage Audits
- 3. Functional Software Requirements
- TemporalAnalyzer
- .save_index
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
- .search
- app.py
- test_reasoning.py
- test_end_to_end.py
- ConflictDetector
- TemporalReport
- ._load_model_bundle
- MisinformationVerifier
- verification.ts
- package.json
- 3. Functional Requirements (FR)
- compilerOptions
- DenseRetriever
- compilerOptions
- .segment_passage
- tsconfig.json
- vite.config.ts
- .search
- test_uncertainty_disabled_respected_by_verifier
- ._load_model
- reset_model_cache
- get_verifier
- BaseNLIClassifier
- ThreadSafeModelCache
- setup_logger
- VerifierRegistry
- TransformerNLIClassifier
- .classify_pairs
- .get_document
- test_verifier_advisor_policy.py
- .get_or_load
- download_data.py
- ._retrieve_candidates_multi
- .aggregate
- .verify
- .rerank
- mock_verifier
- get_verifier
- .warm_up
- test_full_pipeline_compatibility_with_and_without_budget
- sample_context

## God Nodes (most connected - your core abstractions)
1. `EvidencePassage` - 86 edges
2. `MisinformationVerifier` - 65 edges
3. `ConflictReport` - 44 edges
4. `AggregationResult` - 41 edges
5. `DenseRetriever` - 35 edges
6. `TemporalReport` - 35 edges
7. `BM25Retriever` - 32 edges
8. `CorpusManager` - 32 edges
9. `TransformerNLIClassifier` - 30 edges
10. `load_config()` - 29 edges

## Surprising Connections (you probably didn't know these)
- `build_indexes()` --calls--> `BM25Retriever`  [EXTRACTED]
  scripts/build_index.py → src/retrieval/bm25.py
- `build_indexes()` --calls--> `DenseRetriever`  [EXTRACTED]
  scripts/build_index.py → src/retrieval/dense.py
- `build_indexes()` --calls--> `load_config()`  [EXTRACTED]
  scripts/build_index.py → src/utils/config.py
- `evaluate()` --calls--> `MisinformationVerifier`  [EXTRACTED]
  scripts/evaluate.py → src/pipeline/verifier.py
- `run_experiment()` --calls--> `MisinformationVerifier`  [EXTRACTED]
  scripts/run_experiments.py → src/pipeline/verifier.py

## Import Cycles
- None detected.

## Communities (89 total, 16 thin omitted)

### Community 0 - "AggregationResult"
Cohesion: 0.14
Nodes (21): AggregationResult, BaseModel, Verdict, Decision engine and abstention policy for final verdict assignment., Evaluates evidence aggregations, conflict reports, and uncertainty to decide…, Determine verdict and produce an auditable explanation. Returns: Tuple of…, VerificationDecider, Decision and abstention module. (+13 more)

### Community 1 - "test_audit_remediation.py"
Cohesion: 0.07
Nodes (55): evaluate(), main(), Run standalone evaluation on a dataset split and export metrics., load_dataset(), main(), Any, Path, Run the full benchmark experimental suite (Experiments A, B, C, D, E). Outputs… (+47 more)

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
Nodes (15): fixture, Tests for Claim-Evidence NLI classification. Contains both deterministic mocked…, Verify that incomplete or unsupported label configs raise explicit ValueError., Real inference test: Genuine entailment with factual premise., Real inference test: Genuine contradiction with refuted premise., Real inference test: Compatible but distinct topics., Verify that returned probabilities strictly reflect transformer softmax., Verify directional asymmetry: Premise details entail general claim, but not… (+7 more)

### Community 7 - "Core Principles"
Cohesion: 0.08
Nodes (24): 1. Start with requirements, 2. Prefer simplicity, 3. Evaluate technology choices rationally, 4. Design for data integrity, 5. Design schemas around actual access patterns, 6. Treat migrations as production changes, 7. Scale only when justified, 8. Consider the whole system (+16 more)

### Community 8 - "Capabilities"
Cohesion: 0.09
Nodes (22): Application Security Testing, Behavioral Traits, Capabilities, Cloud Security, Compliance & Governance, DevSecOps & Security Automation, Do not use this skill when, Emerging Security Technologies (+14 more)

### Community 9 - "dense.py"
Cohesion: 0.12
Nodes (23): BaseRetriever, ABC, Base interface for evidence retrieval components., Abstract base class for evidence retrieval engines., Lexical BM25 retrieval engine with safe JSON serialization and integrity checks., Corpus management and document loading., Dense semantic retrieval engine using Sentence Transformers with safe loading., Atomically save embeddings, doc_ids, and integrity metadata to disk. (+15 more)

### Community 10 - "API Design Principles Implementation Playbook"
Cohesion: 0.10
Nodes (19): 1. RESTful Design Principles, 2. GraphQL Design Principles, 3. API Versioning Strategies, API Design Principles Implementation Playbook, Best Practices, Common Pitfalls, Core Concepts, GraphQL APIs (+11 more)

### Community 11 - "Core Principles"
Cohesion: 0.10
Nodes (19): 10. Testing, 11. SEO, 1. Follow the existing project architecture, 2. Build for correctness first, 3. Component design, 4. State and data fetching, 5. Responsive design, 6. Accessibility (+11 more)

### Community 12 - "RuleBasedClaimDecomposer"
Cohesion: 0.06
Nodes (44): BaseClaimDecomposer, _extract_subject(), _has_predicate(), ABC, Claim processing and atomic proposition decomposition., Heuristic check that a clause contains a verb/predicate and is not a bare…, Extract the leading subject phrase from a declarative first clause., Abstract interface for claim decomposition. (+36 more)

### Community 13 - "Functional Requirements Document (FRD)"
Cohesion: 0.11
Nodes (18): 10. Audit Trail, 11. Verification Report, 12. Adaptive Verification, 13. Error Handling, 14. Research Support, 15. BERT-Based Evidence Analysis Requirements, 15. Research-Differentiating Functional Requirements, 1. Functional Scope (+10 more)

### Community 14 - "test_lifecycle_and_concurrency.py"
Cohesion: 0.14
Nodes (18): CrossEncoder, is_offline_mode(), ModelLoadError, Thread-safe model caching, offline detection, and verifier lifecycle management., Raised when a model or tokenizer cannot be initialized safely., Return True when Hugging Face / Transformers offline mode is enabled., BaseReranker, ABC (+10 more)

### Community 15 - "Evidence-Grounded Misinformation Verification with Conflict, Temporal, and Uncertainty-Aware Reasoning"
Cohesion: 0.10
Nodes (20): 10. Audit Documentation Suite, 10. Evaluation Metrics, 11. Configuration Guide, 12. Running Tests, 13. Limitations & Future Work, 1. Problem Statement, 2. Proposed Solution, 3. High-Level Architecture (+12 more)

### Community 16 - "Non-Functional Requirements Document (NFRD)"
Cohesion: 0.12
Nodes (16): 10. Maintainability, 11. Research Reproducibility, 12. Ethical and Responsible Behavior, 13. BERT Component Quality Requirements, 13. Research Differentiation Quality Requirements, 1. Purpose, 2. Reliability, 3. Accuracy and Verification Quality (+8 more)

### Community 17 - "EvidencePassage"
Cohesion: 0.07
Nodes (42): EvidenceAggregator, Synthesizes passage-level NLI classifications into a coherent claim-level…, Args: temperature: Softmax / power temperature scaling for relevance weighting.…, Claim-Evidence NLI classifier using pretrained transformer models., EvidencePassage, BaseModel, Structured data models for the verification pipeline., VerificationResult (+34 more)

### Community 18 - "ConflictReport"
Cohesion: 0.26
Nodes (9): ConflictReport, BaseModel, Execute verification pipeline on a single atomic claim proposition., BaseModel, EvidencePassage, Verdict, Parse structured response from LLM output., Analyze evidence and current decision state to provide auditable reasoning… (+1 more)

### Community 19 - "test_controlled_scenarios.py"
Cohesion: 0.25
Nodes (7): Functional tests for controlled synthetic scenarios (temporal evolution,…, NovaTech claim has contradictory press release vs audit report., Acme Corporation dominance superseded by 2024 market shift., Unfounded Martian hallucination should trigger abstention / insufficient…, test_controlled_conflict_detection(), test_controlled_temporal_evolution(), test_controlled_ungrounded_claim()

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

### Community 24 - ".save_index"
Cohesion: 0.15
Nodes (10): migrate_legacy_bm25_pickle(), EvidencePassage, Path, Load and validate BM25 JSON index from disk (never deserializes pickle)., Search BM25 index for the given query., Explicit opt-in migration utility for trusted legacy BM25 pickle indexes. Never…, Simple alphanumeric lowercasing tokenizer for BM25., Build BM25 index from corpus manager documents. (+2 more)

### Community 25 - "SRS.md"
Cohesion: 0.20
Nodes (9): 11. Traceability, 12. Open Design Decisions, 13. Current Research Differentiation Statement, 5. External System Requirements, 6. Security Requirements, 7. Performance Requirements, 9. Research and Evaluation Requirements, Project Title (+1 more)

### Community 26 - "CorpusManager"
Cohesion: 0.14
Nodes (12): build_indexes(), main(), Build and save BM25 and Dense retrieval indexes with corpus integrity metadata., CorpusManager, Path, Manages passage loading, lookup, and metadata for the evidence corpus., Load corpus JSONL into memory., Compute SHA-256 digest of the source corpus file if it exists on disk. (+4 more)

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
Cohesion: 0.07
Nodes (52): Any, Path, _check_bool(), _check_float_range(), _check_int_min(), _check_section_dict(), _check_str(), ConfigurationError (+44 more)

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

### Community 48 - "app.py"
Cohesion: 0.19
Nodes (13): Regression tests for Fix C: Safe evidence passage HTML escaping and XSS…, Verify that script tags in retrieved evidence passages are escaped into text., Verify that HTML special characters in source, date, and temporal notes are…, Verify that passages with None / missing metadata are handled without crashing., Verify that ordinary, clean evidence passages format with correct structure and…, test_html_special_chars_escaped_in_metadata(), test_missing_optional_fields_handled_safely(), test_ordinary_passage_formatting() (+5 more)

### Community 49 - "test_reasoning.py"
Cohesion: 0.16
Nodes (20): BaseReasoningEngine, get_reasoning_engine(), HeuristicReasoningAdvisor, LLMReasoningAdvisor, ABC, Any, Reasoning engine and pluggable LLM advisor for complex verification cases., Pluggable, decoupled LLM reasoning advisor. Supports OpenAI-compatible REST… (+12 more)

### Community 50 - "test_end_to_end.py"
Cohesion: 0.25
Nodes (3): fixture, End-to-end integration tests for the full verification pipeline., verifier()

### Community 51 - "ConflictDetector"
Cohesion: 0.24
Nodes (8): ConflictDetector, EvidencePassage, Analyzes evidence pool for contradictory and opposing claims., Args: balance_threshold: Minimum ratio of minority-to-majority mass to declare…, Unit tests for conflict analysis module., test_mixed_conflicting_evidence(), test_only_contradicting_evidence(), test_only_supporting_evidence()

### Community 52 - "TemporalReport"
Cohesion: 0.13
Nodes (17): BaseModel, Temporal reasoning and chronological consistency analyzer., TemporalReport, Temporal analysis module., EvidencePassage, Multi-signal uncertainty and calibrated confidence estimation., Computes multi-source uncertainty and calibrated confidence., Compute normalized Shannon entropy in [0, 1] for 3-class distribution. (+9 more)

### Community 53 - "._load_model_bundle"
Cohesion: 0.24
Nodes (6): NLILabel, Any, Thread-safe lazy load of tokenizer, model, and label index mapping., Infer canonical NLILabel mapping from a loaded model's configuration., Infer canonical NLILabel mapping from model configuration., Atomically load tokenizer, model, and validated label mapping.

### Community 54 - "MisinformationVerifier"
Cohesion: 0.12
Nodes (15): main(), CLI entry point to verify a single claim using the verification pipeline., Script to verify and inspect representative end-to-end claims across all…, run_representative_inspections(), MisinformationVerifier, Release per-instance references during lifecycle shutdown., Core evidence-grounded misinformation verification system., configs/controlled.yaml threshold keys (confidence, abstention_uncertainty)… (+7 more)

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

### Community 59 - "DenseRetriever"
Cohesion: 0.11
Nodes (32): BM25Retriever, Lexical retriever based on Okapi BM25., DenseRetriever, Dense retriever using bi-encoder sentence embeddings., HybridRetriever, Combines BM25 lexical and Dense semantic retrieval., _make_mini_corpus(), Path (+24 more)

### Community 60 - "compilerOptions"
Cohesion: 0.11
Nodes (18): compilerOptions, allowImportingTsExtensions, isolatedModules, lib, module, moduleDetection, moduleResolution, noEmit (+10 more)

### Community 61 - ".segment_passage"
Cohesion: 0.33
Nodes (4): EvidencePassage, Segment a batch of evidence passages/documents, preserving ordering and…, Split text into sentences while protecting abbreviations and special boundaries., Segment a single document passage into bounded passage units.

### Community 67 - "._load_model"
Cohesion: 0.16
Nodes (8): SentenceTransformer, EvidencePassage, Path, Safely load embeddings using weights_only=True and validate metadata & tensor…, Search dense embeddings using cosine similarity., Load SentenceTransformer with offline-safe handling and clear errors., Thread-safe lazy load of the sentence transformer model., Encode all documents in the corpus and build dense tensor index.

### Community 68 - "reset_model_cache"
Cohesion: 0.16
Nodes (12): Clear all cached models and locks., Reset the shared model cache (intended for tests and shutdown cleanup)., Close and clear all registered verifier instances., Clear the default VerifierRegistry (intended for tests and shutdown cleanup)., reset_model_cache(), reset_verifier_registry(), _clean_registries(), default_remove_check() (+4 more)

### Community 69 - "get_verifier"
Cohesion: 0.21
Nodes (12): get_verifier(), _normalize_config_key(), Any, Path, Resolve and canonicalize a verifier configuration into a deterministic key., Return an existing verifier for the resolved config or initialize one safely., Remove and close a specific verifier instance if present., Convenience accessor for the default VerifierRegistry. (+4 more)

### Community 70 - "BaseNLIClassifier"
Cohesion: 0.22
Nodes (7): BaseNLIClassifier, ABC, EvidencePassage, Base interface for Natural Language Inference (NLI) classifiers., Classify a list of (claim, evidence) pairs into NLI distributions. Returns list…, Evaluate evidence passages against a claim and update passage NLI fields in-…, Abstract interface for claim-evidence NLI classification.

### Community 71 - "ThreadSafeModelCache"
Cohesion: 0.15
Nodes (9): Return diagnostic information about cached models., Thread-safe cache for shared ML models keyed by (model_type, model_name,…, Return a per-device lock for CUDA inference, or a no-op context on CPU., Remove a specific cached model entry., ThreadSafeModelCache, Requirement 1: Concurrent initialization does not duplicate model loading., Requirement 2: Failed initialization does not leave an invalid cached instance., test_concurrent_model_cache_loads_once() (+1 more)

### Community 72 - "setup_logger"
Cohesion: 0.67
Nodes (3): Logger, Configure and return a structured logger., setup_logger()

### Community 73 - "VerifierRegistry"
Cohesion: 0.20
Nodes (7): Thread-safe registry managing reusable MisinformationVerifier instances. -…, Return registry summary statistics., VerifierRegistry, Requirement 4: Different configurations remain isolated and caller dict…, Requirement 3: Identical configurations reuse the same MisinformationVerifier…, test_verifier_registry_isolates_different_and_mutated_configurations(), test_verifier_registry_reuses_identical_configurations()

### Community 74 - "TransformerNLIClassifier"
Cohesion: 0.18
Nodes (10): NLI classifier using pretrained BERT/RoBERTa/DeBERTa models., TransformerNLIClassifier, Verify batch processing and return schema compatibility., Verify that evidence is passed as Premise (Seq A) and claim as Hypothesis (Seq…, Verify that known entity pairs and benchmark phrases cannot trigger hardcoded…, Verify correct label mapping across different model class orderings., test_batch_processing_and_return_schema(), test_label_mapping_verified_configuration() (+2 more)

### Community 75 - ".classify_pairs"
Cohesion: 0.29
Nodes (4): EvidencePassage, Classify pairs into NLI distributions. Args: pairs: List of (claim,…, Classify each evidence passage relative to the claim., Classify an explicit premise-hypothesis pair into an NLI distribution. Args:…

### Community 76 - ".get_document"
Cohesion: 0.33
Nodes (4): Any, EvidencePassage, Retrieve document by ID., Convert a document into a pipeline EvidencePassage object.

### Community 77 - "test_verifier_advisor_policy.py"
Cohesion: 0.09
Nodes (20): Enum, RuntimeError, Evidence aggregation engine synthesizing multiple evidence passages., Evidence aggregation module., Conflict detection and consensus analysis across evidence passages., Conflict analysis module., NLILabel, Verdict (+12 more)

### Community 78 - ".get_or_load"
Cohesion: 0.33
Nodes (3): RLock, Return a cached model or initialize it safely once across threads., T

### Community 79 - "download_data.py"
Cohesion: 0.47
Nodes (5): download_file(), main(), Path, Download FEVER dataset files or create verified benchmark subsets. Supports…, Download a file with fallback handling.

### Community 80 - "._retrieve_candidates_multi"
Cohesion: 0.50
Nodes (3): EvidencePassage, Retrieve candidate passages using the active retrieval strategy., Retrieve and merge candidates across one or more queries, keeping max score per…

### Community 84 - "mock_verifier"
Cohesion: 0.67
Nodes (3): mock_verifier(), fixture, Create a verifier instance with fast mocked subcomponents.

## Knowledge Gaps
- **447 isolated node(s):** `name`, `private`, `version`, `type`, `dev` (+442 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **16 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `MisinformationVerifier` connect `MisinformationVerifier` to `AggregationResult`, `test_audit_remediation.py`, `RuleBasedClaimDecomposer`, `test_lifecycle_and_concurrency.py`, `EvidencePassage`, `ConflictReport`, `test_controlled_scenarios.py`, `TemporalAnalyzer`, `CorpusManager`, `test_validation_and_config_security.py`, `app.py`, `test_end_to_end.py`, `ConflictDetector`, `TemporalReport`, `DenseRetriever`, `test_uncertainty_disabled_respected_by_verifier`, `get_verifier`, `ThreadSafeModelCache`, `VerifierRegistry`, `TransformerNLIClassifier`, `test_verifier_advisor_policy.py`, `._retrieve_candidates_multi`, `.verify`, `mock_verifier`, `get_verifier`, `.warm_up`, `test_full_pipeline_compatibility_with_and_without_budget`?**
  _High betweenness centrality (0.075) - this node is a cross-community bridge._
- **Why does `EvidencePassage` connect `EvidencePassage` to `AggregationResult`, `test_audit_remediation.py`, `test_nli.py`, `dense.py`, `RuleBasedClaimDecomposer`, `test_lifecycle_and_concurrency.py`, `ConflictReport`, `TemporalAnalyzer`, `CorpusManager`, `app.py`, `test_reasoning.py`, `ConflictDetector`, `TemporalReport`, `MisinformationVerifier`, `DenseRetriever`, `BaseNLIClassifier`, `TransformerNLIClassifier`, `test_verifier_advisor_policy.py`, `mock_verifier`, `sample_context`?**
  _High betweenness centrality (0.069) - this node is a cross-community bridge._
- **Why does `CorpusManager` connect `CorpusManager` to `test_validation_and_config_security.py`, `._load_model`, `dense.py`, `.get_document`, `test_lifecycle_and_concurrency.py`, `EvidencePassage`, `MisinformationVerifier`, `.save_index`, `DenseRetriever`?**
  _High betweenness centrality (0.025) - this node is a cross-community bridge._
- **Are the 24 inferred relationships involving `EvidencePassage` (e.g. with `AggregationResult` and `EvidenceAggregator`) actually correct?**
  _`EvidencePassage` has 24 INFERRED edges - model-reasoned connections that need verification._
- **Are the 25 inferred relationships involving `MisinformationVerifier` (e.g. with `ModelLoadError` and `ThreadSafeModelCache`) actually correct?**
  _`MisinformationVerifier` has 25 INFERRED edges - model-reasoned connections that need verification._
- **Are the 11 inferred relationships involving `ConflictReport` (e.g. with `EvidencePassage` and `NLILabel`) actually correct?**
  _`ConflictReport` has 11 INFERRED edges - model-reasoned connections that need verification._
- **Are the 9 inferred relationships involving `AggregationResult` (e.g. with `EvidencePassage` and `NLILabel`) actually correct?**
  _`AggregationResult` has 9 INFERRED edges - model-reasoned connections that need verification._