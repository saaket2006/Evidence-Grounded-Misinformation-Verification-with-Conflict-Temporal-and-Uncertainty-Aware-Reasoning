"""Concurrency, thread-safety, offline loading, and lifecycle registry tests (Phase 3.2.3)."""

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import threading
import pytest

from src.nli.classifier import TransformerNLIClassifier
from src.pipeline.lifecycle import (
    ModelLoadError,
    ThreadSafeModelCache,
    VerifierRegistry,
    get_verifier,
    is_offline_mode,
    reset_model_cache,
    reset_verifier_registry,
    shared_model_cache,
)
from src.pipeline.schema import Verdict
from src.pipeline.verifier import MisinformationVerifier
from src.reranking.cross_encoder import CrossEncoderReranker
from src.retrieval.corpus import CorpusManager
from src.retrieval.dense import DenseRetriever
from src.utils.config import load_config


@pytest.fixture(autouse=True)
def _clean_registries():
    """Ensure clean registry and model cache state before and after each test."""
    reset_verifier_registry()
    reset_model_cache()
    yield
    reset_verifier_registry()
    reset_model_cache()


def test_concurrent_model_cache_loads_once():
    """Requirement 1: Concurrent initialization does not duplicate model loading."""
    cache = ThreadSafeModelCache()
    load_count = 0
    count_lock = threading.Lock()
    barrier = threading.Barrier(6)

    def loader():
        nonlocal load_count
        with count_lock:
            load_count += 1
        return {"weights": "ok"}

    def worker():
        barrier.wait(timeout=5)
        return cache.get_or_load("nli", "mock-model", "cpu", loader)

    with ThreadPoolExecutor(max_workers=6) as pool:
        results = list(pool.map(lambda _: worker(), range(6)))

    assert load_count == 1
    assert all(r is results[0] for r in results)
    assert cache.stats()["cached_models"] == 1


def test_failed_initialization_does_not_cache_partial_state(monkeypatch):
    """Requirement 2: Failed initialization does not leave an invalid cached instance."""
    cache = ThreadSafeModelCache()
    attempts = 0

    def flaky_loader():
        nonlocal attempts
        attempts += 1
        if attempts == 1:
            raise RuntimeError("simulated load failure")
        return {"weights": "recovered"}

    with pytest.raises(RuntimeError, match="simulated load failure"):
        cache.get_or_load("dense", "mock-dense", "cpu", flaky_loader)

    assert cache.stats()["cached_models"] == 0

    recovered = cache.get_or_load("dense", "mock-dense", "cpu", flaky_loader)
    assert recovered == {"weights": "recovered"}
    assert attempts == 2

    # Also verify TransformerNLIClassifier does not leave partial tokenizer/model on failure
    clf = TransformerNLIClassifier(model_name="nonexistent/local-model", device="cpu", use_shared_cache=False)

    def fail_bundle():
        raise ModelLoadError("cannot load model")

    monkeypatch.setattr(clf, "_load_model_bundle", fail_bundle)
    with pytest.raises(ModelLoadError):
        clf._ensure_model()

    assert clf.tokenizer is None
    assert clf.model is None
    assert clf._label_index_map == {}


def test_verifier_registry_reuses_identical_configurations():
    """Requirement 3: Identical configurations reuse the same MisinformationVerifier instance."""
    registry = VerifierRegistry()
    barrier = threading.Barrier(4)

    def get_default(_):
        barrier.wait(timeout=5)
        return registry.get_or_create(config_path="default")

    with ThreadPoolExecutor(max_workers=4) as pool:
        verifiers = list(pool.map(get_default, range(4)))

    assert len(registry) == 1
    assert all(v is verifiers[0] for v in verifiers)

    # Canonical relative alias resolves to the same config key
    v_alias = registry.get_or_create(config="configs/default.yaml")
    assert v_alias is verifiers[0]


def test_verifier_registry_isolates_different_and_mutated_configurations():
    """Requirement 4: Different configurations remain isolated and caller dict mutations do not leak."""
    registry = VerifierRegistry()

    cfg_a = load_config("default")
    cfg_b = load_config("controlled")

    v_a = registry.get_or_create(config=cfg_a)
    v_b = registry.get_or_create(config=cfg_b)

    assert v_a is not v_b
    assert len(registry) == 2

    # Mutate caller dict after registration; must not affect registered verifier
    cfg_a["retrieval"]["top_k_candidates"] = 999
    assert v_a.top_k_candidates != 999


