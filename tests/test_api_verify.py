"""Tests for Phase 4.3 POST /api/verify, concurrency guard, and error handling."""

import threading
import time
from fastapi.testclient import TestClient
import httpx

from src.api import create_app
from src.pipeline.lifecycle import ModelLoadError
from src.pipeline.schema import EvidencePassage, SubClaim, Verdict, VerificationResult
from src.pipeline.verifier import DEFAULT_MAX_CLAIM_LENGTH


def _make_sample_result(claim: str, verdict: Verdict = Verdict.SUPPORTED) -> VerificationResult:
    return VerificationResult(
        claim=claim,
        verdict=verdict,
        confidence=0.85,
        uncertainty=0.15,
        conflict_detected=False,
        subclaims=[SubClaim(id="subclaim_1", text=claim, verdict=verdict, confidence=0.85)],
        evidence=[
            EvidencePassage(
                id="doc1#0",
                doc_id="doc1",
                text="Sample supporting evidence.",
                retrieval_score=0.9,
                relevance_score=0.88,
            )
        ],
        reasoning="Supported by sample evidence.",
        metadata={"aggregation": {"dominant_label": "SUPPORT"}},
    )


class _FakeVerifier:
    def __init__(self, profile: str = "default", fn=None):
        self.profile = profile
        self._fn = fn

    def verify(self, claim: str) -> VerificationResult:
        if self._fn is not None:
            return self._fn(claim)
        return _make_sample_result(claim)

    def close(self) -> None:
        pass


def _patch_lifecycle(monkeypatch, factory=None):
    def fake_get_verifier(*, config_path="default", preload_models=False, **kwargs):
        if factory is not None:
            return factory(config_path, preload_models)
        return _FakeVerifier(profile=str(config_path))

    monkeypatch.setattr("src.api.app.get_verifier", fake_get_verifier)
    monkeypatch.setattr("src.api.routes.get_verifier", fake_get_verifier)
    monkeypatch.setattr("src.api.app.reset_verifier_registry", lambda: None)
    monkeypatch.setattr("src.api.app.reset_model_cache", lambda: None)


def test_verify_default_and_other_user_facing_profiles(monkeypatch):
    seen_profiles = []

    def factory(config_path, preload):
        seen_profiles.append((config_path, preload))
        return _FakeVerifier(profile=str(config_path))

    _patch_lifecycle(monkeypatch, factory=factory)
    app = create_app()
    with TestClient(app) as client:
        for prof in ("default", "expanded", "controlled"):
            resp = client.post("/api/verify", json={"claim": "  The Earth orbits the Sun.  ", "profile": prof})
            assert resp.status_code == 200
            data = resp.json()
            assert data["profile"] == prof
            assert isinstance(data["processing_time_ms"], float)
            assert data["processing_time_ms"] >= 0.0
            assert data["result"]["claim"] == "The Earth orbits the Sun."
            assert data["result"]["verdict"] == "SUPPORTED"
            assert len(data["result"]["evidence"]) == 1

    assert ("expanded", True) in seen_profiles
    assert ("controlled", True) in seen_profiles


def test_verify_rejects_empty_whitespace_and_oversized_claims(monkeypatch):
    _patch_lifecycle(monkeypatch)
    app = create_app()
    with TestClient(app) as client:
        for bad_claim in ("", "   ", "\n\t "):
            resp = client.post("/api/verify", json={"claim": bad_claim, "profile": "default"})
            assert resp.status_code == 400
            body = resp.json()
            assert body["error_code"] == "VALIDATION_ERROR"
            assert body["details"]["field"] == "claim"

        too_long = "a" * (DEFAULT_MAX_CLAIM_LENGTH + 1)
        resp = client.post("/api/verify", json={"claim": too_long, "profile": "default"})
        assert resp.status_code == 400
        assert resp.json()["error_code"] == "VALIDATION_ERROR"


