"""Pydantic v2 response schemas for benchmark and research artifact endpoints."""

from typing import Any, Dict, List, Literal, Optional, Union
from pydantic import BaseModel, ConfigDict, Field


VerdictType = Literal["SUPPORTED", "CONTRADICTED", "INSUFFICIENT_EVIDENCE"]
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
    """Runtime SHA-256 integrity status of an artifact file on disk."""

    artifact_id: str
    relative_path: str
    status: IntegrityStatus
    actual_sha256: Optional[str] = None
    expected_sha256: Optional[str] = None
    hash_verified: Optional[bool] = None
    byte_size: Optional[int] = None


class HistoricalProvenance(BaseModel):
    """Historical provenance metadata recorded at experiment run time."""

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


class BenchmarkSuiteSummaryItem(BaseModel):
    """High-level metadata and availability summary for a benchmark suite."""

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
    """Response payload for GET /api/benchmarks/suites."""

    suites: List[BenchmarkSuiteSummaryItem]


class SummaryRow(BaseModel):
    """Single row in a benchmark suite's summary comparison table."""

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
    """Per-experiment index entry within a benchmark suite overview."""

    experiment_key: ExperimentKey
    name: str
    status: ExperimentStatus
    llm_status: str
    num_claims: Optional[int] = None
    note: Optional[str] = None
    integrity: ArtifactIntegrity
    historical_provenance: HistoricalProvenance


class BenchmarkSuiteResponse(BaseModel):
    """Response payload for GET /api/benchmarks/suites/{suite_id}."""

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


class PerClassMetric(BaseModel):
    """Precision, recall, F1, and support for a single verdict class."""

    precision: float
    recall: float
    f1: float
    support: int


class VerificationMetrics(BaseModel):
    """Aggregate classification metrics for an evaluated experiment."""

    accuracy: float
    macro_f1: float
    macro_precision: float
    macro_recall: float
    confusion_matrix: List[List[int]]
    labels: List[VerdictType]
    per_class: Dict[str, PerClassMetric]
    total_evaluated: int


class RetrievalMetrics(BaseModel):
    """Passage retrieval quality metrics."""

    model_config = ConfigDict(populate_by_name=True)

    recall_at_5: float = Field(alias="recall@5")
    precision_at_5: float = Field(alias="precision@5")
    mrr: float


class CalibrationMetrics(BaseModel):
    """Confidence calibration metrics."""

    ece: float
    brier_score: float
    multiclass_brier: float
    normalized_brier: float


class AbstentionMetrics(BaseModel):
    """Selective prediction and abstention metrics."""

    coverage: float
    selective_accuracy: float
    selective_risk: float
    overall_accuracy: float
    covered_count: int
    abstained_count: int
    total_count: int


class EvaluatedClaimRecord(BaseModel):
    """Per-claim evaluation record from an experiment artifact."""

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
    """Response payload for GET /api/benchmarks/suites/{suite_id}/experiments/{experiment_key}."""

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


class BudgetSliceMetrics(BaseModel):
    """Slice-level metrics for an exploratory passage-budget evaluation."""

    model_config = ConfigDict(populate_by_name=True)

    count: int
    accuracy: float
    macro_f1: float
    candidate_recall_at_20: Optional[float] = Field(default=None, alias="candidate_recall@20")
    recall_at_5: Optional[float] = Field(default=None, alias="recall@5")
    precision_at_5: Optional[float] = Field(default=None, alias="precision@5")
    mrr: Optional[float] = None
    ndcg_at_5: Optional[float] = Field(default=None, alias="ndcg@5")


class BudgetSplitReport(BaseModel):
    """Evaluation report for a single dataset split under a passage budget."""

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
    """Passage-budget configuration and its per-split evaluation results."""

    budget_key: str
    budget: Optional[int] = None
    splits: Dict[str, BudgetSplitReport]


class ExpandedBudgetsResponse(BaseModel):
    """Response payload for GET /api/benchmarks/research/expanded-budgets."""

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


class StageTimingMetric(BaseModel):
    """Latency breakdown for a single pipeline stage."""

    total_s: float
    per_claim_ms: float
    pct_e2e: float


class ProfileSplitReport(BaseModel):
    """Diagnostic timing and memory metrics for a profiled dataset split."""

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
    """Diagnostic profiling entry for a configuration profile."""

    profile_key: str
    config: str
    corpus_docs: int
    cold_init_s: float
    warmup_s: float
    memory_after_warmup_mb: Dict[str, float]
    devices: Dict[str, str]
    splits: Dict[str, ProfileSplitReport]


class ProfilingResponse(BaseModel):
    """Response payload for GET /api/benchmarks/research/profiling."""

    scope: Literal["diagnostic_profile"] = "diagnostic_profile"
    is_primary_benchmark: Literal[False] = False
    title: str
    description: str
    environment: Dict[str, Any]
    profiles: List[ProfileBenchmarkEntry]
    integrity: ArtifactIntegrity
    manifest_integrity: ArtifactIntegrity
