# UI/UX Requirements Specification (v1.0)

**Phase:** Phase 2.1 — UI/UX Design and Workflow Finalization  
**Status:** Finalized Specification (Design-Only; No Implementation)  
**Project:** Evidence-Grounded Misinformation Verification with Conflict-, Temporal-, and Uncertainty-Aware Reasoning  

---

## 1. Product Definition

- **Working Product:** Evidence-Grounded Misinformation Verification System
- **Product Type:** Research-oriented web application
- **Primary Objective:** Allow general users to submit claims for evidence-grounded verification and allow researchers to inspect the methodology, experimental performance, evidence handling, calibration, and limitations of the verification system.
- **Core Design Principle:** The interface must communicate **not only what the system concluded**, but **why it reached that conclusion** (evidence, conflict, temporal signals, and decomposition) and **how certain it is** (uncertainty profile and principled abstention).

---

## 2. Target Users

| User Category | Primary Needs | Mapped Workflows |
|---|---|---|
| **General Users** | Submit claims, understand verdicts, inspect supporting/contradicting evidence and plain-language explanations | Workflow A |
| **Researchers / Academics** | Examine methodology, benchmark results (FEVER vs. Controlled), metrics, calibration, abstention, and limitations | Workflow B, Workflow C |
| **Project Maintainers** | Inspect system health, active allowlisted configurations, dataset/corpus scope, and experimental artifact status | Workflow D |

*Note: These are user categories, not authenticated account roles. Authentication is not assumed in the current scope.*

---

## 3. Functional Requirements (FR)

### FR-01 — Application Overview
- **FR-01.1:** Display the system's purpose, core capabilities, and three canonical verdict outcomes (`SUPPORTED`, `CONTRADICTED`, `INSUFFICIENT_EVIDENCE`).
- **FR-01.2:** Explain the multi-stage verification workflow at a high level (Decomposition → Hybrid Retrieval → Segmentation → Cross-Encoder Reranking → DistilBERT NLI → Temporal & Conflict Analysis → Aggregation → Uncertainty & Abstention).
- **FR-01.3:** Provide top-level navigation to **Verify Content**, **Benchmarks**, **Methodology**, and **About & Limitations**.
- **FR-01.4:** Clearly distinguish **implemented** capabilities (textual claim verification, benchmark dashboard) from **planned** capabilities (article/PDF, image, video, persistent history).

### FR-02 — Claim Verification
- **FR-02.1:** Accept textual claims through a labeled multi-line text input, with optional example claim presets.
- **FR-02.2:** Validate empty/whitespace-only inputs and enforce an upper length bound (e.g., 2,000 characters) client- and server-side, preserving user-entered text on validation errors.
- **FR-02.3:** Allow selection from **allowlisted** pipeline configurations only (e.g., `default` [Authentic FEVER 100-doc corpus], `controlled` [Controlled 20-doc conflict/temporal suite], `baseline` [Claim-only, no retrieval]) without exposing filesystem paths (`NFR-05`).
- **FR-02.4:** Allow users to initiate verification with a clear action-oriented control (e.g., *"Verify Claim"*), disabling duplicate submissions while in flight.
- **FR-02.5:** Display explicit processing states and recoverable, human-readable error messages without crashing.
- **FR-02.6:** Display the final verdict using the backend's exact canonical labels:
  - `SUPPORTED`
  - `CONTRADICTED`
  - `INSUFFICIENT_EVIDENCE`