def test_verify_rejects_unknown_and_baseline_profiles_unconditionally(monkeypatch):
    monkeypatch.setenv("MISINFO_ALLOW_DIAGNOSTIC_API", "true")
    _patch_lifecycle(monkeypatch)
    app = create_app()
    with TestClient(app) as client:
        for bad_profile in ("baseline", "unknown", "../default", "configs/default.yaml"):
            resp = client.post("/api/verify", json={"claim": "Valid claim.", "profile": bad_profile})
            assert resp.status_code == 400
            body = resp.json()
            assert body["error_code"] == "INVALID_CONFIGURATION"
            assert body["details"]["field"] == "profile"


def test_verify_rejected_when_api_unready(monkeypatch):
    def failing_startup(*, config_path="default", preload_models=False, **kwargs):
        raise ModelLoadError("C:/internal/path/model.bin missing")

    monkeypatch.setattr("src.api.app.get_verifier", failing_startup)
    monkeypatch.setattr("src.api.app.reset_verifier_registry", lambda: None)
    monkeypatch.setattr("src.api.app.reset_model_cache", lambda: None)

    app = create_app()
    with TestClient(app) as client:
        resp = client.post("/api/verify", json={"claim": "Valid claim.", "profile": "default"})
        assert resp.status_code == 503
        body = resp.json()
        assert body["error_code"] == "SERVICE_UNAVAILABLE"
        assert body["details"]["reason"] == "not_ready"


def test_semaphore_capacity_exhaustion_and_release_on_success_and_exception(monkeypatch):
    should_fail = {"flag": False}

    def factory(config_path, preload):
        def run(claim: str):
            if should_fail["flag"]:
                raise RuntimeError(r"C:\secret\internal\stack_detail failed")
            return _make_sample_result(claim)

        return _FakeVerifier(profile=str(config_path), fn=run)

    _patch_lifecycle(monkeypatch, factory=factory)
    app = create_app(max_concurrent_verifications=1, verify_wait_timeout_s=0.05)

    with TestClient(app, raise_server_exceptions=False) as client:
        # 1. Exhaust semaphore externally -> 503 capacity_exhausted
        assert app.state.verify_semaphore.acquire(blocking=False) is True
        try:
            busy = client.post("/api/verify", json={"claim": "Valid claim.", "profile": "default"})
            assert busy.status_code == 503
            assert busy.json()["error_code"] == "SERVICE_UNAVAILABLE"
            assert busy.json()["details"]["reason"] == "capacity_exhausted"
        finally:
            app.state.verify_semaphore.release()

        # 2. Succeeds after release
        ok = client.post("/api/verify", json={"claim": "Valid claim.", "profile": "default"})
        assert ok.status_code == 200

        # 3. Exception releases semaphore and returns sanitized 500
        should_fail["flag"] = True
        err_resp = client.post("/api/verify", json={"claim": "Valid claim.", "profile": "default"})
        assert err_resp.status_code == 500
        err_body = err_resp.json()
        assert err_body["error_code"] == "INTERNAL_ERROR"
        assert "secret" not in err_body["message"]
        assert "stack_detail" not in err_body["message"]

        # 4. Subsequent request succeeds because semaphore was released in finally
        should_fail["flag"] = False
        ok2 = client.post("/api/verify", json={"claim": "Valid claim.", "profile": "default"})
        assert ok2.status_code == 200


def test_concurrent_second_request_rejected_while_first_running_and_no_premature_release(monkeypatch):
    entered = threading.Event()
    release_first = threading.Event()

    def factory(config_path, preload):
        def run(claim: str):
            if claim == "first":
                entered.set()
                release_first.wait(timeout=5.0)
            return _make_sample_result(claim)

        return _FakeVerifier(profile=str(config_path), fn=run)

    _patch_lifecycle(monkeypatch, factory=factory)
    app = create_app(max_concurrent_verifications=1, verify_wait_timeout_s=0.05)

    with TestClient(app) as client:
        first_result = {}

        def run_first():
            first_result["resp"] = client.post("/api/verify", json={"claim": "first", "profile": "default"})

        t = threading.Thread(target=run_first)
        t.start()
        assert entered.wait(timeout=3.0)

        # Second request while first is genuinely running -> 503
        second = client.post("/api/verify", json={"claim": "second", "profile": "default"})
        assert second.status_code == 503
        assert second.json()["details"]["reason"] == "capacity_exhausted"

        release_first.set()
        t.join(timeout=3.0)
        assert first_result["resp"].status_code == 200

        # After first finishes, a new request succeeds
        third = client.post("/api/verify", json={"claim": "third", "profile": "default"})
        assert third.status_code == 200


