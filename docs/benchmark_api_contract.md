# Benchmark & Research Artifacts API Contract

**Status:** Stage 1 Shared Contract  
**Scope:** Backend (`src/evaluation/artifacts.py`, `src/api/benchmark_routes.py`, `src/api/schemas.py`) and Frontend (`frontend/src/types/verification.ts`, `frontend/src/services/benchmarks.ts`, `frontend/src/pages/BenchmarksPage.tsx`)  

---

## 1. Architectural Principles & Constraints

1. **Three Scientifically Distinct Sections**:
   - **Authentic FEVER Benchmark (`fever`, `N = 60`)**: Held-out evaluation on `data/processed/test.jsonl` over 100 authentic Wikipedia abstracts (22.5% in-corpus coverage across 40 verifiable claims; zero synthetic passages).
   - **Controlled Scenarios Benchmark (`controlled`, `N = 9`)**: Curated synthetic evaluation on `data/controlled/test.jsonl` over 20 synthetic passages targeting conflicting financial audits, temporal superseding, and ungrounded claims.
   - **Expanded Research & Profiling**: Exploratory passage-budget evaluations (`results/expanded/phase_3_4_2_budget_eval.json`) and diagnostic pipeline profiling (`results/audits/phase_3_4_1_profile.json`). These are **strictly separated** from primary benchmark suites and must never be presented as primary benchmark metrics.
2. **Allowlisted Identifiers Only**:
   - No arbitrary filesystem paths, query-string filenames, or user-supplied paths are accepted.
   - All endpoints resolve artifacts exclusively through static server-side allowlists mapped to `results/`.
3. **Zero ML Model Initialization & Zero Concurrency Lock**:
   - Benchmark and research endpoints MUST NOT call `get_verifier(...)`, MUST NOT acquire `request.app.state.verify_semaphore`, and MUST NOT be gated on `default_verifier_status == "ready"`.
   - `src/evaluation/artifacts.py` MUST NOT import `src/pipeline/lifecycle.py`, `torch`, `transformers`, or `sentence_transformers`.
4. **Honest Provenance & `NOT_EVALUATED` Semantics**:
   - **Historical Run Metadata** (`historical_provenance`): Preserves fields from `results/provenance_sidecar.json`, `results/expanded/manifest.json`, and `results/audits/manifest.json`. Unrecorded fields (`evaluation_timestamp`, `git_commit`, `corpus_sha256_at_run_time`, `index_hashes_at_run_time`, `environment`, `random_seed`) MUST remain `null`.
   - **Current Artifact Integrity** (`artifact_integrity`): Computed at read time via SHA-256 of the file on disk and compared against expected hashes where recorded.
   - **Experiment E (`llm_assisted`)**: Returns HTTP `200 OK` with `llm_status: "NOT_EVALUATED"`, `llm_calls_succeeded: 0`, `null` metric blocks, and `claims_evaluated: []`.

---

## 2. Reconciled Result-Artifact Inventory (`results/`)

The `results/` directory contains **23 files** across four locations:

| Location | Count | Files | Purpose & API Exposure |
| --- | ---: | --- | --- |
| `results/` (FEVER root) | 9 | `baseline.json`, `evidence_aware.json`, `temporal_conflict.json`, `full_system.json`, `llm_assisted.json`, `summary_table.json`, `summary_table.csv`, `provenance_sidecar.json`, `representative_claims_audit.json` | Primary `fever` suite (`summary_table.json` + 5 experiment JSONs), historical provenance sidecar (covers 4 FEVER + 1 controlled artifact), CSV export, and 6-claim qualitative audit (`representative_claims_audit.json`). |
| `results/controlled/` | 7 | `baseline.json`, `evidence_aware.json`, `temporal_conflict.json`, `full_system.json`, `llm_assisted.json`, `summary_table.json`, `summary_table.csv` | Primary `controlled` suite (`summary_table.json` + 5 experiment JSONs) and CSV export. |
| `results/expanded/` | 2 | `manifest.json`, `phase_3_4_2_budget_eval.json` | Exploratory passage-budget research endpoint (`/api/benchmarks/research/expanded-budgets`) and its provenance manifest. |
| `results/audits/` | 5 | `manifest.json`, `phase_3_4_1_profile.json`, `phase_3_4_3_concurrency.json`, `phase_3_4_4_e2e.json`, `phase_3_4_5_audit.json` | Diagnostic profiling endpoint (`/api/benchmarks/research/profiling` from `phase_3_4_1_profile.json` + `manifest.json`), plus archived concurrency, e2e, and reproducibility audit records. |
| **Total** | **23** | | |