### FR-03 — Verification Report
Each completed verification must render the following strictly from `VerificationResult` (`src/pipeline/schema.py`), without fabricating missing evidence, scores, or explanations:
- **Overall Verdict, Confidence, & Uncertainty:** `verdict`, `confidence`, `uncertainty`, `conflict_detected`.
- **Claim Decomposition:** `subclaims` list (`id`, `text`, `verdict`, `confidence`) and `metadata.subclaim_results` when `len(subclaims) > 1`.
- **Evidence Aggregation:** `metadata.aggregation` (`support_prob`, `contradict_prob`, `neutral_prob`, `effective_mass`, `num_supporting`, `num_contradicting`, `num_neutral`, `num_documents`, `dominant_label`).
- **Conflict Analysis:** `metadata.conflict_report` (`conflict_detected`, `conflict_score`, `support_mass`, `contradict_mass`, `supporting_sources`, `contradicting_sources`, `description`).
- **Temporal Analysis:** `metadata.temporal_report` (`claim_years`, `is_present_oriented`, `has_temporal_mismatch`, `temporal_uncertainty_penalty`, `notes`).
- **Uncertainty Profile:** `metadata.uncertainty_profile` (`total_uncertainty`, `calibrated_confidence`, `entropy_uncertainty`, `conflict_uncertainty`, `retrieval_deficit_uncertainty`, `temporal_uncertainty`, `component_weights`).
- **Reasoning Explanation:** `reasoning` string (and `metadata.reasoning` advisory flags/execution status when present on single-claim results).
- **Mode Transparency:** When `baseline` (`retrieval.enabled: false`) is active, explicitly indicate *"Retrieval disabled (Baseline mode)"* rather than implying no evidence exists in the corpus.

### FR-04 — Evidence Explorer
- **FR-04.1:** Group/filter retrieved `EvidencePassage` items by NLI stance (`SUPPORT`, `CONTRADICT`, `NEUTRAL`), alongside an *"All Evidence"* view.
- **FR-04.2:** Display each passage's text as escaped plain text (never unescaped HTML), `doc_id` / `id`, `retrieval_score`, `relevance_score`, `nli_label`, `nli_score`, and `nli_probs`.
- **FR-04.3:** Display source attribution (`source`) and publication date (`published_date`), or explicit `"N/A"` when unavailable.
- **FR-04.4:** Highlight conflicting evidence pools and temporal flags (`temporal_validity`, `temporal_notes`) using both visual styling and explicit text/icon indicators (`NFR-08`).
- **FR-04.5:** Clearly distinguish **missing/insufficient evidence** (`evidence == []` or low `effective_mass`) from **contradicting evidence** (`CONTRADICTED`).

### FR-05 — Benchmark Dashboard
- **FR-05.1:** Display **Authentic FEVER** (`results/`) and **Controlled Scenarios** (`results/controlled/`) in strictly separate views/tabs.
- **FR-05.2:** Populate Experiments A–D directly from regenerated JSON/CSV result artifacts (`baseline.json`, `evidence_aware.json`, `temporal_conflict.json`, `full_system.json`, `summary_table.json`).
- **FR-05.3:** Display Experiment E (`llm_assisted.json`) explicitly as **`N/A — Not Evaluated`** (`llm_status: "NOT_EVALUATED"`), with no inherited or placeholder metrics.
- **FR-05.4:** Display all implemented metrics: `Accuracy`, `Macro-F1`, `Recall@5`, `Precision@5`, `MRR`, `ECE` (5 equal-width bins), `Multiclass Brier` (and `Normalized Brier`), `Coverage`, `Selective Accuracy`, and `Selective Risk`.
- **FR-05.5:** Display $3 \times 3$ confusion matrices and per-class precision, recall, F1, and support (`SUPPORTED`, `CONTRADICTED`, `INSUFFICIENT_EVIDENCE`).
- **FR-05.6:** Support side-by-side comparison across Experiments A–D within the selected benchmark suite.
- **FR-05.7:** Display dataset metadata (`N=60` FEVER held-out claims over `100` authentic Wikipedia docs with `22.5%` in-corpus coverage vs. `N=9` controlled claims over `20` synthetic docs) and evaluation limitations.

### FR-06 — Methodology
- **FR-06.1:** Explain rule-based claim processing and compound-claim decomposition.
- **FR-06.2:** Explain two-stage hybrid retrieval (BM25 + Dense `all-MiniLM-L6-v2`), sentence segmentation, and cross-encoder reranking (`ms-marco-MiniLM-L-6-v2`).
- **FR-06.3:** Explain DistilBERT MNLI (`distilbert-base-uncased-mnli`) 3-class NLI with premise/hypothesis ordering.
- **FR-06.4:** Explain temporal consistency analysis and conflict detection (`document_aware` pooling).
- **FR-06.5:** Explain 4-signal uncertainty estimation (entropy, conflict, retrieval deficit, temporal penalty) and principled abstention.
- **FR-06.6:** Explain evidence aggregation and authoritative decision thresholds (and advisory-only role of optional LLM reasoning).