def test_client_timeout_does_not_prematurely_release_semaphore(monkeypatch):
    entered = threading.Event()
    release_slow = threading.Event()

    def factory(config_path, preload):
        def run(claim: str):
            if claim == "slow":
                entered.set()
                release_slow.wait(timeout=5.0)
            return _make_sample_result(claim)

        return _FakeVerifier(profile=str(config_path), fn=run)

    _patch_lifecycle(monkeypatch, factory=factory)
    app = create_app(max_concurrent_verifications=1, verify_wait_timeout_s=0.05)

    with TestClient(app) as client:
        # Simulate client stopping waiting via short httpx timeout while inference continues
        def trigger_timeout():
            try:
                client.post("/api/verify", json={"claim": "slow", "profile": "default"}, timeout=0.08)
            except httpx.TimeoutException:
                pass

        t = threading.Thread(target=trigger_timeout)
        t.start()
        assert entered.wait(timeout=3.0)
        t.join(timeout=3.0)

        # Client stopped waiting, but inference is still running -> semaphore MUST still be held
        still_busy = client.post("/api/verify", json={"claim": "after_timeout", "profile": "default"})
        assert still_busy.status_code == 503
        assert still_busy.json()["details"]["reason"] == "capacity_exhausted"

        # Now let slow inference finish -> semaphore is released cleanly
        release_slow.set()
        deadline = time.monotonic() + 3.0
        while time.monotonic() < deadline:
            probe = client.post("/api/verify", json={"claim": "recovered", "profile": "default"})
            if probe.status_code == 200:
                break
            time.sleep(0.05)
        assert probe.status_code == 200


def test_internal_error_logs_server_side_without_leaking_to_client(monkeypatch, caplog):
    def factory(config_path, preload):
        def run(claim: str):
            raise RuntimeError(r"C:\secret\weights\internal_crash_token")

        return _FakeVerifier(profile=str(config_path), fn=run)

    _patch_lifecycle(monkeypatch, factory=factory)
    app = create_app()
    with TestClient(app, raise_server_exceptions=False) as client:
        resp = client.post("/api/verify", json={"claim": "Valid claim.", "profile": "default"})
        assert resp.status_code == 500
        body = resp.json()
        assert body == {
            "error_code": "INTERNAL_ERROR",
            "message": "An internal verification error occurred.",
            "details": None,
        }
        assert "internal_crash_token" in caplog.text