---

## 3. Allowlisted Identifiers

| Identifier | Type | Allowlisted Values |
| --- | --- | --- |
| `suite_id` | `Literal["fever", "controlled"]` | `"fever"`, `"controlled"` |
| `experiment_key` | `Literal["baseline", "evidence_aware", "temporal_conflict", "full_system", "llm_assisted"]` | `"baseline"` (Exp A), `"evidence_aware"` (Exp B), `"temporal_conflict"` (Exp C), `"full_system"` (Exp D), `"llm_assisted"` (Exp E) |

---

## 4. Endpoints

All routes are mounted under `/api/benchmarks` (via `APIRouter(prefix="/api/benchmarks", tags=["benchmarks"])` in `src/api/benchmark_routes.py`).

### 4.1 `GET /api/benchmarks/suites`
Lists the two primary benchmark suites (`fever`, `controlled`) with metadata, sample counts, and artifact availability summary.

- **Response (`200 OK`)**: `BenchmarkSuitesResponse`

### 4.2 `GET /api/benchmarks/suites/{suite_id}`
Returns the suite overview: suite metadata, `summary` comparison table (Experiments A–E), per-experiment availability/status index, and suite-level artifact integrity.

- **Path Parameters**: `suite_id: BenchmarkSuiteId` (`"fever" | "controlled"`)
- **Response (`200 OK`)**: `BenchmarkSuiteResponse`
- **Errors**: `404 NOT_FOUND`, `503 ARTIFACT_UNAVAILABLE`, `500 ARTIFACT_INVALID`

### 4.3 `GET /api/benchmarks/suites/{suite_id}/experiments/{experiment_key}`
Returns the full detail payload for a single experiment within a suite, including verification, retrieval, calibration, and abstention metrics, per-claim evaluations, historical provenance, and current SHA-256 artifact integrity.

- **Path Parameters**:
  - `suite_id: BenchmarkSuiteId`
  - `experiment_key: ExperimentKey`
- **Response (`200 OK`)**: `ExperimentDetailResponse`
  - Note: For `experiment_key == "llm_assisted"`, returns `200 OK` with `llm_status: "NOT_EVALUATED"`, `null` metric objects, and `claims_evaluated: []`.
- **Errors**: `404 NOT_FOUND`, `503 ARTIFACT_UNAVAILABLE`, `500 ARTIFACT_INVALID`

### 4.4 `GET /api/benchmarks/research/expanded-budgets`
Returns exploratory passage-budget evaluation results (`results/expanded/phase_3_4_2_budget_eval.json`) paired with manifest provenance (`results/expanded/manifest.json`) and current SHA-256 integrity.

- **Response (`200 OK`)**: `ExpandedBudgetsResponse`
- **Errors**: `503 ARTIFACT_UNAVAILABLE`, `500 ARTIFACT_INVALID`

### 4.5 `GET /api/benchmarks/research/profiling`
Returns diagnostic stage-level latency and memory profiling (`results/audits/phase_3_4_1_profile.json`) paired with manifest provenance (`results/audits/manifest.json`) and current SHA-256 integrity.

- **Response (`200 OK`)**: `ProfilingResponse`
- **Errors**: `503 ARTIFACT_UNAVAILABLE`, `500 ARTIFACT_INVALID`

