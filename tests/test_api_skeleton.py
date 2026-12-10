"""Tests for the Phase 4.2 FastAPI application skeleton."""

from fastapi import FastAPI
from fastapi.testclient import TestClient

from src.api import create_app
from src.pipeline.lifecycle import ModelLoadError
from src.utils.config import ALLOWED_CONFIGS


class _StubVerifier:
    def close(self) -> None:
        pass


def test_create_app_structure_has_expected_routes():
    app = create_app()
    assert isinstance(app, FastAPI)
    paths = {route.path for route in app.routes}
    assert "/api/health/live" in paths
    assert "/api/health/ready" in paths
    assert "/api/configurations" in paths
    assert "/api/verify" in paths


def test_lifespan_ready_and_shutdown_cleanup(monkeypatch):
    calls = {"get": [], "reset_reg": 0, "reset_cache": 0}

    def fake_get_verifier(*, config_path="default", preload_models=False, **kwargs):
        calls["get"].append((config_path, preload_models))
        return _StubVerifier()

    def fake_reset_reg():
        calls["reset_reg"] += 1

    def fake_reset_cache():
        calls["reset_cache"] += 1

    monkeypatch.setattr("src.api.app.get_verifier", fake_get_verifier)
    monkeypatch.setattr("src.api.app.reset_verifier_registry", fake_reset_reg)
    monkeypatch.setattr("src.api.app.reset_model_cache", fake_reset_cache)

    app = create_app()
    with TestClient(app) as client:
        assert calls["get"] == [("default", True)]

        live = client.get("/api/health/live")
        assert live.status_code == 200
        assert live.json() == {"status": "alive"}

        ready = client.get("/api/health/ready")
        assert ready.status_code == 200
        data = ready.json()
        assert data["status"] == "ready"
        assert data["ready"] is True
        assert data["default_verifier_status"] == "ready"
        assert data["message"] is None

    assert calls["reset_reg"] == 1
    assert calls["reset_cache"] == 1


def test_lifespan_failed_init_keeps_liveness_up_and_readiness_503_sanitized(monkeypatch):
    def failing_get_verifier(*args, **kwargs):
        raise ModelLoadError(r"C:\secret\internal\path\model.bin failed to load")

    monkeypatch.setattr("src.api.app.get_verifier", failing_get_verifier)
    monkeypatch.setattr("src.api.app.reset_verifier_registry", lambda: None)
    monkeypatch.setattr("src.api.app.reset_model_cache", lambda: None)

    app = create_app()
    with TestClient(app) as client:
        live = client.get("/api/health/live")
        assert live.status_code == 200
        assert live.json() == {"status": "alive"}

        ready = client.get("/api/health/ready")
        assert ready.status_code == 503
        data = ready.json()
        assert data["status"] == "not_ready"
        assert data["ready"] is False
        assert data["default_verifier_status"] == "failed"
        assert data["message"]
        assert "secret" not in data["message"]
        assert "Traceback" not in data["message"]


def test_readiness_503_while_initializing(monkeypatch):
    monkeypatch.setattr("src.api.app.get_verifier", lambda **kw: _StubVerifier())
    monkeypatch.setattr("src.api.app.reset_verifier_registry", lambda: None)
    monkeypatch.setattr("src.api.app.reset_model_cache", lambda: None)

    app = create_app()
    # Direct request without lifespan sets default_verifier_status="initializing"
    client = TestClient(app, raise_server_exceptions=True)
    app.state.default_verifier_status = "initializing"
    ready = client.get("/api/health/ready")
    assert ready.status_code == 503
    assert ready.json()["default_verifier_status"] == "initializing"
    assert client.get("/api/health/live").status_code == 200


def test_configurations_endpoint_classifications_and_no_paths(monkeypatch):
    monkeypatch.setattr("src.api.app.get_verifier", lambda **kw: _StubVerifier())
    monkeypatch.setattr("src.api.app.reset_verifier_registry", lambda: None)
    monkeypatch.setattr("src.api.app.reset_model_cache", lambda: None)

    app = create_app()
    with TestClient(app) as client:
        resp = client.get("/api/configurations")
        assert resp.status_code == 200
        payload = resp.json()

    assert payload["default_profile"] == "default"
    by_id = {p["id"]: p for p in payload["profiles"]}
    assert set(by_id.keys()) == set(ALLOWED_CONFIGS.keys())

    assert by_id["default"]["category"] == "standard"
    assert by_id["default"]["user_facing"] is True

    assert by_id["expanded"]["category"] == "advanced"
    assert by_id["expanded"]["user_facing"] is True
    assert by_id["expanded"]["warning"]

    assert by_id["controlled"]["category"] == "experimental"
    assert by_id["controlled"]["user_facing"] is True
    assert by_id["controlled"]["warning"]

    assert by_id["baseline"]["category"] == "diagnostic"
    assert by_id["baseline"]["user_facing"] is False
    assert by_id["baseline"]["retrieval_enabled"] is False
    assert by_id["baseline"]["warning"]

    raw_text = str(payload)
    assert "corpus_path" not in raw_text
    assert "bm25_index_path" not in raw_text
    assert "dense_index_path" not in raw_text
    assert "configs/" not in raw_text


def test_cors_defaults_and_custom_origins(monkeypatch):
    monkeypatch.setattr("src.api.app.get_verifier", lambda **kw: _StubVerifier())
    monkeypatch.setattr("src.api.app.reset_verifier_registry", lambda: None)
    monkeypatch.setattr("src.api.app.reset_model_cache", lambda: None)

    app = create_app()
    with TestClient(app) as client:
        ok = client.get("/api/health/live", headers={"Origin": "http://localhost:5173"})
        assert ok.status_code == 200
        assert ok.headers.get("access-control-allow-origin") == "http://localhost:5173"
        assert ok.headers.get("access-control-allow-credentials") != "true"

        blocked = client.get("/api/health/live", headers={"Origin": "https://evil.example.com"})
        assert blocked.status_code == 200
        assert "access-control-allow-origin" not in blocked.headers

    monkeypatch.setenv("MISINFO_CORS_ORIGINS", "https://app.example.org")
    custom_app = create_app()
    with TestClient(custom_app) as custom_client:
        custom_ok = custom_client.get("/api/health/live", headers={"Origin": "https://app.example.org"})
        assert custom_ok.headers.get("access-control-allow-origin") == "https://app.example.org"
