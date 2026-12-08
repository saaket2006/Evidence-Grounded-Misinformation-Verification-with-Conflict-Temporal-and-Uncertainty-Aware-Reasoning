"""Regression and security tests for Phase 3.2.1: Safe Index Serialization & Corpus Integrity."""

import json
import pickle
from pathlib import Path

import pytest
import torch

from src.retrieval.bm25 import BM25Retriever
from src.retrieval.corpus import CorpusManager
from src.retrieval.dense import DenseRetriever


def _make_mini_corpus(tmp_path: Path, docs=None) -> CorpusManager:
    corpus_file = tmp_path / "corpus.jsonl"
    if docs is None:
        docs = [
            {"id": "doc_1", "title": "Paris", "text": "Paris is the capital of France."},
            {"id": "doc_2", "title": "Berlin", "text": "Berlin is the capital of Germany."},
            {"id": "doc_3", "title": "Tokyo", "text": "Tokyo is the capital of Japan."},
        ]
    corpus_file.write_text("\n".join(json.dumps(d) for d in docs) + "\n", encoding="utf-8")
    return CorpusManager(corpus_file)


def test_bm25_safe_save_and_load_preserves_scores(tmp_path):
    """1. Successful BM25 JSON save/load preserves exact retrieval results and scores."""
    cm = _make_mini_corpus(tmp_path)
    bm25 = BM25Retriever(cm)
    before = bm25.search("capital of France Paris", top_k=2)

    idx_path = tmp_path / "bm25.json"
    bm25.save_index(idx_path)
    assert idx_path.exists()

    # Must be valid UTF-8 JSON with format_version & corpus_sha256
    raw = json.loads(idx_path.read_text(encoding="utf-8"))
    assert raw["metadata"]["format_version"] == "2.0"
    assert raw["metadata"]["corpus_sha256"] == cm.compute_sha256()

    bm25_loaded = BM25Retriever(cm, index_path=idx_path)
    after = bm25_loaded.search("capital of France Paris", top_k=2)
    assert [(r.id, r.retrieval_score) for r in after] == [(r.id, r.retrieval_score) for r in before]


def test_dense_safe_save_and_load_weights_only(tmp_path):
    """2. Successful Dense save/load using weights_only=True preserves embeddings and search."""
    cm = _make_mini_corpus(tmp_path)
    dense = DenseRetriever(cm, device="cpu")
    dense.embeddings = torch.tensor(
        [[1.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, 0.0], [0.0, 0.0, 1.0, 0.0]],
        dtype=torch.float32,
    )
    dense.doc_ids = ["doc_1", "doc_2", "doc_3"]

    idx_path = tmp_path / "dense_index.pt"
    dense.save_index(idx_path)
    assert idx_path.exists()

    dense_loaded = DenseRetriever(cm, index_path=idx_path, device="cpu")
    assert dense_loaded.embeddings is not None
    assert dense_loaded.embeddings.shape == (3, 4)
    assert dense_loaded.doc_ids == ["doc_1", "doc_2", "doc_3"]


def test_reject_malformed_and_legacy_pickle_index_files(tmp_path):
    """3. Malformed files and untrusted pickle files must be rejected without pickle.load."""
    cm = _make_mini_corpus(tmp_path)

    bad_json = tmp_path / "corrupt_bm25.json"
    bad_json.write_text("{not valid json", encoding="utf-8")
    with pytest.raises(ValueError):
        BM25Retriever(cm, index_path=bad_json)

    legacy_pkl = tmp_path / "legacy_bm25.pkl"
    with open(legacy_pkl, "wb") as f:
        pickle.dump({"bm25": None, "doc_ids": ["doc_1"]}, f)
    with pytest.raises(ValueError):
        BM25Retriever(cm, index_path=legacy_pkl)

    bad_pt = tmp_path / "corrupt_dense.pt"
    bad_pt.write_bytes(b"corrupted binary payload")
    with pytest.raises(ValueError):
        DenseRetriever(cm, index_path=bad_pt, device="cpu")


def test_reject_incompatible_index_version(tmp_path):
    """4. Indexes with unsupported format_version must be rejected."""
    cm = _make_mini_corpus(tmp_path)
    bm25 = BM25Retriever(cm)
    idx_path = tmp_path / "bm25.json"
    bm25.save_index(idx_path)

    payload = json.loads(idx_path.read_text(encoding="utf-8"))
    payload["metadata"]["format_version"] = "1.0"
    idx_path.write_text(json.dumps(payload), encoding="utf-8")

    with pytest.raises(ValueError, match="version"):
        BM25Retriever(cm, index_path=idx_path)


