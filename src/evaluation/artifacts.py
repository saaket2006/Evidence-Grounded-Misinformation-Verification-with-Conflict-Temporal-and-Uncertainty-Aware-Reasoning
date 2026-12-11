"""Allowlisted benchmark and research artifact loader with SHA-256 integrity and provenance."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Dict, List, Literal, Optional, Tuple, Union

from pydantic import BaseModel, ConfigDict, Field, ValidationError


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
VerdictType = Literal["SUPPORTED", "CONTRADICTED", "INSUFFICIENT_EVIDENCE"]


class ArtifactIntegrity(BaseModel):
    """Current on-disk SHA-256 integrity status for a result artifact."""

    artifact_id: str
    relative_path: str
    status: IntegrityStatus
    actual_sha256: Optional[str] = None
    expected_sha256: Optional[str] = None
    hash_verified: Optional[bool] = None
    byte_size: Optional[int] = None


class HistoricalProvenance(BaseModel):
    """Historical run metadata recorded in provenance_sidecar.json."""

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
    """High-level summary entry for a primary benchmark suite."""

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
    """Response payload for listing primary benchmark suites."""

    suites: List[BenchmarkSuiteSummaryItem]


class SummaryRow(BaseModel):
    """Single row in a benchmark suite summary comparison table."""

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
    """Availability and provenance metadata for an experiment inside a suite."""

    experiment_key: ExperimentKey
    name: str
    status: ExperimentStatus
    llm_status: str
    num_claims: Optional[int] = None
    note: Optional[str] = None
    integrity: ArtifactIntegrity
    historical_provenance: HistoricalProvenance


class BenchmarkSuiteResponse(BaseModel):
    """Detailed overview of a primary benchmark suite."""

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
    """Per-verdict classification metrics."""

    precision: float
    recall: float
    f1: float
    support: int


class VerificationMetrics(BaseModel):
    """Aggregate verification classification metrics."""

    accuracy: float
    macro_f1: float
    macro_precision: float
    macro_recall: float
    confusion_matrix: List[List[int]]
    labels: List[VerdictType]
    per_class: Dict[str, PerClassMetric]
    total_evaluated: int


class RetrievalMetrics(BaseModel):
    """Evidence retrieval evaluation metrics."""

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
    """Per-claim evaluation record stored in experiment artifacts."""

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
    """Full experiment detail payload including metrics, claims, integrity, and provenance."""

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
    """Slice metrics for exploratory passage-budget evaluations."""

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
    """Per-split evaluation report for a passage budget."""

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
    """Evaluation results for a single passage budget setting."""

    budget_key: str
    budget: Optional[int] = None
    splits: Dict[str, BudgetSplitReport]


class ExpandedBudgetsResponse(BaseModel):
    """Exploratory expanded-corpus passage-budget evaluation response."""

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
    """Stage-level profiling report for a single dataset split."""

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
    """Diagnostic profile report for a configuration profile."""

    profile_key: str
    config: str
    corpus_docs: int
    cold_init_s: float
    warmup_s: float
    memory_after_warmup_mb: Dict[str, float]
    devices: Dict[str, str]
    splits: Dict[str, ProfileSplitReport]


class ProfilingResponse(BaseModel):
    """Diagnostic pipeline profiling response."""

    scope: Literal["diagnostic_profile"] = "diagnostic_profile"
    is_primary_benchmark: Literal[False] = False
    title: str
    description: str
    environment: Dict[str, Any]
    profiles: List[ProfileBenchmarkEntry]
    integrity: ArtifactIntegrity
    manifest_integrity: ArtifactIntegrity


class ArtifactError(Exception):
    """Base exception for benchmark artifact loading failures."""

    def __init__(
        self,
        error_code: str,
        message: str,
        status_code: int,
        details: Optional[Dict[str, Any]] = None,
    ) -> None:
        super().__init__(message)
        self.error_code = error_code
        self.message = message
        self.status_code = status_code
        self.details = details


class UnknownArtifactIdentifierError(ArtifactError):
    """Raised when suite_id or experiment_key is outside the allowlist (HTTP 404, NOT_FOUND)."""

    def __init__(
        self,
        message: str,
        details: Optional[Dict[str, Any]] = None,
    ) -> None:
        super().__init__(
            error_code="NOT_FOUND",
            message=message,
            status_code=404,
            details=details,
        )


ArtifactNotFoundError = UnknownArtifactIdentifierError


class ArtifactUnavailableError(ArtifactError):
    """Raised when an allowlisted artifact file is missing or unreadable (HTTP 503, ARTIFACT_UNAVAILABLE)."""

    def __init__(
        self,
        message: str,
        details: Optional[Dict[str, Any]] = None,
    ) -> None:
        super().__init__(
            error_code="ARTIFACT_UNAVAILABLE",
            message=message,
            status_code=503,
            details=details,
        )


class ArtifactInvalidError(ArtifactError):
    """Raised when an artifact fails JSON parsing, schema validation, or SHA-256 check (HTTP 500, ARTIFACT_INVALID)."""

    def __init__(
        self,
        message: str,
        details: Optional[Dict[str, Any]] = None,
    ) -> None:
        super().__init__(
            error_code="ARTIFACT_INVALID",
            message=message,
            status_code=500,
            details=details,
        )


_SUITE_SPECS: Dict[BenchmarkSuiteId, Dict[str, Any]] = {
    "fever": {
        "title": "Authentic FEVER Benchmark",
        "description": (
            "Held-out evaluation on data/processed/test.jsonl over 100 authentic Wikipedia "
            "abstracts (22.5% in-corpus coverage across 40 verifiable claims; zero synthetic passages)."
        ),
        "dataset_path": "data/processed/test.jsonl",
        "corpus_info": "100 authentic Wikipedia abstracts (22.5% in-corpus coverage across 40 verifiable claims)",
        "num_claims": 60,
        "is_synthetic": False,
        "ece_bins": 5,
        "summary_relative_path": "summary_table.json",
        "experiment_dir": "",
    },
    "controlled": {
        "title": "Controlled Scenarios Benchmark",
        "description": (
            "Curated synthetic evaluation on data/controlled/test.jsonl over 20 synthetic passages "
            "targeting conflicting financial audits, temporal superseding, and ungrounded claims."
        ),
        "dataset_path": "data/controlled/test.jsonl",
        "corpus_info": "20 synthetic passages targeting conflicting financial audits, temporal superseding, and ungrounded claims",
        "num_claims": 9,
        "is_synthetic": True,
        "ece_bins": 5,
        "summary_relative_path": "controlled/summary_table.json",
        "experiment_dir": "controlled",
    },
}

_EXPERIMENT_SPECS: List[Tuple[ExperimentKey, str]] = [
    ("baseline", "Experiment A: Baseline Direct Classifier"),
    ("evidence_aware", "Experiment B: Evidence-Aware (Retrieval + NLI)"),
    ("temporal_conflict", "Experiment C: Conflict- & Temporal-Aware"),
    ("full_system", "Experiment D: Full Proposed System (with Uncertainty & Abstention)"),
    ("llm_assisted", "Experiment E: Full System + LLM Reasoning Advisor"),
]
_EXPERIMENT_NAME_MAP: Dict[str, str] = dict(_EXPERIMENT_SPECS)

_EXPANDED_BUDGETS_PATH = "expanded/phase_3_4_2_budget_eval.json"
_EXPANDED_MANIFEST_PATH = "expanded/manifest.json"
_PROFILING_PATH = "audits/phase_3_4_1_profile.json"
_AUDITS_MANIFEST_PATH = "audits/manifest.json"
_SIDECAR_PATH = "provenance_sidecar.json"


def _compute_sha256(file_path: Path) -> str:
    digest = hashlib.sha256()
    with file_path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


class BenchmarkArtifactLoader:
    """Allowlisted loader for benchmark, provenance, and research artifacts."""

    def __init__(self, results_dir: Optional[Path] = None) -> None:
        self.results_dir = (
            Path(results_dir)
            if results_dir is not None
            else Path(__file__).resolve().parents[2] / "results"
        )

    def _normalize_relative_path(self, relative_path: str) -> str:
        rel = relative_path.replace("\\", "/").lstrip("/")
        if rel.startswith("results/"):
            rel = rel[len("results/") :]
        return rel

    def _resolve_path(self, relative_path: str) -> Path:
        rel = self._normalize_relative_path(relative_path)
        return self.results_dir / rel

    def _validate_suite_id(self, suite_id: str) -> BenchmarkSuiteId:
        if suite_id not in _SUITE_SPECS:
            raise UnknownArtifactIdentifierError(
                message=f"Unknown benchmark suite '{suite_id}'.",
                details={"suite_id": suite_id},
            )
        return suite_id  # type: ignore[return-value]

    def _validate_experiment_key(self, suite_id: str, experiment_key: str) -> ExperimentKey:
        if experiment_key not in _EXPERIMENT_NAME_MAP:
            raise UnknownArtifactIdentifierError(
                message=f"Unknown experiment '{experiment_key}' for suite '{suite_id}'.",
                details={"suite_id": suite_id, "experiment_key": experiment_key},
            )
        return experiment_key  # type: ignore[return-value]

    def _experiment_relative_path(self, suite_id: BenchmarkSuiteId, experiment_key: ExperimentKey) -> str:
        exp_dir = _SUITE_SPECS[suite_id]["experiment_dir"]
        return f"{exp_dir}/{experiment_key}.json" if exp_dir else f"{experiment_key}.json"

    def _load_sidecar_index(self) -> Dict[str, Dict[str, Any]]:
        sidecar_path = self._resolve_path(_SIDECAR_PATH)
        if not sidecar_path.is_file():
            return {}
        try:
            raw = json.loads(sidecar_path.read_text(encoding="utf-8"))
        except OSError as exc:
            raise ArtifactUnavailableError(
                message="Provenance sidecar file could not be read.",
                details={"artifact_id": "provenance_sidecar", "reason": "file_unreadable"},
            ) from exc
        except json.JSONDecodeError as exc:
            raise ArtifactInvalidError(
                message="Provenance sidecar JSON is malformed.",
                details={"artifact_id": "provenance_sidecar", "reason": "invalid_json"},
            ) from exc

        artifacts = raw.get("artifacts") if isinstance(raw, dict) else None
        if not isinstance(artifacts, dict):
            raise ArtifactInvalidError(
                message="Provenance sidecar is missing an 'artifacts' mapping.",
                details={"artifact_id": "provenance_sidecar", "reason": "schema_validation_failed"},
            )
        return artifacts

    def _build_historical_provenance(
        self, sidecar_entry: Optional[Dict[str, Any]]
    ) -> HistoricalProvenance:
        if sidecar_entry is None:
            return HistoricalProvenance(recorded_in_sidecar=False)
        return HistoricalProvenance(
            recorded_in_sidecar=True,
            config_profile=sidecar_entry.get("config_profile"),
            dataset_split=sidecar_entry.get("dataset_split"),
            generating_script=sidecar_entry.get("generating_script"),
            evaluation_timestamp=sidecar_entry.get("evaluation_timestamp"),
            git_commit=sidecar_entry.get("git_commit"),
            corpus_sha256_at_run_time=sidecar_entry.get("corpus_sha256_at_run_time"),
            index_hashes_at_run_time=sidecar_entry.get("index_hashes_at_run_time"),
            environment=sidecar_entry.get("environment"),
            missing_provenance_fields=list(sidecar_entry.get("missing_provenance_fields") or []),
        )

    def verify_artifact_integrity(
        self,
        artifact_id: str,
        relative_path: str,
        expected_sha256: Optional[str] = None,
    ) -> ArtifactIntegrity:
        """Compute current on-disk SHA-256 and compare against expected_sha256 when provided."""
        norm_rel = self._normalize_relative_path(relative_path)
        display_rel = f"results/{norm_rel}"
        file_path = self._resolve_path(norm_rel)

        if not file_path.is_file():
            return ArtifactIntegrity(
                artifact_id=artifact_id,
                relative_path=display_rel,
                status="missing",
                actual_sha256=None,
                expected_sha256=expected_sha256,
                hash_verified=False if expected_sha256 else None,
                byte_size=None,
            )

        try:
            actual_sha256 = _compute_sha256(file_path)
            byte_size = file_path.stat().st_size
        except OSError as exc:
            raise ArtifactUnavailableError(
                message=f"Artifact '{artifact_id}' could not be read.",
                details={"artifact_id": artifact_id, "reason": "file_unreadable"},
            ) from exc

        if expected_sha256 is not None:
            matched = actual_sha256.lower() == expected_sha256.lower()
            return ArtifactIntegrity(
                artifact_id=artifact_id,
                relative_path=display_rel,
                status="valid" if matched else "invalid",
                actual_sha256=actual_sha256,
                expected_sha256=expected_sha256,
                hash_verified=matched,
                byte_size=byte_size,
            )

        return ArtifactIntegrity(
            artifact_id=artifact_id,
            relative_path=display_rel,
            status="unverified_hash",
            actual_sha256=actual_sha256,
            expected_sha256=None,
            hash_verified=None,
            byte_size=byte_size,
        )

    def _read_json_artifact(
        self,
        artifact_id: str,
        relative_path: str,
        expected_sha256: Optional[str] = None,
    ) -> Tuple[Any, ArtifactIntegrity]:
        integrity = self.verify_artifact_integrity(
            artifact_id=artifact_id,
            relative_path=relative_path,
            expected_sha256=expected_sha256,
        )
        if integrity.status == "missing":
            raise ArtifactUnavailableError(
                message=f"Artifact '{artifact_id}' is missing from disk.",
                details={"artifact_id": artifact_id, "reason": "file_missing"},
            )
        if integrity.status == "invalid":
            raise ArtifactInvalidError(
                message=f"Artifact '{artifact_id}' failed SHA-256 integrity verification.",
                details={
                    "artifact_id": artifact_id,
                    "reason": "hash_mismatch",
                    "expected_sha256": expected_sha256,
                    "actual_sha256": integrity.actual_sha256,
                },
            )

        file_path = self._resolve_path(relative_path)
        try:
            raw_text = file_path.read_text(encoding="utf-8")
        except OSError as exc:
            raise ArtifactUnavailableError(
                message=f"Artifact '{artifact_id}' could not be read.",
                details={"artifact_id": artifact_id, "reason": "file_unreadable"},
            ) from exc

        try:
            payload = json.loads(raw_text)
        except json.JSONDecodeError as exc:
            raise ArtifactInvalidError(
                message=f"Artifact '{artifact_id}' contains malformed JSON.",
                details={"artifact_id": artifact_id, "reason": "invalid_json"},
            ) from exc

        return payload, integrity

    def _validate_experiment_payload(
        self,
        suite_id: BenchmarkSuiteId,
        experiment_key: ExperimentKey,
        payload: Any,
        integrity: ArtifactIntegrity,
        provenance: HistoricalProvenance,
    ) -> ExperimentDetailResponse:
        if not isinstance(payload, dict):
            raise ArtifactInvalidError(
                message=f"Experiment '{suite_id}/{experiment_key}' must be a JSON object.",
                details={"artifact_id": f"{suite_id}/{experiment_key}", "reason": "schema_validation_failed"},
            )

        if payload.get("experiment_key") != experiment_key:
            raise ArtifactInvalidError(
                message=f"Experiment '{suite_id}/{experiment_key}' has mismatched experiment_key.",
                details={"artifact_id": f"{suite_id}/{experiment_key}", "reason": "schema_validation_failed"},
            )

        if experiment_key == "llm_assisted":
            if (
                payload.get("llm_status") != "NOT_EVALUATED"
                or payload.get("llm_calls_succeeded") != 0
                or payload.get("verification_metrics") is not None
                or payload.get("retrieval_metrics") is not None
                or payload.get("calibration_metrics") is not None
                or payload.get("abstention_metrics") is not None
                or payload.get("claims_evaluated") != []
            ):
                raise ArtifactInvalidError(
                    message=f"Experiment '{suite_id}/llm_assisted' violates NOT_EVALUATED contract.",
                    details={"artifact_id": f"{suite_id}/{experiment_key}", "reason": "schema_validation_failed"},
                )
        else:
            required_blocks = (
                "verification_metrics",
                "retrieval_metrics",
                "calibration_metrics",
                "abstention_metrics",
            )
            if any(payload.get(block) is None for block in required_blocks):
                raise ArtifactInvalidError(
                    message=f"Experiment '{suite_id}/{experiment_key}' is missing required metric blocks.",
                    details={"artifact_id": f"{suite_id}/{experiment_key}", "reason": "schema_validation_failed"},
                )

        try:
            return ExperimentDetailResponse(
                suite_id=suite_id,
                integrity=integrity,
                historical_provenance=provenance,
                **payload,
            )
        except ValidationError as exc:
            raise ArtifactInvalidError(
                message=f"Experiment '{suite_id}/{experiment_key}' failed schema validation.",
                details={"artifact_id": f"{suite_id}/{experiment_key}", "reason": "schema_validation_failed"},
            ) from exc

    def _inspect_experiment_index_item(
        self,
        suite_id: BenchmarkSuiteId,
        experiment_key: ExperimentKey,
        default_name: str,
        sidecar: Dict[str, Dict[str, Any]],
    ) -> ExperimentIndexItem:
        rel_path = self._experiment_relative_path(suite_id, experiment_key)
        sidecar_key = f"results/{self._normalize_relative_path(rel_path)}"
        sidecar_entry = sidecar.get(sidecar_key)
        expected_sha256 = sidecar_entry.get("file_sha256") if sidecar_entry else None
        provenance = self._build_historical_provenance(sidecar_entry)
        artifact_id = f"{suite_id}/{experiment_key}"

        try:
            payload, integrity = self._read_json_artifact(
                artifact_id=artifact_id,
                relative_path=rel_path,
                expected_sha256=expected_sha256,
            )
            detail = self._validate_experiment_payload(
                suite_id=suite_id,
                experiment_key=experiment_key,
                payload=payload,
                integrity=integrity,
                provenance=provenance,
            )
        except ArtifactUnavailableError:
            integrity = self.verify_artifact_integrity(
                artifact_id=artifact_id,
                relative_path=rel_path,
                expected_sha256=expected_sha256,
            )
            return ExperimentIndexItem(
                experiment_key=experiment_key,
                name=default_name,
                status="unavailable",
                llm_status="NOT_EVALUATED" if experiment_key == "llm_assisted" else "UNKNOWN",
                num_claims=None,
                note=None,
                integrity=integrity,
                historical_provenance=provenance,
            )
        except ArtifactInvalidError:
            integrity = self.verify_artifact_integrity(
                artifact_id=artifact_id,
                relative_path=rel_path,
                expected_sha256=expected_sha256,
            )
            if integrity.status != "missing":
                integrity = integrity.model_copy(update={"status": "invalid"})
            return ExperimentIndexItem(
                experiment_key=experiment_key,
                name=default_name,
                status="invalid",
                llm_status="UNKNOWN",
                num_claims=None,
                note=None,
                integrity=integrity,
                historical_provenance=provenance,
            )

        status: ExperimentStatus = (
            "not_evaluated" if detail.llm_status == "NOT_EVALUATED" else "available"
        )
        return ExperimentIndexItem(
            experiment_key=experiment_key,
            name=detail.name,
            status=status,
            llm_status=detail.llm_status,
            num_claims=detail.num_claims,
            note=detail.note,
            integrity=integrity,
            historical_provenance=provenance,
        )

    def list_suites(self) -> BenchmarkSuitesResponse:
        """Return metadata and availability counts for the two primary benchmark suites."""
        sidecar = self._load_sidecar_index()
        items: List[BenchmarkSuiteSummaryItem] = []

        for suite_id, spec in _SUITE_SPECS.items():
            available_count = 0
            for exp_key, exp_name in _EXPERIMENT_SPECS:
                index_item = self._inspect_experiment_index_item(
                    suite_id=suite_id,
                    experiment_key=exp_key,
                    default_name=exp_name,
                    sidecar=sidecar,
                )
                if index_item.status == "available":
                    available_count += 1

            items.append(
                BenchmarkSuiteSummaryItem(
                    suite_id=suite_id,
                    title=spec["title"],
                    description=spec["description"],
                    dataset_path=spec["dataset_path"],
                    corpus_info=spec["corpus_info"],
                    num_claims=spec["num_claims"],
                    is_synthetic=spec["is_synthetic"],
                    ece_bins=spec["ece_bins"],
                    available_experiments=available_count,
                    total_experiments=len(_EXPERIMENT_SPECS),
                )
            )

        return BenchmarkSuitesResponse(suites=items)

    def load_suite(self, suite_id: str) -> BenchmarkSuiteResponse:
        """Load suite overview, summary table, and per-experiment availability index."""
        valid_suite = self._validate_suite_id(suite_id)
        spec = _SUITE_SPECS[valid_suite]
        summary_artifact_id = f"{valid_suite}/summary_table"

        raw_summary, summary_integrity = self._read_json_artifact(
            artifact_id=summary_artifact_id,
            relative_path=spec["summary_relative_path"],
            expected_sha256=None,
        )
        if not isinstance(raw_summary, list):
            raise ArtifactInvalidError(
                message=f"Summary table for suite '{valid_suite}' must be a JSON array.",
                details={"artifact_id": summary_artifact_id, "reason": "schema_validation_failed"},
            )

        try:
            summary_rows = [SummaryRow.model_validate(row) for row in raw_summary]
        except ValidationError as exc:
            raise ArtifactInvalidError(
                message=f"Summary table for suite '{valid_suite}' failed schema validation.",
                details={"artifact_id": summary_artifact_id, "reason": "schema_validation_failed"},
            ) from exc

        sidecar = self._load_sidecar_index()
        experiments = [
            self._inspect_experiment_index_item(
                suite_id=valid_suite,
                experiment_key=exp_key,
                default_name=exp_name,
                sidecar=sidecar,
            )
            for exp_key, exp_name in _EXPERIMENT_SPECS
        ]

        return BenchmarkSuiteResponse(
            suite_id=valid_suite,
            title=spec["title"],
            description=spec["description"],
            dataset_path=spec["dataset_path"],
            corpus_info=spec["corpus_info"],
            num_claims=spec["num_claims"],
            is_synthetic=spec["is_synthetic"],
            ece_bins=spec["ece_bins"],
            summary=summary_rows,
            summary_integrity=summary_integrity,
            experiments=experiments,
        )

    def load_experiment(self, suite_id: str, experiment_key: str) -> ExperimentDetailResponse:
        """Load full experiment detail, integrity check, and historical provenance."""
        valid_suite = self._validate_suite_id(suite_id)
        valid_exp = self._validate_experiment_key(valid_suite, experiment_key)

        sidecar = self._load_sidecar_index()
        rel_path = self._experiment_relative_path(valid_suite, valid_exp)
        sidecar_key = f"results/{self._normalize_relative_path(rel_path)}"
        sidecar_entry = sidecar.get(sidecar_key)
        expected_sha256 = sidecar_entry.get("file_sha256") if sidecar_entry else None
        provenance = self._build_historical_provenance(sidecar_entry)

        payload, integrity = self._read_json_artifact(
            artifact_id=f"{valid_suite}/{valid_exp}",
            relative_path=rel_path,
            expected_sha256=expected_sha256,
        )
        return self._validate_experiment_payload(
            suite_id=valid_suite,
            experiment_key=valid_exp,
            payload=payload,
            integrity=integrity,
            provenance=provenance,
        )

    def load_expanded_budgets(self) -> ExpandedBudgetsResponse:
        """Load exploratory passage-budget evaluation paired with its manifest provenance."""
        manifest_raw, manifest_integrity = self._read_json_artifact(
            artifact_id="expanded/manifest",
            relative_path=_EXPANDED_MANIFEST_PATH,
            expected_sha256=None,
        )
        if not isinstance(manifest_raw, dict) or not isinstance(manifest_raw.get("artifacts"), list):
            raise ArtifactInvalidError(
                message="Expanded budgets manifest failed schema validation.",
                details={"artifact_id": "expanded/manifest", "reason": "schema_validation_failed"},
            )

        manifest_entry = next(
            (
                entry
                for entry in manifest_raw["artifacts"]
                if isinstance(entry, dict) and entry.get("filename") == "phase_3_4_2_budget_eval.json"
            ),
            None,
        )
        if manifest_entry is None:
            raise ArtifactInvalidError(
                message="Expanded budgets manifest is missing phase_3_4_2_budget_eval.json entry.",
                details={"artifact_id": "expanded/manifest", "reason": "schema_validation_failed"},
            )

        expected_sha256 = manifest_entry.get("file_sha256")
        raw_budgets, integrity = self._read_json_artifact(
            artifact_id="expanded/budgets",
            relative_path=_EXPANDED_BUDGETS_PATH,
            expected_sha256=expected_sha256,
        )
        if not isinstance(raw_budgets, dict):
            raise ArtifactInvalidError(
                message="Expanded budgets artifact must be a JSON object.",
                details={"artifact_id": "expanded/budgets", "reason": "schema_validation_failed"},
            )

        try:
            budgets = [
                BudgetEvaluationEntry(
                    budget_key=budget_key,
                    budget=entry.get("budget"),
                    splits=entry.get("splits", {}),
                )
                for budget_key, entry in raw_budgets.items()
            ]
            return ExpandedBudgetsResponse(
                title="Expanded Corpus Passage-Budget Evaluation",
                description=str(manifest_raw.get("note") or ""),
                config_profile=str(manifest_entry.get("config_profile") or "expanded"),
                dataset_and_splits=list(manifest_entry.get("dataset_and_splits") or []),
                caveats=list(manifest_entry.get("caveats") or []),
                corpus_sha256=manifest_entry.get("corpus_sha256"),
                index_sha256=dict(manifest_entry.get("index_sha256") or {}),
                budgets=budgets,
                integrity=integrity,
                manifest_integrity=manifest_integrity,
            )
        except (AttributeError, TypeError, ValidationError) as exc:
            raise ArtifactInvalidError(
                message="Expanded budgets artifact failed schema validation.",
                details={"artifact_id": "expanded/budgets", "reason": "schema_validation_failed"},
            ) from exc

    def load_profiling(self) -> ProfilingResponse:
        """Load diagnostic stage-level latency and memory profiling paired with its manifest."""
        manifest_raw, manifest_integrity = self._read_json_artifact(
            artifact_id="audits/manifest",
            relative_path=_AUDITS_MANIFEST_PATH,
            expected_sha256=None,
        )
        if not isinstance(manifest_raw, dict) or not isinstance(manifest_raw.get("artifacts"), list):
            raise ArtifactInvalidError(
                message="Audits manifest failed schema validation.",
                details={"artifact_id": "audits/manifest", "reason": "schema_validation_failed"},
            )

        manifest_entry = next(
            (
                entry
                for entry in manifest_raw["artifacts"]
                if isinstance(entry, dict) and entry.get("filename") == "phase_3_4_1_profile.json"
            ),
            None,
        )
        if manifest_entry is None:
            raise ArtifactInvalidError(
                message="Audits manifest is missing phase_3_4_1_profile.json entry.",
                details={"artifact_id": "audits/manifest", "reason": "schema_validation_failed"},
            )

        expected_sha256 = manifest_entry.get("file_sha256")
        raw_profile, integrity = self._read_json_artifact(
            artifact_id="audits/profiling",
            relative_path=_PROFILING_PATH,
            expected_sha256=expected_sha256,
        )
        if (
            not isinstance(raw_profile, dict)
            or not isinstance(raw_profile.get("environment"), dict)
            or not isinstance(raw_profile.get("profiles"), dict)
        ):
            raise ArtifactInvalidError(
                message="Profiling artifact failed schema validation.",
                details={"artifact_id": "audits/profiling", "reason": "schema_validation_failed"},
            )

        try:
            profiles = [
                ProfileBenchmarkEntry(profile_key=profile_key, **profile_data)
                for profile_key, profile_data in raw_profile["profiles"].items()
            ]
            return ProfilingResponse(
                title="Diagnostic Pipeline Stage-Level Profiling",
                description=str(manifest_raw.get("note") or ""),
                environment=raw_profile["environment"],
                profiles=profiles,
                integrity=integrity,
                manifest_integrity=manifest_integrity,
            )
        except (TypeError, ValidationError) as exc:
            raise ArtifactInvalidError(
                message="Profiling artifact failed schema validation.",
                details={"artifact_id": "audits/profiling", "reason": "schema_validation_failed"},
            ) from exc


_DEFAULT_LOADER: Optional[BenchmarkArtifactLoader] = None


def get_default_artifact_loader() -> BenchmarkArtifactLoader:
    """Return the singleton default BenchmarkArtifactLoader instance."""
    global _DEFAULT_LOADER
    if _DEFAULT_LOADER is None:
        _DEFAULT_LOADER = BenchmarkArtifactLoader()
    return _DEFAULT_LOADER


def list_benchmark_suites() -> BenchmarkSuitesResponse:
    """Convenience wrapper around BenchmarkArtifactLoader.list_suites()."""
    return get_default_artifact_loader().list_suites()


def load_benchmark_suite(suite_id: str) -> BenchmarkSuiteResponse:
    """Convenience wrapper around BenchmarkArtifactLoader.load_suite()."""
    return get_default_artifact_loader().load_suite(suite_id)


def load_benchmark_experiment(suite_id: str, experiment_key: str) -> ExperimentDetailResponse:
    """Convenience wrapper around BenchmarkArtifactLoader.load_experiment()."""
    return get_default_artifact_loader().load_experiment(suite_id, experiment_key)


def load_expanded_budgets() -> ExpandedBudgetsResponse:
    """Convenience wrapper around BenchmarkArtifactLoader.load_expanded_budgets()."""
    return get_default_artifact_loader().load_expanded_budgets()


def load_profiling_report() -> ProfilingResponse:
    """Convenience wrapper around BenchmarkArtifactLoader.load_profiling()."""
    return get_default_artifact_loader().load_profiling()
