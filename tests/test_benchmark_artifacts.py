"""Unit tests for BenchmarkArtifactLoader, provenance sidecar, and integrity checks."""

import ast
import json
import shutil
from pathlib import Path

import pytest

from src.evaluation.artifacts import (
    ArtifactError,
    ArtifactInvalidError,
    ArtifactNotFoundError,
    ArtifactUnavailableError,
    BenchmarkArtifactLoader,
    UnknownArtifactIdentifierError,
    get_default_artifact_loader,
    list_benchmark_suites,
    load_benchmark_experiment,
    load_benchmark_suite,
    load_expanded_budgets,
    load_profiling_report,
)


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RESULTS_DIR = PROJECT_ROOT / "results"


def test_artifacts_module_has_no_forbidden_ml_imports():
    artifacts_path = PROJECT_ROOT / "src" / "evaluation" / "artifacts.py"
    tree = ast.parse(artifacts_path.read_text(encoding="utf-8"))
    imported_names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                imported_names.add(alias.name)
        elif isinstance(node, ast.ImportFrom) and node.module:
            imported_names.add(node.module)

    forbidden_prefixes = (
        "src.pipeline.lifecycle",
        "torch",
        "transformers",
        "sentence_transformers",
    )
    for name in imported_names:
        assert not any(
            name == prefix or name.startswith(f"{prefix}.")
            for prefix in forbidden_prefixes
        ), f"Forbidden import found in artifacts.py: {name}"


def test_list_suites_real_artifacts():
    loader = BenchmarkArtifactLoader(RESULTS_DIR)
    response = loader.list_suites()
    assert [s.suite_id for s in response.suites] == ["fever", "controlled"]

    fever, controlled = response.suites
    assert fever.num_claims == 60
    assert fever.is_synthetic is False
    assert fever.available_experiments == 4
    assert fever.total_experiments == 5

    assert controlled.num_claims == 9
    assert controlled.is_synthetic is True
    assert controlled.available_experiments == 4
    assert controlled.total_experiments == 5


@pytest.mark.parametrize("suite_id,expected_claims", [("fever", 60), ("controlled", 9)])
def test_load_suite_and_summary_aliases(suite_id: str, expected_claims: int):
    loader = BenchmarkArtifactLoader(RESULTS_DIR)
    suite = loader.load_suite(suite_id)

    assert suite.suite_id == suite_id
    assert suite.num_claims == expected_claims
    assert len(suite.summary) == 5
    assert suite.summary_integrity.status == "unverified_hash"

    dumped = suite.model_dump(by_alias=True)
    first_row = dumped["summary"][0]
    for key in (
        "Experiment",
        "Accuracy",
        "Macro-F1",
        "Recall@5",
        "MRR",
        "ECE",
        "Brier (MC)",
        "Coverage",
        "Selective Acc",
    ):
        assert key in first_row

    statuses = {exp.experiment_key: exp.status for exp in suite.experiments}
    assert statuses["baseline"] == "available"
    assert statuses["evidence_aware"] == "available"
    assert statuses["temporal_conflict"] == "available"
    assert statuses["full_system"] == "available"
    assert statuses["llm_assisted"] == "not_evaluated"


