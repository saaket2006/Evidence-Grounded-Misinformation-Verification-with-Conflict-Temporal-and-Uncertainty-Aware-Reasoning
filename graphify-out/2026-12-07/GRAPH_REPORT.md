# Graph Report - Evidence-Grounded-Misinformation-Verification-with-Conflict-Temporal-and-Uncertainty-Aware-Reasoning  (2026-12-07)

## Corpus Check
- 127 files · ~159,197 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1231 nodes · 2068 edges · 65 communities (58 shown, 7 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 104 edges (avg confidence: 0.5)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `e49b25b9`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- ConflictReport
- test_audit_remediation.py
- Product Requirements Document (PRD)
- Core Principles
- Documentation Architect
- Capabilities
- TransformerNLIClassifier
- Core Principles
- Capabilities
- bm25.py
- API Design Principles Implementation Playbook
- Core Principles
- RuleBasedClaimDecomposer
- Functional Requirements Document (FRD)
- CrossEncoderReranker
- Evidence-Grounded Misinformation Verification with Conflict, Temporal, and Uncertainty-Aware Reasoning
- Non-Functional Requirements Document (NFRD)
- test_evidence_granularity.py
- ReasoningAdvice
- verifier.py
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
- load_config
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
- logging.py
- Phase One Initial Audit Assessment
- 2. Identified Limitations and Technical Boundaries
- DenseRetriever
- app.py
- test_reasoning.py
- test_end_to_end.py
- .load_index
- EvidencePassage
- NLILabel
- verification.ts
- package.json
- 3. Functional Requirements (FR)
- compilerOptions
- test_index_integrity.py
- compilerOptions
- .segment_passage
- tsconfig.json
- vite.config.ts
- .search

## God Nodes (most connected - your core abstractions)
1. `EvidencePassage` - 84 edges
2. `MisinformationVerifier` - 52 edges
3. `ConflictReport` - 44 edges
4. `AggregationResult` - 41 edges
5. `TemporalReport` - 35 edges
6. `BM25Retriever` - 32 edges
7. `DenseRetriever` - 30 edges
8. `CorpusManager` - 29 edges
9. `ClaimValidationError` - 27 edges
10. `UncertaintyProfile` - 26 edges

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

## Communities (65 total, 7 thin omitted)

### Community 0 - "ConflictReport"
Cohesion: 0.08
Nodes (41): AggregationResult, BaseModel, ConflictReport, BaseModel, Verdict, Decision engine and abstention policy for final verdict assignment., Evaluates evidence aggregations, conflict reports, and uncertainty to decide…, Determine verdict and produce an auditable explanation. Returns: Tuple of… (+33 more)

### Community 1 - "test_audit_remediation.py"
Cohesion: 0.05
Nodes (65): evaluate(), main(), Run standalone evaluation on a dataset split and export metrics., load_dataset(), main(), Any, Path, Run the full benchmark experimental suite (Experiments A, B, C, D, E). Outputs… (+57 more)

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
Cohesion: 0.05
Nodes (39): BaseNLIClassifier, ABC, EvidencePassage, Base interface for Natural Language Inference (NLI) classifiers., Classify a list of (claim, evidence) pairs into NLI distributions. Returns list…, Evaluate evidence passages against a claim and update passage NLI fields in-…, Abstract interface for claim-evidence NLI classification., EvidencePassage (+31 more)

### Community 7 - "Core Principles"
Cohesion: 0.08
Nodes (24): 1. Start with requirements, 2. Prefer simplicity, 3. Evaluate technology choices rationally, 4. Design for data integrity, 5. Design schemas around actual access patterns, 6. Treat migrations as production changes, 7. Scale only when justified, 8. Consider the whole system (+16 more)

### Community 8 - "Capabilities"
Cohesion: 0.09
Nodes (22): Application Security Testing, Behavioral Traits, Capabilities, Cloud Security, Compliance & Governance, DevSecOps & Security Automation, Do not use this skill when, Emerging Security Technologies (+14 more)

### Community 9 - "bm25.py"
Cohesion: 0.14
Nodes (22): BaseRetriever, ABC, Base interface for evidence retrieval components., Abstract base class for evidence retrieval engines., Lexical BM25 retrieval engine with safe JSON serialization and integrity checks., Corpus management and document loading., Dense semantic retrieval engine using Sentence Transformers with safe loading., Hybrid retrieval combining lexical (BM25) and dense semantic search. (+14 more)

### Community 10 - "API Design Principles Implementation Playbook"
Cohesion: 0.10
Nodes (19): 1. RESTful Design Principles, 2. GraphQL Design Principles, 3. API Versioning Strategies, API Design Principles Implementation Playbook, Best Practices, Common Pitfalls, Core Concepts, GraphQL APIs (+11 more)

### Community 11 - "Core Principles"
Cohesion: 0.10
Nodes (19): 10. Testing, 11. SEO, 1. Follow the existing project architecture, 2. Build for correctness first, 3. Component design, 4. State and data fetching, 5. Responsive design, 6. Accessibility (+11 more)

### Community 12 - "RuleBasedClaimDecomposer"
Cohesion: 0.16
Nodes (13): BaseClaimDecomposer, ABC, Claim processing and atomic proposition decomposition., Abstract interface for claim decomposition., Decompose a textual claim into atomic subclaims., Deterministic rule-based claim decomposer. Splits compound propositions on…, RuleBasedClaimDecomposer, Claim processing module. (+5 more)

### Community 13 - "Functional Requirements Document (FRD)"
Cohesion: 0.11
Nodes (18): 10. Audit Trail, 11. Verification Report, 12. Adaptive Verification, 13. Error Handling, 14. Research Support, 15. BERT-Based Evidence Analysis Requirements, 15. Research-Differentiating Functional Requirements, 1. Functional Scope (+10 more)

### Community 14 - "CrossEncoderReranker"
Cohesion: 0.13
Nodes (14): CrossEncoder, BaseReranker, ABC, EvidencePassage, Base interface for evidence re-ranking., Re-rank candidate evidence passages relative to the query. Args: query: Claim…, Abstract interface for passage re-ranking., CrossEncoderReranker (+6 more)

### Community 15 - "Evidence-Grounded Misinformation Verification with Conflict, Temporal, and Uncertainty-Aware Reasoning"
Cohesion: 0.10
Nodes (20): 10. Audit Documentation Suite, 10. Evaluation Metrics, 11. Configuration Guide, 12. Running Tests, 13. Limitations & Future Work, 1. Problem Statement, 2. Proposed Solution, 3. High-Level Architecture (+12 more)

### Community 16 - "Non-Functional Requirements Document (NFRD)"
Cohesion: 0.12
Nodes (16): 10. Maintainability, 11. Research Reproducibility, 12. Ethical and Responsible Behavior, 13. BERT Component Quality Requirements, 13. Research Differentiation Quality Requirements, 1. Purpose, 2. Reliability, 3. Accuracy and Verification Quality (+8 more)

### Community 17 - "test_evidence_granularity.py"
Cohesion: 0.08
Nodes (28): EvidenceAggregator, EvidencePassage, Synthesizes passage-level NLI classifications into a coherent claim-level…, Args: temperature: Softmax / power temperature scaling for relevance weighting.…, Synthesize evidence passages into aggregate class probabilities and dominant…, Evidence aggregation module., EvidenceSegmenter, Configurable segmenter decomposing long documents into granular evidence units. (+20 more)

### Community 18 - "ReasoningAdvice"
Cohesion: 0.13
Nodes (15): EvidencePassage, Retrieve candidate passages using the active retrieval strategy., Execute verification pipeline on a single atomic claim proposition., BaseModel, EvidencePassage, Verdict, Parse structured response from LLM output., Analyze evidence and current decision state to provide auditable reasoning… (+7 more)

### Community 19 - "verifier.py"
Cohesion: 0.09
Nodes (32): Enum, main(), CLI entry point to verify a single claim using the verification pipeline., BaseModel, Structured data models for the verification pipeline., SubClaim, Verdict, VerificationResult (+24 more)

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
Cohesion: 0.15
Nodes (12): EvidencePassage, Analyzes temporal context, publication dates, and chronological validity., Extract explicit 4-digit calendar years from text., Extract year from an ISO date string or year string., Assess temporal alignment between claim and retrieved evidence., TemporalAnalyzer, Temporal analysis module., Unit tests for temporal reasoning module. (+4 more)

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

### Community 32 - "load_config"
Cohesion: 0.11
Nodes (32): Script to verify and inspect representative end-to-end claims across all…, run_representative_inspections(), Path, _check_bool(), _check_float_range(), _check_int_min(), _check_section_dict(), _check_str() (+24 more)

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

### Community 44 - "logging.py"
Cohesion: 0.08
Nodes (29): Logger, download_file(), main(), Path, Download FEVER dataset files or create verified benchmark subsets. Supports…, Download a file with fallback handling., decode_fever_title(), fetch_wikipedia_articles() (+21 more)

### Community 45 - "Phase One Initial Audit Assessment"
Cohesion: 0.18
Nodes (10): 1. System & Execution Environment, 2. Models & Offline Inference Verification, 3. Dataset & Index State, 4. Findings Classified by Severity, 5. Immediate Action Plan, Critical Findings, High Findings, Low Findings (+2 more)

### Community 46 - "2. Identified Limitations and Technical Boundaries"
Cohesion: 0.20
Nodes (9): 1. Executive Summary, 2.1 External LLM Reasoning Layer (Experiment E), 2.2 Syntactic Rule-Based Claim Decomposition, 2.3 Evidence Corpus Scale, 2.4 Temporal Expression Extraction, 2.5 Cross-Encoder Context Window Limit, 2.6 Domain Transfer & Threshold Sensitivity, 2. Identified Limitations and Technical Boundaries (+1 more)

### Community 47 - "DenseRetriever"
Cohesion: 0.14
Nodes (14): SentenceTransformer, DenseRetriever, EvidencePassage, Search dense embeddings using cosine similarity., Dense retriever using bi-encoder sentence embeddings., Lazy load the sentence transformer model., Encode all documents in the corpus and build dense tensor index., HybridRetriever (+6 more)

### Community 48 - "app.py"
Cohesion: 0.16
Nodes (15): cache_resource, Regression tests for Fix C: Safe evidence passage HTML escaping and XSS…, Verify that script tags in retrieved evidence passages are escaped into text., Verify that HTML special characters in source, date, and temporal notes are…, Verify that passages with None / missing metadata are handled without crashing., Verify that ordinary, clean evidence passages format with correct structure and…, test_html_special_chars_escaped_in_metadata(), test_missing_optional_fields_handled_safely() (+7 more)

### Community 49 - "test_reasoning.py"
Cohesion: 0.16
Nodes (20): BaseReasoningEngine, get_reasoning_engine(), HeuristicReasoningAdvisor, LLMReasoningAdvisor, ABC, Any, Reasoning engine and pluggable LLM advisor for complex verification cases., Pluggable, decoupled LLM reasoning advisor. Supports OpenAI-compatible REST… (+12 more)

### Community 50 - "test_end_to_end.py"
Cohesion: 0.25
Nodes (3): fixture, End-to-end integration tests for the full verification pipeline., verifier()

### Community 51 - ".load_index"
Cohesion: 0.40
Nodes (3): Path, Safely load embeddings using weights_only=True and validate metadata & tensor…, Atomically save embeddings, doc_ids, and integrity metadata to disk.

### Community 52 - "EvidencePassage"
Cohesion: 0.13
Nodes (21): Evidence aggregation engine synthesizing multiple evidence passages., EvidencePassage, BaseModel, Temporal reasoning and chronological consistency analyzer., TemporalReport, Multi-signal uncertainty and calibrated confidence estimation., Computes multi-source uncertainty and calibrated confidence., Compute normalized Shannon entropy in [0, 1] for 3-class distribution. (+13 more)

### Community 53 - "NLILabel"
Cohesion: 0.17
Nodes (12): ConflictDetector, EvidencePassage, Conflict detection and consensus analysis across evidence passages., Analyzes evidence pool for contradictory and opposing claims., Args: balance_threshold: Minimum ratio of minority-to-majority mass to declare…, Conflict analysis module., NLILabel, str (+4 more)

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

### Community 59 - "test_index_integrity.py"
Cohesion: 0.14
Nodes (19): _make_mini_corpus(), Path, Regression and security tests for Phase 3.2.1: Safe Index Serialization &…, 5. Modifying the source corpus must trigger a SHA-256 mismatch error on index…, 6. Indexes missing required metadata must be rejected., 7. Dense index loader must reject mismatched tensor row counts or embedding…, 8. Both standard (FEVER) and controlled indexes load cleanly with integrity…, 1. Successful BM25 JSON save/load preserves exact retrieval results and scores. (+11 more)

### Community 60 - "compilerOptions"
Cohesion: 0.11
Nodes (18): compilerOptions, allowImportingTsExtensions, isolatedModules, lib, module, moduleDetection, moduleResolution, noEmit (+10 more)

### Community 61 - ".segment_passage"
Cohesion: 0.33
Nodes (4): EvidencePassage, Segment a batch of evidence passages/documents, preserving ordering and…, Split text into sentences while protecting abbreviations and special boundaries., Segment a single document passage into bounded passage units.

## Knowledge Gaps
- **447 isolated node(s):** `name`, `private`, `version`, `type`, `dev` (+442 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **7 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `EvidencePassage` connect `EvidencePassage` to `ConflictReport`, `test_audit_remediation.py`, `TransformerNLIClassifier`, `bm25.py`, `CrossEncoderReranker`, `DenseRetriever`, `app.py`, `test_evidence_granularity.py`, `test_reasoning.py`, `verifier.py`, `ReasoningAdvice`, `NLILabel`, `TemporalAnalyzer`, `BM25Retriever`, `CorpusManager`?**
  _High betweenness centrality (0.072) - this node is a cross-community bridge._
- **Why does `MisinformationVerifier` connect `verifier.py` to `load_config`, `test_audit_remediation.py`, `ConflictReport`, `TransformerNLIClassifier`, `RuleBasedClaimDecomposer`, `logging.py`, `CrossEncoderReranker`, `DenseRetriever`, `app.py`, `test_evidence_granularity.py`, `ReasoningAdvice`, `test_end_to_end.py`, `EvidencePassage`, `NLILabel`, `TemporalAnalyzer`, `BM25Retriever`, `CorpusManager`?**
  _High betweenness centrality (0.051) - this node is a cross-community bridge._
- **Why does `TransformerNLIClassifier` connect `TransformerNLIClassifier` to `load_config`, `verifier.py`, `EvidencePassage`, `NLILabel`?**
  _High betweenness centrality (0.022) - this node is a cross-community bridge._
- **Are the 24 inferred relationships involving `EvidencePassage` (e.g. with `AggregationResult` and `EvidenceAggregator`) actually correct?**
  _`EvidencePassage` has 24 INFERRED edges - model-reasoned connections that need verification._
- **Are the 22 inferred relationships involving `MisinformationVerifier` (e.g. with `EvidenceAggregator` and `RuleBasedClaimDecomposer`) actually correct?**
  _`MisinformationVerifier` has 22 INFERRED edges - model-reasoned connections that need verification._
- **Are the 11 inferred relationships involving `ConflictReport` (e.g. with `EvidencePassage` and `NLILabel`) actually correct?**
  _`ConflictReport` has 11 INFERRED edges - model-reasoned connections that need verification._
- **Are the 9 inferred relationships involving `AggregationResult` (e.g. with `EvidencePassage` and `NLILabel`) actually correct?**
  _`AggregationResult` has 9 INFERRED edges - model-reasoned connections that need verification._