### FR-07 — Verification History *(Deferred — Post-Phase 5)*
- **FR-07.1:** Inspect previous verifications.
- **FR-07.2:** Reopen previous reports.
- *Dependency:* Requires persistent storage and an explicit privacy/retention policy (`NFR-12`). Must **not** be shown as active or functional until implemented.

### FR-08 — Article and Document Processing *(Planned — Phase 6)*
- Accept supported article URLs and PDF/document formats; extract factual claims and verify each individually.

### FR-09 — Image Verification *(Planned — Phase 7)*
- Accept supported image formats; extract embedded text via OCR where applicable; assess cross-modal consistency while distinguishing textual consistency from image authenticity.

### FR-10 — Video Verification *(Planned — Phase 8)*
- Accept supported video formats; transcribe speech; extract keyframes for multimodal analysis; disclose scope and limitations.

### FR-11 — About and Limitations
- Explain the research objective, dataset provenance (`FEVER` vs. `Controlled`), known technical limitations (100-doc corpus scope, regex temporal heuristics, rule-based decomposition, unexecuted Exp E), and implemented vs. planned roadmap.

---

## 4. Non-Functional Requirements (NFR)

| ID | Category | Requirement |
|---|---|---|
| **NFR-01** | Usability | Navigation and claim verification workflows must be clear to non-technical users, using progressive disclosure for dense diagnostics. |
| **NFR-02** | Responsiveness | Adapt layouts intentionally across desktop, tablet, and mobile viewports without horizontal overflow. |
| **NFR-03** | Performance | Keep UI responsive during inference; report backend model inference latency separately from UI loading. |
| **NFR-04** | Reliability | Failed or timed-out API requests must show recoverable, plain-language errors without crashing the app. |
| **NFR-05** | Security | Validate/bound inputs, restrict config selection to server-side allowlists, treat retrieved evidence as untrusted text (no raw HTML injection), and never expose secrets or stack traces. |
| **NFR-06** | Data Integrity | All benchmark figures must originate directly from actual `results/` and `results/controlled/` JSON/CSV artifacts. |
| **NFR-07** | Explainability | Every verdict must be accompanied by retrieved evidence (when retrieval is enabled) and available reasoning/uncertainty signals. |
| **NFR-08** | Accessibility | Target **WCAG 2.2 AA**: semantic HTML, full keyboard navigation, visible focus rings, sufficient contrast, and never relying on color alone for verdicts/stances. |
| **NFR-09** | Maintainability | Separate UI components, API client/contract layer, state management, and chart/visualization logic. |
| **NFR-10** | Compatibility | Support current major desktop browsers (Chrome, Edge, Firefox, Safari). |
| **NFR-11** | Transparency | Expose uncertainty, abstention, and unfavorable/limited benchmark outcomes (e.g., `22.5%` FEVER corpus coverage, Exp E `N/A`) honestly. |
| **NFR-12** | Privacy | Do not claim persistent storage, confidentiality, or deletion capabilities unless implemented and verified. |

---

## 5. Primary User Workflows

### Workflow A — General Claim Verification
1. User opens Application Overview and navigates to **Verify Content**.
2. User enters a textual claim (or selects a sample preset) and optionally chooses an allowlisted mode (`default` / `controlled` / `baseline`).
3. User clicks **Verify Claim**; client validates non-empty and max-length constraints.
4. UI displays a non-blocking loading/processing state.
5. Backend returns `VerificationResult`.
6. User inspects the Verdict badge, Confidence/Uncertainty meters, plain-language Reasoning, and Supporting/Contradicting/Neutral Evidence tabs.

