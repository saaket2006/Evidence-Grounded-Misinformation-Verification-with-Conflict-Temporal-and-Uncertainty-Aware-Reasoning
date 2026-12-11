"""Tests for the FastAPI benchmark and research artifact endpoints."""

from fastapi.testclient import TestClient
import pytest

from src.api import create_app
from src.evaluation.artifacts import (
    ArtifactInvalidError,
    ArtifactUnavailableError,
    BenchmarkArtifactLoader,
)
from src.pipeline.lifecycle import ModelLoadError


class _StubVerifier:
    def close(self) -> None:
        pass


def _make_client_with_failed_verifier(monkeypatch) -> TestClient:
    """Create a TestClient whose default verifier failed during lifespan startup."""

    def failing_get_verifier(*args, **kwargs):
        raise ModelLoadError("Simulated offline model failure")

    monkeypatch.setattr("src.api.app.get_verifier", failing_get_verifier)
    monkeypatch.setattr("src.api.app.reset_verifier_registry", lambda: None)
    monkeypatch.setattr("src.api.app.reset_model_cache", lambda: None)
    app = create_app()
    return TestClient(app)


def test_benchmark_routes_registered():
    app = create_app()
    paths = {route.path for route in app.routes}
    assert "/api/benchmarks/suites" in paths
    assert "/api/benchmarks/suites/{suite_id}" in paths
    assert "/api/benchmarks/suites/{suite_id}/experiments/{experiment_key}" in paths
    assert "/api/benchmarks/research/expanded-budgets" in paths
    assert "/api/benchmarks/research/profiling" in paths


def test_list_suites_endpoint(monkeypatch):
    monkeypatch.setattr("src.api.app.get_verifier", lambda **kw: _StubVerifier())
    monkeypatch.setattr("src.api.app.reset_verifier_registry", lambda: None)
    monkeypatch.setattr("src.api.app.reset_model_cache", lambda: None)

    with TestClient(create_app()) as client:
        resp = client.get("/api/benchmarks/suites")
        assert resp.status_code == 200
        data = resp.json()
        suites = {s["suite_id"]: s for s in data["suites"]}
        assert set(suites.keys()) == {"fever", "controlled"}
        assert suites["fever"]["num_claims"] == 60
        assert suites["fever"]["is_synthetic"] is False
        assert suites["fever"]["total_experiments"] == 5
        assert suites["controlled"]["num_claims"] == 9
        assert suites["controlled"]["is_synthetic"] is True
        assert suites["controlled"]["total_experiments"] == 5