def test_concurrent_verification_does_not_mix_results():
    """Requirement 5: Concurrent verification does not mix intermediate results."""
    verifier = get_verifier(config_path="default", preload_models=True)

    claims = [
        "Vaccines cause autism.",
        "The Earth orbits the Sun.",
        "Drinking bleach cures viral infections.",
        "Water boils at 100 degrees Celsius at standard atmospheric pressure.",
    ]

    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(verifier.verify, claims))

    assert len(results) == len(claims)
    for submitted_claim, res in zip(claims, results):
        assert res.claim == submitted_claim
        assert res.verdict in (Verdict.SUPPORTED, Verdict.CONTRADICTED, Verdict.INSUFFICIENT_EVIDENCE)
        assert isinstance(res.confidence, float)
        assert isinstance(res.uncertainty, float)


def test_shared_retrieval_structures_consistent_under_concurrency():
    """Requirement 6: Shared CorpusManager, BM25, and DenseRetriever remain consistent under concurrency."""
    cfg = load_config("default")
    corpus_path = Path(cfg["retrieval"]["corpus_path"])
    dense_index_path = Path(cfg["retrieval"]["dense_index_path"])
    corpus = CorpusManager(corpus_path)
    dense = DenseRetriever(corpus, index_path=dense_index_path, device="cpu")
    dense._ensure_model()

    queries = [
        "vaccines autism",
        "earth orbits sun",
        "climate change greenhouse",
        "water boiling point",
    ] * 3

    def run_search(q):
        return dense.search(q, top_k=3)

    with ThreadPoolExecutor(max_workers=4) as pool:
        batch_results = list(pool.map(run_search, queries))

    assert len(batch_results) == len(queries)
    # Identical queries must return identical doc IDs and scores
    for i in range(4):
        ids_first = [p.doc_id for p in batch_results[i]]
        ids_repeat = [p.doc_id for p in batch_results[i + 4]]
        assert ids_first == ids_repeat


def test_offline_mode_model_initialization_and_missing_cache_error(monkeypatch, tmp_path):
    """Requirement 7: Respects HF_HUB_OFFLINE/TRANSFORMERS_OFFLINE and gives actionable errors."""
    monkeypatch.setenv("HF_HUB_OFFLINE", "1")
    monkeypatch.setenv("TRANSFORMERS_OFFLINE", "1")
    assert is_offline_mode() is True

    cfg = load_config("default")
    # Real cached NLI model from config should load cleanly in offline mode
    nli = TransformerNLIClassifier(model_name=cfg["nli"]["model_name"], device="cpu", use_shared_cache=False)
    nli._ensure_model()
    assert nli.model is not None

    # Non-existent local/offline model must fail with actionable ModelLoadError
    missing_dir = str(tmp_path / "missing-hf-model")
    bad_dense = DenseRetriever(
        corpus_manager=CorpusManager(tmp_path / "empty.jsonl"),
        model_name=missing_dir,
        device="cpu",
        use_shared_cache=False,
    )
    with pytest.raises(ModelLoadError, match="offline/local mode"):
        bad_dense._ensure_model()

    bad_reranker = CrossEncoderReranker(model_name=missing_dir, device="cpu", use_shared_cache=False)
    with pytest.raises(ModelLoadError, match="offline/local mode"):
        bad_reranker._ensure_model()

    bad_nli = TransformerNLIClassifier(model_name=missing_dir, device="cpu", use_shared_cache=False)
    with pytest.raises(ModelLoadError, match="offline/local mode"):
        bad_nli._ensure_model()


def test_single_request_verification_unchanged():
    """Requirement 8: Direct MisinformationVerifier single-request behavior remains unchanged."""
    direct = MisinformationVerifier(config_path="default")
    managed = get_verifier(config_path="default")

    claim = "The Earth orbits the Sun."
    r1 = direct.verify(claim)
    r2 = managed.verify(claim)

    assert r1.verdict == r2.verdict
    assert r1.confidence == r2.confidence
    assert r1.uncertainty == r2.uncertainty
    assert [p.doc_id for p in r1.evidence] == [p.doc_id for p in r2.evidence]


def test_registry_and_cache_cleanup_reset():
    """Requirement 9: Registry cleanup and reset work cleanly for tests and shutdown."""
    v1 = get_verifier(config_path="default")
    v1.warm_up()
    assert shared_model_cache.stats()["cached_models"] >= 1

    removed = default_remove_check()
    assert removed is True

    v2 = get_verifier(config_path="default")
    assert v2 is not v1

    reset_verifier_registry()
    reset_model_cache()
    assert shared_model_cache.stats()["cached_models"] == 0


def default_remove_check() -> bool:
    from src.pipeline.lifecycle import default_verifier_registry
    return default_verifier_registry.remove(config_path="default")