@pytest.mark.parametrize(
    "suite_id,experiment_key",
    [
        ("fever", "baseline"),
        ("fever", "evidence_aware"),
        ("fever", "temporal_conflict"),
        ("fever", "full_system"),
        ("controlled", "baseline"),
        ("controlled", "evidence_aware"),
        ("controlled", "temporal_conflict"),
        ("controlled", "full_system"),
    ],
)
def test_load_evaluated_experiments_integrity_and_provenance(suite_id: str, experiment_key: str):
    loader = BenchmarkArtifactLoader(RESULTS_DIR)
    detail = loader.load_experiment(suite_id, experiment_key)

    assert detail.suite_id == suite_id
    assert detail.experiment_key == experiment_key
    assert detail.integrity.status == "valid"
    assert detail.integrity.hash_verified is True
    assert detail.integrity.actual_sha256 == detail.integrity.expected_sha256
    assert detail.integrity.byte_size and detail.integrity.byte_size > 0

    prov = detail.historical_provenance
    assert prov.recorded_in_sidecar is True
    assert prov.evaluation_timestamp is None
    assert prov.git_commit is None
    assert prov.corpus_sha256_at_run_time is None
    assert prov.index_hashes_at_run_time is None
    assert prov.environment is None
    assert "random_seed" in prov.missing_provenance_fields

    assert detail.verification_metrics is not None
    assert detail.retrieval_metrics is not None
    assert detail.calibration_metrics is not None
    assert detail.abstention_metrics is not None
    assert len(detail.claims_evaluated) == detail.num_claims

    dumped = detail.model_dump(by_alias=True)
    assert "recall@5" in dumped["retrieval_metrics"]
    assert "precision@5" in dumped["retrieval_metrics"]


def test_experiment_e_not_evaluated_semantics():
    loader = BenchmarkArtifactLoader(RESULTS_DIR)

    fever_e = loader.load_experiment("fever", "llm_assisted")
    assert fever_e.llm_status == "NOT_EVALUATED"
    assert fever_e.llm_calls_succeeded == 0
    assert fever_e.verification_metrics is None
    assert fever_e.retrieval_metrics is None
    assert fever_e.calibration_metrics is None
    assert fever_e.abstention_metrics is None
    assert fever_e.claims_evaluated == []
    assert fever_e.historical_provenance.recorded_in_sidecar is False
    assert fever_e.integrity.status == "unverified_hash"

    controlled_e = loader.load_experiment("controlled", "llm_assisted")
    assert controlled_e.llm_status == "NOT_EVALUATED"
    assert controlled_e.llm_calls_succeeded == 0
    assert controlled_e.verification_metrics is None
    assert controlled_e.claims_evaluated == []
    assert controlled_e.historical_provenance.recorded_in_sidecar is True
    assert controlled_e.integrity.status == "valid"
    assert controlled_e.integrity.hash_verified is True


def test_load_expanded_budgets_real_artifact():
    loader = BenchmarkArtifactLoader(RESULTS_DIR)
    resp = loader.load_expanded_budgets()

    assert resp.scope == "exploratory_research_evaluation"
    assert resp.is_primary_benchmark is False
    assert resp.integrity.status == "valid"
    assert resp.integrity.hash_verified is True
    assert resp.manifest_integrity.status == "unverified_hash"
    assert [b.budget_key for b in resp.budgets] == ["null", "200", "160", "120"]
    assert resp.budgets[0].budget is None
    assert resp.budgets[1].budget == 200
    assert "dev" in resp.budgets[0].splits
    assert "test" in resp.budgets[0].splits


def test_load_profiling_real_artifact():
    loader = BenchmarkArtifactLoader(RESULTS_DIR)
    resp = loader.load_profiling()

    assert resp.scope == "diagnostic_profile"
    assert resp.is_primary_benchmark is False
    assert resp.integrity.status == "valid"
    assert resp.integrity.hash_verified is True
    assert resp.manifest_integrity.status == "unverified_hash"
    assert [p.profile_key for p in resp.profiles] == ["controlled", "baseline", "expanded"]
    assert "python" in resp.environment


def test_unknown_identifiers_raise_not_found():
    loader = BenchmarkArtifactLoader(RESULTS_DIR)

    with pytest.raises(UnknownArtifactIdentifierError) as exc_suite:
        loader.load_suite("unknown_suite")
    assert isinstance(exc_suite.value, ArtifactNotFoundError)
    assert isinstance(exc_suite.value, ArtifactError)
    assert exc_suite.value.status_code == 404
    assert exc_suite.value.error_code == "NOT_FOUND"

    with pytest.raises(UnknownArtifactIdentifierError) as exc_exp:
        loader.load_experiment("fever", "unknown_exp")
    assert exc_exp.value.status_code == 404
    assert exc_exp.value.error_code == "NOT_FOUND"