def test_shutdown_waits_for_active_verification_before_clearing_resources(monkeypatch):
    entered = threading.Event()
    release_verify = threading.Event()
    events = []

    def factory(config_path, preload):
        def run(claim: str):
            entered.set()
            release_verify.wait(timeout=5.0)
            events.append("verify_finished")
            return _make_sample_result(claim)

        return _FakeVerifier(profile=str(config_path), fn=run)

    monkeypatch.setattr("src.api.app.get_verifier", lambda **kw: factory(kw.get("config_path", "default"), kw.get("preload_models", False)))
    monkeypatch.setattr("src.api.routes.get_verifier", lambda **kw: factory(kw.get("config_path", "default"), kw.get("preload_models", False)))
    monkeypatch.setattr("src.api.app.reset_verifier_registry", lambda: events.append("reset_registry"))
    monkeypatch.setattr("src.api.app.reset_model_cache", lambda: events.append("reset_cache"))

    app = create_app(max_concurrent_verifications=1, verify_wait_timeout_s=0.05, shutdown_drain_timeout_s=5.0)
    client_cm = TestClient(app)
    client = client_cm.__enter__()

    verify_out = {}

    def run_verify():
        verify_out["resp"] = client.post("/api/verify", json={"claim": "active", "profile": "default"})

    t_verify = threading.Thread(target=run_verify)
    t_verify.start()
    assert entered.wait(timeout=3.0)

    shutdown_done = threading.Event()

    def run_shutdown():
        client_cm.__exit__(None, None, None)
        shutdown_done.set()

    t_shutdown = threading.Thread(target=run_shutdown)
    t_shutdown.start()

    # Give lifespan teardown a moment to hit drain_concurrency_guard; it MUST block on active verify
    time.sleep(0.15)
    assert not shutdown_done.is_set()
    assert "reset_registry" not in events
    assert "reset_cache" not in events
    assert app.state.shutting_down is True

    # Release active verification -> verify finishes first, then registry & cache reset
    release_verify.set()
    t_verify.join(timeout=3.0)
    t_shutdown.join(timeout=3.0)

    assert verify_out["resp"].status_code == 200
    assert shutdown_done.is_set()
    assert events == ["verify_finished", "reset_registry", "reset_cache"]


def test_verify_and_ready_reject_during_shutdown(monkeypatch):
    _patch_lifecycle(monkeypatch)
    app = create_app()
    with TestClient(app) as client:
        app.state.shutting_down = True
        app.state.default_verifier_status = "shutting_down"
        app.state.readiness_message = "Verification service is shutting down."

        ready = client.get("/api/health/ready")
        assert ready.status_code == 503
        assert ready.json()["default_verifier_status"] == "shutting_down"

        resp = client.post("/api/verify", json={"claim": "During shutdown.", "profile": "default"})
        assert resp.status_code == 503
        assert resp.json()["error_code"] == "SERVICE_UNAVAILABLE"
        assert resp.json()["details"]["reason"] == "shutting_down"


def test_shutdown_drain_timeout_skips_resource_cleanup_and_lets_active_verify_finish(monkeypatch, caplog):
    entered = threading.Event()
    release_verify = threading.Event()
    events = []

    def factory(config_path, preload):
        def run(claim: str):
            entered.set()
            release_verify.wait(timeout=5.0)
            events.append("verify_finished")
            return _make_sample_result(claim)

        return _FakeVerifier(profile=str(config_path), fn=run)

    monkeypatch.setattr("src.api.app.get_verifier", lambda **kw: factory(kw.get("config_path", "default"), kw.get("preload_models", False)))
    monkeypatch.setattr("src.api.routes.get_verifier", lambda **kw: factory(kw.get("config_path", "default"), kw.get("preload_models", False)))
    monkeypatch.setattr("src.api.app.reset_verifier_registry", lambda: events.append("reset_registry"))
    monkeypatch.setattr("src.api.app.reset_model_cache", lambda: events.append("reset_cache"))

    app = create_app(
        max_concurrent_verifications=1,
        verify_wait_timeout_s=0.05,
        shutdown_drain_timeout_s=0.05,
    )
    client_cm = TestClient(app)
    client = client_cm.__enter__()

    verify_out = {}

    def run_verify():
        verify_out["resp"] = client.post("/api/verify", json={"claim": "long_active", "profile": "default"})

    t_verify = threading.Thread(target=run_verify)
    t_verify.start()
    assert entered.wait(timeout=3.0)

    # Initiate shutdown while active verification remains blocked past the 0.05s drain timeout
    client_cm.__exit__(None, None, None)

    assert app.state.shutting_down is True
    assert "reset_registry" not in events
    assert "reset_cache" not in events
    assert "skipping registry and model-cache cleanup" in caplog.text

    # Active verification can still finish and release its semaphore normally
    release_verify.set()
    t_verify.join(timeout=3.0)

    assert verify_out["resp"].status_code == 200
    assert events == ["verify_finished"]
    assert app.state.verify_semaphore.acquire(blocking=False) is True
    app.state.verify_semaphore.release()