---

## 5. Error Envelope & HTTP Status Codes

All error responses use the existing `ApiErrorResponse` schema from `src/api/schemas.py`:

```json
{
  "error_code": "NOT_FOUND",
  "message": "Unknown benchmark suite 'unknown'.",
  "details": { "suite_id": "unknown" }
}
```

| HTTP Status | `error_code` | Trigger Condition | Example `details` |
| --- | --- | --- | --- |
| `404` | `NOT_FOUND` | `suite_id` or `experiment_key` is not in the server allowlist. | `{"suite_id": "..."}` or `{"suite_id": "...", "experiment_key": "..."}` |
| `503` | `ARTIFACT_UNAVAILABLE` | Allowlisted artifact file is missing or unreadable on disk. | `{"artifact_id": "fever/full_system", "reason": "file_missing"}` |
| `500` | `ARTIFACT_INVALID` | Artifact JSON is malformed, fails schema validation, or fails expected SHA-256 integrity verification. | `{"artifact_id": "fever/full_system", "reason": "hash_mismatch"}` |
| `500` | `INTERNAL_ERROR` | Unhandled unexpected server exception (existing `src/api/app.py` handler). | `null` |

---

## 6. Shared Schemas (Pydantic v2 & TypeScript)

### 6.1 Common Provenance & Integrity Types

**Python (Pydantic v2)**
```python
BenchmarkSuiteId = Literal["fever", "controlled"]
ExperimentKey = Literal[
    "baseline",
    "evidence_aware",
    "temporal_conflict",
    "full_system",
    "llm_assisted",
]
IntegrityStatus = Literal["valid", "unverified_hash", "missing", "invalid"]
ExperimentStatus = Literal["available", "not_evaluated", "unavailable", "invalid"]

class ArtifactIntegrity(BaseModel):
    artifact_id: str
    relative_path: str
    status: IntegrityStatus
    actual_sha256: Optional[str] = None
    expected_sha256: Optional[str] = None
    hash_verified: Optional[bool] = None
    byte_size: Optional[int] = None

class HistoricalProvenance(BaseModel):
    recorded_in_sidecar: bool
    config_profile: Optional[str] = None
    dataset_split: Optional[str] = None
    generating_script: Optional[str] = None
    evaluation_timestamp: Optional[str] = None
    git_commit: Optional[str] = None
    corpus_sha256_at_run_time: Optional[str] = None
    index_hashes_at_run_time: Optional[Dict[str, Any]] = None
    environment: Optional[Dict[str, Any]] = None
    missing_provenance_fields: List[str] = Field(default_factory=list)
```

**TypeScript**
```ts
export type BenchmarkSuiteKey = 'fever' | 'controlled';
export type ExperimentKey =
  | 'baseline'
  | 'evidence_aware'
  | 'temporal_conflict'
  | 'full_system'
  | 'llm_assisted';
export type IntegrityStatus = 'valid' | 'unverified_hash' | 'missing' | 'invalid';
export type ExperimentStatus = 'available' | 'not_evaluated' | 'unavailable' | 'invalid';

export interface ArtifactIntegrity {
  artifact_id: string;
  relative_path: string;
  status: IntegrityStatus;
  actual_sha256: string | null;
  expected_sha256: string | null;
  hash_verified: boolean | null;
  byte_size: number | null;
}

export interface HistoricalProvenance {
  recorded_in_sidecar: boolean;
  config_profile: string | null;
  dataset_split: string | null;
  generating_script: string | null;
  evaluation_timestamp: string | null;
  git_commit: string | null;
  corpus_sha256_at_run_time: string | null;
  index_hashes_at_run_time: Record<string, unknown> | null;
  environment: Record<string, unknown> | null;
  missing_provenance_fields: string[];
}
```

### 6.2 Suites & Suite Overview (`GET /api/benchmarks/suites`, `GET /api/benchmarks/suites/{suite_id}`)