@pytest.mark.parametrize("suite_id,expected_n", [("fever", 60), ("controlled", 9)])
def test_get_suite_overview_endpoint(monkeypatch, suite_id: str, expected_n: int):
    monkeypatch.setattr("src.api.app.get_verifier", lambda **kw: _StubVerifier())
    monkeypatch.setattr("src.api.app.reset_verifier_registry", lambda: None)
    monkeypatch.setattr("src.api.app.reset_model_cache", lambda: None)

    with TestClient(create_app()) as client:
        resp = client.get(f"/api/benchmarks/suites/{suite_id}")
        assert resp.status_code == 200
        data = resp.json()
        assert data["suite_id"] == suite_id
        assert data["num_claims"] == expected_n
        assert len(data["experiments"]) == 5
        assert data["summary_integrity"]["status"] in {"valid", "unverified_hash"}
        assert len(data["summary"]) >= 1
        first_row = data["summary"][0]
        for expected_key in (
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
            assert expected_key in first_row


@pytest.mark.parametrize("suite_id", ["fever", "controlled"])
def test_get_experiment_detail_endpoint(monkeypatch, suite_id: str):
    monkeypatch.setattr("src.api.app.get_verifier", lambda **kw: _StubVerifier())
    monkeypatch.setattr("src.api.app.reset_verifier_registry", lambda: None)
    monkeypatch.setattr("src.api.app.reset_model_cache", lambda: None)

    with TestClient(create_app()) as client:
        resp = client.get(f"/api/benchmarks/suites/{suite_id}/experiments/full_system")
        assert resp.status_code == 200
        data = resp.json()
        assert data["suite_id"] == suite_id
        assert data["experiment_key"] == "full_system"
        assert data["verification_metrics"] is not None
        assert data["retrieval_metrics"] is not None
        assert "recall@5" in data["retrieval_metrics"]
        assert "precision@5" in data["retrieval_metrics"]
        assert data["calibration_metrics"] is not None
        assert data["abstention_metrics"] is not None
        assert len(data["claims_evaluated"]) > 0
        assert data["integrity"]["status"] == "valid"
        assert data["historical_provenance"]["recorded_in_sidecar"] is True


@pytest.mark.parametrize("suite_id", ["fever", "controlled"])
def test_experiment_e_not_evaluated_semantics(monkeypatch, suite_id: str):
    monkeypatch.setattr("src.api.app.get_verifier", lambda **kw: _StubVerifier())
    monkeypatch.setattr("src.api.app.reset_verifier_registry", lambda: None)
    monkeypatch.setattr("src.api.app.reset_model_cache", lambda: None)

    with TestClient(create_app()) as client:
        resp = client.get(f"/api/benchmarks/suites/{suite_id}/experiments/llm_assisted")
        assert resp.status_code == 200
        data = resp.json()
        assert data["experiment_key"] == "llm_assisted"
        assert data["llm_status"] == "NOT_EVALUATED"
        assert data["llm_calls_succeeded"] == 0
        assert data["verification_metrics"] is None
        assert data["retrieval_metrics"] is None
        assert data["calibration_metrics"] is None
        assert data["abstention_metrics"] is None
        assert data["claims_evaluated"] == []


def test_research_expanded_budgets_and_profiling_endpoints(monkeypatch):
    monkeypatch.setattr("src.api.app.get_verifier", lambda **kw: _StubVerifier())
    monkeypatch.setattr("src.api.app.reset_verifier_registry", lambda: None)
    monkeypatch.setattr("src.api.app.reset_model_cache", lambda: None)

    with TestClient(create_app()) as client:
        budgets_resp = client.get("/api/benchmarks/research/expanded-budgets")
        assert budgets_resp.status_code == 200
        budgets_data = budgets_resp.json()
        assert budgets_data["scope"] == "exploratory_research_evaluation"
        assert budgets_data["is_primary_benchmark"] is False
        assert len(budgets_data["budgets"]) > 0
        assert budgets_data["integrity"]["status"] == "valid"
        assert budgets_data["manifest_integrity"]["status"] in {"valid", "unverified_hash"}

        prof_resp = client.get("/api/benchmarks/research/profiling")
        assert prof_resp.status_code == 200
        prof_data = prof_resp.json()
        assert prof_data["scope"] == "diagnostic_profile"
        assert prof_data["is_primary_benchmark"] is False
        assert len(prof_data["profiles"]) > 0
        assert prof_data["integrity"]["status"] == "valid"
        assert prof_data["manifest_integrity"]["status"] in {"valid", "unverified_hash"}


def test_benchmark_endpoints_work_when_verifier_failed_and_semaphore_exhausted(monkeypatch):
    with _make_client_with_failed_verifier(monkeypatch) as client:
        ready_resp = client.get("/api/health/ready")
        assert ready_resp.status_code == 503
        assert ready_resp.json()["default_verifier_status"] == "failed"

        # Exhaust verify_semaphore completely to prove benchmark routes do not acquire it.
        sem = client.app.state.verify_semaphore
        acquired = 0
        while sem.acquire(blocking=False):
            acquired += 1
        try:
            for path in (
                "/api/benchmarks/suites",
                "/api/benchmarks/suites/fever",
                "/api/benchmarks/suites/controlled/experiments/full_system",
                "/api/benchmarks/suites/fever/experiments/llm_assisted",
                "/api/benchmarks/research/expanded-budgets",
                "/api/benchmarks/research/profiling",
            ):
                resp = client.get(path)
                assert resp.status_code == 200, f"Expected 200 for {path}, got {resp.status_code}"
        finally:
            for _ in range(acquired):
                sem.release()


@pytest.mark.parametrize(
    "path",
    [
        "/api/benchmarks/suites/unknown",
        "/api/benchmarks/suites/..%5C..%5Cetc",
        "/api/benchmarks/suites/fever/experiments/nonexistent",
        "/api/benchmarks/suites/fever/experiments/..%5Csecret",
        "/api/benchmarks/suites/unknown/experiments/full_system",
    ],
)
def test_unknown_ids_and_path_traversal_return_404_not_found(monkeypatch, path: str):
    with _make_client_with_failed_verifier(monkeypatch) as client:
        resp = client.get(path)
        assert resp.status_code == 404
        body = resp.json()
        assert body["error_code"] == "NOT_FOUND"
        assert "message" in body
        assert "details" in body


def test_missing_artifact_returns_503_unavailable(monkeypatch, tmp_path):
    empty_loader = BenchmarkArtifactLoader(results_dir=tmp_path)
    monkeypatch.setattr(
        "src.api.benchmark_routes.load_benchmark_suite",
        empty_loader.load_suite,
    )
    monkeypatch.setattr(
        "src.api.benchmark_routes.load_expanded_budgets",
        lambda: (_ for _ in ()).throw(
            ArtifactUnavailableError(
                message="Expanded budgets artifact is missing.",
                details={"artifact_id": "research/expanded_budgets", "reason": "file_missing"},
            )
        ),
    )

    with _make_client_with_failed_verifier(monkeypatch) as client:
        r1 = client.get("/api/benchmarks/suites/fever")
        assert r1.status_code == 503
        assert r1.json()["error_code"] == "ARTIFACT_UNAVAILABLE"

        r2 = client.get("/api/benchmarks/research/expanded-budgets")
        assert r2.status_code == 503
        assert r2.json()["error_code"] == "ARTIFACT_UNAVAILABLE"
        assert r2.json()["details"]["reason"] == "file_missing"


def test_invalid_artifact_returns_500_artifact_invalid(monkeypatch):
    monkeypatch.setattr(
        "src.api.benchmark_routes.load_benchmark_experiment",
        lambda suite_id, experiment_key: (_ for _ in ()).throw(
            ArtifactInvalidError(
                message="Artifact failed SHA-256 verification.",
                details={"artifact_id": f"{suite_id}/{experiment_key}", "reason": "hash_mismatch"},
            )
        ),
    )

    with _make_client_with_failed_verifier(monkeypatch) as client:
        resp = client.get("/api/benchmarks/suites/fever/experiments/full_system")
        assert resp.status_code == 500
        body = resp.json()
        assert body["error_code"] == "ARTIFACT_INVALID"
        assert body["details"]["reason"] == "hash_mismatch"