def test_detect_corpus_hash_mismatch(tmp_path):
    """5. Modifying the source corpus must trigger a SHA-256 mismatch error on index load."""
    cm = _make_mini_corpus(tmp_path)
    bm25 = BM25Retriever(cm)
    idx_path = tmp_path / "bm25.json"
    bm25.save_index(idx_path)

    # Modify corpus on disk
    cm_modified = _make_mini_corpus(
        tmp_path,
        docs=[
            {"id": "doc_1", "title": "Paris", "text": "Paris is the capital of France (updated)."},
            {"id": "doc_2", "title": "Berlin", "text": "Berlin is the capital of Germany."},
            {"id": "doc_3", "title": "Tokyo", "text": "Tokyo is the capital of Japan."},
        ],
    )
    with pytest.raises(ValueError, match="SHA-256|stale|rebuild"):
        BM25Retriever(cm_modified, index_path=idx_path)


def test_detect_missing_metadata(tmp_path):
    """6. Indexes missing required metadata must be rejected."""
    cm = _make_mini_corpus(tmp_path)
    idx_path = tmp_path / "no_meta_dense.pt"
    torch.save(
        {
            "embeddings": torch.zeros((3, 4), dtype=torch.float32),
            "doc_ids": ["doc_1", "doc_2", "doc_3"],
            "model_name": "sentence-transformers/all-MiniLM-L6-v2",
        },
        idx_path,
    )
    with pytest.raises(ValueError, match="metadata"):
        DenseRetriever(cm, index_path=idx_path, device="cpu")


def test_validate_dense_embedding_dimensions(tmp_path):
    """7. Dense index loader must reject mismatched tensor row counts or embedding dimensions."""
    cm = _make_mini_corpus(tmp_path)
    dense = DenseRetriever(cm, device="cpu")
    dense.embeddings = torch.zeros((3, 4), dtype=torch.float32)
    dense.doc_ids = ["doc_1", "doc_2", "doc_3"]
    idx_path = tmp_path / "dense_index.pt"
    dense.save_index(idx_path)

    # Tamper embedding_dim in metadata
    payload = torch.load(idx_path, map_location="cpu", weights_only=True)
    payload["metadata"]["embedding_dim"] = 384
    torch.save(payload, idx_path)

    with pytest.raises(ValueError, match="dimension"):
        DenseRetriever(cm, index_path=idx_path, device="cpu")


def test_standard_and_controlled_indexes_compatible():
    """8. Both standard (FEVER) and controlled indexes load cleanly with integrity validation."""
    assert Path("data/indexes/bm25.json").exists()
    assert Path("data/controlled/indexes/bm25.json").exists()
    cm_std = CorpusManager("data/processed/corpus.jsonl")
    bm25_std = BM25Retriever(cm_std, index_path="data/indexes/bm25.json")
    dense_std = DenseRetriever(cm_std, index_path="data/indexes/dense_index.pt", device="cpu")
    assert len(bm25_std.doc_ids) == 100
    assert dense_std.embeddings.shape == (100, 384)

    cm_ctrl = CorpusManager("data/controlled/corpus.jsonl")
    bm25_ctrl = BM25Retriever(cm_ctrl, index_path="data/controlled/indexes/bm25.json")
    dense_ctrl = DenseRetriever(cm_ctrl, index_path="data/controlled/indexes/dense_index.pt", device="cpu")
    assert len(bm25_ctrl.doc_ids) == 20
    assert dense_ctrl.embeddings.shape == (20, 384)


def test_retrieval_parity_after_migration(tmp_path):
    """9. Migrated BM25 index produces identical top-k rankings and scores as in-memory build."""
    cm = CorpusManager("data/processed/corpus.jsonl")
    bm25_fresh = BM25Retriever(cm)
    bm25_saved = BM25Retriever(cm, index_path="data/indexes/bm25.json")

    query = "Margaret Thatcher Prime Minister United Kingdom"
    res_fresh = bm25_fresh.search(query, top_k=5)
    res_saved = bm25_saved.search(query, top_k=5)
    assert [(r.id, r.retrieval_score) for r in res_saved] == [(r.id, r.retrieval_score) for r in res_fresh]