Note on `SummaryRow`: `summary_table.json` uses human-readable column keys (`"Macro-F1"`, `"Recall@5"`, `"Brier (MC)"`, `"Selective Acc"`). Pydantic models MUST use `ConfigDict(populate_by_name=True)` and `Field(alias=...)` and serialize with `by_alias=True` (via FastAPI `response_model_by_alias=True`, which is the default) so JSON keys match `frontend/src/services/benchmarks.ts` (`SummaryRow`).

**Python (Pydantic v2)**
```python
class BenchmarkSuiteSummaryItem(BaseModel):
    suite_id: BenchmarkSuiteId
    title: str
    description: str
    dataset_path: str
    corpus_info: str
    num_claims: int
    is_synthetic: bool
    ece_bins: int = 5
    available_experiments: int
    total_experiments: int = 5

class BenchmarkSuitesResponse(BaseModel):
    suites: List[BenchmarkSuiteSummaryItem]

class SummaryRow(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    experiment: str = Field(alias="Experiment")
    accuracy: Union[float, Literal["N/A"]] = Field(alias="Accuracy")
    macro_f1: Union[float, Literal["N/A"]] = Field(alias="Macro-F1")
    recall_at_5: Union[float, Literal["N/A"]] = Field(alias="Recall@5")
    mrr: Union[float, Literal["N/A"]] = Field(alias="MRR")
    ece: Union[float, Literal["N/A"]] = Field(alias="ECE")
    brier_mc: Union[float, Literal["N/A"]] = Field(alias="Brier (MC)")
    coverage: Union[float, Literal["N/A"]] = Field(alias="Coverage")
    selective_acc: Union[float, Literal["N/A"]] = Field(alias="Selective Acc")

class ExperimentIndexItem(BaseModel):
    experiment_key: ExperimentKey
    name: str
    status: ExperimentStatus
    llm_status: str
    num_claims: Optional[int] = None
    note: Optional[str] = None
    integrity: ArtifactIntegrity
    historical_provenance: HistoricalProvenance

class BenchmarkSuiteResponse(BaseModel):
    suite_id: BenchmarkSuiteId
    title: str
    description: str
    dataset_path: str
    corpus_info: str
    num_claims: int
    is_synthetic: bool
    ece_bins: int = 5
    summary: List[SummaryRow]
    summary_integrity: ArtifactIntegrity
    experiments: List[ExperimentIndexItem]
```

**TypeScript**
```ts
export interface BenchmarkSuiteSummaryItem {
  suite_id: BenchmarkSuiteKey;
  title: string;
  description: string;
  dataset_path: string;
  corpus_info: string;
  num_claims: number;
  is_synthetic: boolean;
  ece_bins: number;
  available_experiments: number;
  total_experiments: number;
}

export interface BenchmarkSuitesResponse {
  suites: BenchmarkSuiteSummaryItem[];
}

export interface ExperimentIndexItem {
  experiment_key: ExperimentKey;
  name: string;
  status: ExperimentStatus;
  llm_status: string;
  num_claims: number | null;
  note?: string | null;
  integrity: ArtifactIntegrity;
  historical_provenance: HistoricalProvenance;
}

export interface BenchmarkSuiteResponse {
  suite_id: BenchmarkSuiteKey;
  title: string;
  description: string;
  dataset_path: string;
  corpus_info: string;
  num_claims: number;
  is_synthetic: boolean;
  ece_bins: number;
  summary: SummaryRow[];
  summary_integrity: ArtifactIntegrity;
  experiments: ExperimentIndexItem[];
}
```

### 6.3 Experiment Detail (`GET /api/benchmarks/suites/{suite_id}/experiments/{experiment_key}`)