def test_missing_file_handling_with_tmp_path(tmp_path: Path):
    loader = BenchmarkArtifactLoader(tmp_path)

    integrity = loader.verify_artifact_integrity(
        artifact_id="fever/baseline",
        relative_path="baseline.json",
        expected_sha256="abc123",
    )
    assert integrity.status == "missing"
    assert integrity.hash_verified is False

    with pytest.raises(ArtifactUnavailableError) as exc_info:
        loader.load_experiment("fever", "baseline")
    assert exc_info.value.status_code == 503
    assert exc_info.value.error_code == "ARTIFACT_UNAVAILABLE"
    assert exc_info.value.details["reason"] == "file_missing"


def test_load_suite_marks_missing_experiment_unavailable(tmp_path: Path):
    shutil.copy2(RESULTS_DIR / "summary_table.json", tmp_path / "summary_table.json")
    shutil.copy2(RESULTS_DIR / "baseline.json", tmp_path / "baseline.json")

    loader = BenchmarkArtifactLoader(tmp_path)
    suite = loader.load_suite("fever")
    statuses = {exp.experiment_key: exp.status for exp in suite.experiments}
    assert statuses["baseline"] == "available"
    assert statuses["full_system"] == "unavailable"


def test_corrupt_json_and_invalid_experiment_e_raise_artifact_invalid(tmp_path: Path):
    (tmp_path / "baseline.json").write_text("{not valid json", encoding="utf-8")
    loader = BenchmarkArtifactLoader(tmp_path)

    with pytest.raises(ArtifactInvalidError) as exc_json:
        loader.load_experiment("fever", "baseline")
    assert exc_json.value.status_code == 500
    assert exc_json.value.error_code == "ARTIFACT_INVALID"
    assert exc_json.value.details["reason"] == "invalid_json"

    bad_llm = json.loads((RESULTS_DIR / "llm_assisted.json").read_text(encoding="utf-8"))
    bad_llm["llm_status"] = "EVALUATED"
    (tmp_path / "llm_assisted.json").write_text(json.dumps(bad_llm), encoding="utf-8")

    with pytest.raises(ArtifactInvalidError) as exc_schema:
        loader.load_experiment("fever", "llm_assisted")
    assert exc_schema.value.status_code == 500
    assert exc_schema.value.details["reason"] == "schema_validation_failed"


def test_hash_mismatch_handling_with_tmp_path(tmp_path: Path):
    shutil.copy2(RESULTS_DIR / "provenance_sidecar.json", tmp_path / "provenance_sidecar.json")
    baseline_data = json.loads((RESULTS_DIR / "baseline.json").read_text(encoding="utf-8"))
    baseline_data["num_claims"] = 999
    (tmp_path / "baseline.json").write_text(json.dumps(baseline_data), encoding="utf-8")

    loader = BenchmarkArtifactLoader(tmp_path)
    sidecar_sha = json.loads((tmp_path / "provenance_sidecar.json").read_text(encoding="utf-8"))[
        "artifacts"
    ]["results/baseline.json"]["file_sha256"]

    integrity = loader.verify_artifact_integrity(
        artifact_id="fever/baseline",
        relative_path="baseline.json",
        expected_sha256=sidecar_sha,
    )
    assert integrity.status == "invalid"
    assert integrity.hash_verified is False

    with pytest.raises(ArtifactInvalidError) as exc_hash:
        loader.load_experiment("fever", "baseline")
    assert exc_hash.value.status_code == 500
    assert exc_hash.value.error_code == "ARTIFACT_INVALID"
    assert exc_hash.value.details["reason"] == "hash_mismatch"


def test_module_level_convenience_functions():
    loader = get_default_artifact_loader()
    assert isinstance(loader, BenchmarkArtifactLoader)
    assert len(list_benchmark_suites().suites) == 2
    assert load_benchmark_suite("fever").num_claims == 60
    assert load_benchmark_experiment("controlled", "full_system").num_claims == 9
    assert load_expanded_budgets().is_primary_benchmark is False
    assert load_profiling_report().is_primary_benchmark is False