### Workflow B — Researcher Evaluates System Performance
1. Researcher navigates to **Benchmarks**.
2. Researcher selects **Authentic FEVER (`N=60`)** or **Controlled Scenarios (`N=9`)**.
3. Researcher inspects summary metrics across Experiments A–D and confirms Experiment E is `N/A — Not Evaluated`.
4. Researcher compares Accuracy, Macro-F1, Recall@5, MRR, ECE, Multiclass Brier, Coverage, and Selective Accuracy, plus $3 \times 3$ confusion matrices and per-class scores.
5. Researcher reviews dataset scope and evaluation limitations.

### Workflow C — Researcher Understands a Verification
1. Researcher submits a compound, conflicting, or time-sensitive claim.
2. Researcher inspects **Claim Decomposition** (`subclaims` and `subclaim_results`).
3. Researcher explores **Supporting**, **Contradicting**, and **Neutral** evidence passages with NLI probabilities and `doc_id` provenance.
4. Researcher inspects **Conflict Analysis** (mass balance, conflict score) and **Temporal Analysis** (year alignment, outdated/mismatch penalties).
5. Researcher inspects the 4-signal **Uncertainty Profile** and **Decision Threshold** outcome (including abstention rationale).

### Workflow D — Project Maintainer Checks System Status & Configurations
1. Maintainer opens **About & Limitations** or system status indicator.
2. Maintainer verifies backend health, loaded corpus/index mode (`default` vs. `controlled`), active model identifiers, and Experiment E status (`NOT_EVALUATED`).

---

## 6. Required Interaction States Matrix

| State | Trigger | Required UI Behavior |
|---|---|---|
| **Default / Empty** | Initial load of Verify Content | Empty input with placeholder, sample claim selector, and clear primary CTA. |
| **Validation Error** | Empty, whitespace, or >2,000-char input | Inline accessible error message; user text preserved; no API call sent. |
| **Loading / Processing** | Valid claim submitted | Disabled submit button, progress/spinner indicator, and elapsed inference timer. |
| **Success (Single / Compound)** | Valid `VerificationResult` returned | Full Verification Report + Evidence Explorer; compound claims additionally show subclaim breakdown. |
| **No Evidence / Baseline** | `evidence == []` or `baseline` mode | Explicit distinction between *"No matching passages in corpus"* vs. *"Retrieval disabled (Baseline)"*. |
| **Unavailable / Error** | Network timeout, 5xx, or missing artifact | Recoverable alert banner with retry action; no stack trace or crash. |

---

## 7. Scope Boundaries & Roadmap

| Capability | Target Phase | Availability |
|---|---|---|
| Methodology & Limitations design | Phase 2 | Designed in Phase 2; implemented in Phase 4–5 |
| Textual claim verification UI & API | Phase 4 | Core functionality |
| Benchmark Dashboard (FEVER & Controlled) | Phase 5 | Real `results/` & `results/controlled/` data |
| Article & PDF verification | Phase 6 | Planned |
| Image verification (OCR & cross-modal) | Phase 7 | Planned |
| Video verification (transcription & frames) | Phase 8 | Planned |
| Persistent Verification History | Later | Subject to persistence & privacy design |

*The existing Streamlit UI (`ui/app.py`) remains untouched and operational throughout Phase 2.*

---

## 8. Acceptance Criteria Verification

1. **Every major feature has a defined FR:** Covered by `FR-01` through `FR-11`.
2. **Each requirement has a corresponding workflow:** Covered by Workflows A–D.
3. **Every planned feature has a defined phase:** Covered in Section 7 (`FR-07`–`FR-10`).
4. **Verification report's required information is specified:** Mapped 1:1 to `VerificationResult` in `FR-03` & `FR-04`.
5. **Benchmark visualizations have defined data sources:** Mapped to `results/` and `results/controlled/` JSON/CSV files in `FR-05`.
6. **Error, empty, loading, and unavailable states are accounted for:** Defined in Section 6.
7. **Frontend–backend contract can be designed without guessing:** All fields, enums, config modes, and null/N/A states match the verified Phase 1.5 backend.