**Python (Pydantic v2)**
```python
class PerClassMetric(BaseModel):
    precision: float
    recall: float
    f1: float
    support: int

class VerificationMetrics(BaseModel):
    accuracy: float
    macro_f1: float
    macro_precision: float
    macro_recall: float
    confusion_matrix: List[List[int]]
    labels: List[VerdictType]
    per_class: Dict[str, PerClassMetric]
    total_evaluated: int

class RetrievalMetrics(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    recall_at_5: float = Field(alias="recall@5")
    precision_at_5: float = Field(alias="precision@5")
    mrr: float

class CalibrationMetrics(BaseModel):
    ece: float
    brier_score: float
    multiclass_brier: float
    normalized_brier: float

class AbstentionMetrics(BaseModel):
    coverage: float
    selective_accuracy: float
    selective_risk: float
    overall_accuracy: float
    covered_count: int
    abstained_count: int
    total_count: int

class EvaluatedClaimRecord(BaseModel):
    id: str
    claim: str
    true_label: VerdictType
    pred_label: VerdictType
    correct: bool
    confidence: float
    uncertainty: float
    conflict_detected: bool
    reasoning: str

class ExperimentDetailResponse(BaseModel):
    suite_id: BenchmarkSuiteId
    experiment_key: ExperimentKey
    name: str
    num_claims: int
    llm_status: str
    llm_calls_succeeded: int
    note: Optional[str] = None
    verification_metrics: Optional[VerificationMetrics] = None
    retrieval_metrics: Optional[RetrievalMetrics] = None
    calibration_metrics: Optional[CalibrationMetrics] = None
    abstention_metrics: Optional[AbstentionMetrics] = None
    claims_evaluated: List[EvaluatedClaimRecord] = Field(default_factory=list)
    integrity: ArtifactIntegrity
    historical_provenance: HistoricalProvenance
```

*(Frontend `ExperimentDetail` in `frontend/src/services/benchmarks.ts` already matches the core metric fields; add `suite_id`, `integrity`, and `historical_provenance`.)*

### 6.4 Expanded Budgets (`GET /api/benchmarks/research/expanded-budgets`)

**Python (Pydantic v2)**
```python
class BudgetSliceMetrics(BaseModel):
    count: int
    accuracy: float
    macro_f1: float
    candidate_recall_at_20: Optional[float] = Field(default=None, alias="candidate_recall@20")
    recall_at_5: Optional[float] = Field(default=None, alias="recall@5")
    precision_at_5: Optional[float] = Field(default=None, alias="precision@5")
    mrr: Optional[float] = None
    ndcg_at_5: Optional[float] = Field(default=None, alias="ndcg@5")
    model_config = ConfigDict(populate_by_name=True)

class BudgetSplitReport(BaseModel):
    num_claims: int
    avg_passages_rerank: float
    max_passages_rerank: int
    rerank_total_s: float
    rerank_per_claim_ms: float
    e2e_total_s: float
    e2e_per_claim_ms: float
    avg_rss_mb: float
    peak_rss_mb: float
    all_claims: BudgetSliceMetrics
    all_verifiable: BudgetSliceMetrics
    in_corpus_verifiable: BudgetSliceMetrics
    absent_verifiable: BudgetSliceMetrics
    nei_claims: BudgetSliceMetrics
    verdict_changes_vs_null: List[Dict[str, Any]]
    retrieval_regressions_vs_null: List[Dict[str, Any]]

class BudgetEvaluationEntry(BaseModel):
    budget_key: str
    budget: Optional[int] = None
    splits: Dict[str, BudgetSplitReport]

class ExpandedBudgetsResponse(BaseModel):
    scope: Literal["exploratory_research_evaluation"] = "exploratory_research_evaluation"
    is_primary_benchmark: Literal[False] = False
    title: str
    description: str
    config_profile: str
    dataset_and_splits: List[str]
    caveats: List[str]
    corpus_sha256: Optional[str] = None
    index_sha256: Dict[str, str] = Field(default_factory=dict)
    budgets: List[BudgetEvaluationEntry]
    integrity: ArtifactIntegrity
    manifest_integrity: ArtifactIntegrity
```

### 6.5 Diagnostic Profiling (`GET /api/benchmarks/research/profiling`)

**Python (Pydantic v2)**
```python
class StageTimingMetric(BaseModel):
    total_s: float
    per_claim_ms: float
    pct_e2e: float

class ProfileSplitReport(BaseModel):
    num_claims: int
    e2e_wall_s: float
    e2e_per_claim_ms: float
    cpu_time_s: float
    cpu_utilization_ratio: float
    avg_rss_mb: float
    peak_rss_mb: float
    avg_counts: Dict[str, float]
    max_counts: Dict[str, int]
    stages: Dict[str, StageTimingMetric]

class ProfileBenchmarkEntry(BaseModel):
    profile_key: str
    config: str
    corpus_docs: int
    cold_init_s: float
    warmup_s: float
    memory_after_warmup_mb: Dict[str, float]
    devices: Dict[str, str]
    splits: Dict[str, ProfileSplitReport]

class ProfilingResponse(BaseModel):
    scope: Literal["diagnostic_profile"] = "diagnostic_profile"
    is_primary_benchmark: Literal[False] = False
    title: str
    description: str
    environment: Dict[str, Any]
    profiles: List[ProfileBenchmarkEntry]
    integrity: ArtifactIntegrity
    manifest_integrity: ArtifactIntegrity
```

---

## 7. Backend Artifact-Loader Interface (`src/evaluation/artifacts.py`)

`src/api/benchmark_routes.py` delegates all file I/O, JSON parsing, SHA-256 verification, and schema validation to `src/evaluation/artifacts.py`.

```python
class ArtifactError(Exception):
    """Base exception for benchmark artifact loading failures."""
    def __init__(self, error_code: str, message: str, status_code: int, details: Optional[Dict[str, Any]] = None): ...

class UnknownArtifactIdentifierError(ArtifactError):
    """Raised when suite_id or experiment_key is outside the allowlist (HTTP 404, NOT_FOUND)."""

class ArtifactUnavailableError(ArtifactError):
    """Raised when an allowlisted artifact file is missing or unreadable (HTTP 503, ARTIFACT_UNAVAILABLE)."""

class ArtifactInvalidError(ArtifactError):
    """Raised when an artifact fails JSON parsing, schema validation, or SHA-256 check (HTTP 500, ARTIFACT_INVALID)."""

class BenchmarkArtifactLoader:
    def __init__(self, results_dir: Optional[Path] = None) -> None: ...
    def list_suites(self) -> BenchmarkSuitesResponse: ...
    def load_suite(self, suite_id: str) -> BenchmarkSuiteResponse: ...
    def load_experiment(self, suite_id: str, experiment_key: str) -> ExperimentDetailResponse: ...
    def load_expanded_budgets(self) -> ExpandedBudgetsResponse: ...
    def load_profiling(self) -> ProfilingResponse: ...
    def verify_artifact_integrity(
        self,
        artifact_id: str,
        relative_path: str,
        expected_sha256: Optional[str] = None,
    ) -> ArtifactIntegrity: ...
```

### Module-Level Convenience Functions
- `get_default_artifact_loader() -> BenchmarkArtifactLoader`
- `list_benchmark_suites() -> BenchmarkSuitesResponse`
- `load_benchmark_suite(suite_id: str) -> BenchmarkSuiteResponse`
- `load_benchmark_experiment(suite_id: str, experiment_key: str) -> ExperimentDetailResponse`
- `load_expanded_budgets() -> ExpandedBudgetsResponse`
- `load_profiling_report() -> ProfilingResponse`

### Exception Handling in FastAPI (`src/api/app.py` / `src/api/benchmark_routes.py`)
Register an `@app.exception_handler(ArtifactError)` in `src/api/app.py` (or handle in `benchmark_routes.py`) that converts `ArtifactError` into:
```python
JSONResponse(
    status_code=exc.status_code,
    content=ApiErrorResponse(
        error_code=exc.error_code,
        message=exc.message,
        details=exc.details,
    ).model_dump(),
)
```
