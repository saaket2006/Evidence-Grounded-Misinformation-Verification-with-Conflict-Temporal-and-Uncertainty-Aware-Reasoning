"""Lexical BM25 retrieval engine with safe JSON serialization and integrity checks."""

import json
import re
from pathlib import Path
from typing import Any, Dict, List, Optional
from rank_bm25 import BM25Okapi

from src.pipeline.schema import EvidencePassage
from src.retrieval.base import BaseRetriever
from src.retrieval.corpus import CorpusManager
from src.retrieval.integrity import (
    build_index_metadata,
    validate_index_metadata,
    write_json_atomic,
)


def tokenize(text: str) -> List[str]:
    """Simple alphanumeric lowercasing tokenizer for BM25."""
    return re.findall(r"\b\w+\b", text.lower())


class BM25Retriever(BaseRetriever):
    """Lexical retriever based on Okapi BM25."""

    def __init__(self, corpus_manager: CorpusManager, index_path: Optional[str | Path] = None):
        self.corpus_manager = corpus_manager
        self.index_path = Path(index_path) if index_path else None
        self.bm25: Optional[BM25Okapi] = None
        self.doc_ids: List[str] = []
        self.metadata: Dict[str, Any] = {}

        if self.index_path and self.index_path.exists():
            self.load_index(self.index_path)
        elif len(self.corpus_manager) > 0:
            self.build_index()

    def build_index(self) -> None:
        """Build BM25 index from corpus manager documents."""
        self.doc_ids = []
        tokenized_corpus = []
        for doc in self.corpus_manager.documents:
            combined = f"{doc.get('title', '')} {doc.get('text', '')}"
            tokens = tokenize(combined)
            tokenized_corpus.append(tokens)
            self.doc_ids.append(doc["id"])

        if tokenized_corpus:
            self.bm25 = BM25Okapi(tokenized_corpus)
            self.metadata = build_index_metadata(
                index_type="bm25",
                corpus_sha256=self.corpus_manager.compute_sha256(),
                num_documents=len(self.doc_ids),
                config={
                    "k1": float(self.bm25.k1),
                    "b": float(self.bm25.b),
                    "epsilon": float(self.bm25.epsilon),
                },
            )

    def save_index(self, path: Optional[str | Path] = None) -> None:
        """Save BM25 parameters, doc_ids, and integrity metadata atomically as JSON."""
        target_path = Path(path) if path else self.index_path
        if not target_path:
            raise ValueError("No path specified to save BM25 index.")
        if self.bm25 is None:
            raise ValueError("Cannot save BM25 index before building it.")

        metadata = build_index_metadata(
            index_type="bm25",
            corpus_sha256=self.corpus_manager.compute_sha256(),
            num_documents=len(self.doc_ids),
            config={
                "k1": float(self.bm25.k1),
                "b": float(self.bm25.b),
                "epsilon": float(self.bm25.epsilon),
            },
        )
        self.metadata = metadata

        payload = {
            "metadata": metadata,
            "doc_ids": self.doc_ids,
            "bm25": {
                "k1": float(self.bm25.k1),
                "b": float(self.bm25.b),
                "epsilon": float(self.bm25.epsilon),
                "corpus_size": int(self.bm25.corpus_size),
                "avgdl": float(self.bm25.avgdl),
                "doc_freqs": self.bm25.doc_freqs,
                "idf": {str(k): float(v) for k, v in self.bm25.idf.items()},
                "doc_len": [int(x) for x in self.bm25.doc_len],
                "average_idf": float(self.bm25.average_idf),
            },
        }
        write_json_atomic(target_path, payload)

    def load_index(self, path: str | Path) -> None:
        """Load and validate BM25 JSON index from disk (never deserializes pickle)."""
        idx_path = Path(path)
        try:
            raw_text = idx_path.read_text(encoding="utf-8")
            data = json.loads(raw_text)
        except (UnicodeDecodeError, json.JSONDecodeError) as e:
            raise ValueError(
                f"Failed to load BM25 index '{idx_path}' as safe JSON ({e}). "
                f"Legacy pickle deserialization is disabled for security; "
                f"rebuild with 'python scripts/build_index.py' or migrate explicitly via migrate_legacy_bm25_pickle()."
            ) from e

        if not isinstance(data, dict):
            raise ValueError(f"Malformed BM25 index at '{idx_path}': expected JSON object.")

        corpus_sha = self.corpus_manager.compute_sha256()
        expected_docs = len(self.corpus_manager) if len(self.corpus_manager) > 0 else None
        metadata = validate_index_metadata(
            data.get("metadata"),
            expected_type="bm25",
            corpus_sha256=corpus_sha,
            expected_num_documents=expected_docs,
            index_path=idx_path,
        )

        doc_ids = data.get("doc_ids")
        bm25_state = data.get("bm25")
        if not isinstance(doc_ids, list) or not isinstance(bm25_state, dict):
            raise ValueError(f"Malformed BM25 index structure at '{idx_path}'.")
        if len(doc_ids) != metadata["num_documents"]:
            raise ValueError(
                f"BM25 doc_ids length ({len(doc_ids)}) does not match metadata num_documents ({metadata['num_documents']})."
            )

        required_fields = ("k1", "b", "epsilon", "corpus_size", "avgdl", "doc_freqs", "idf", "doc_len", "average_idf")
        for field in required_fields:
            if field not in bm25_state:
                raise ValueError(f"Malformed BM25 state at '{idx_path}': missing '{field}'.")

        bm25 = BM25Okapi.__new__(BM25Okapi)
        bm25.k1 = float(bm25_state["k1"])
        bm25.b = float(bm25_state["b"])
        bm25.epsilon = float(bm25_state["epsilon"])
        bm25.corpus_size = int(bm25_state["corpus_size"])
        bm25.avgdl = float(bm25_state["avgdl"])
        bm25.doc_freqs = bm25_state["doc_freqs"]
        bm25.idf = {str(k): float(v) for k, v in bm25_state["idf"].items()}
        bm25.doc_len = [int(x) for x in bm25_state["doc_len"]]
        bm25.average_idf = float(bm25_state["average_idf"])
        bm25.tokenizer = None

        self.bm25 = bm25
        self.doc_ids = [str(d) for d in doc_ids]
        self.metadata = metadata

    def search(self, query: str, top_k: int = 10) -> List[EvidencePassage]:
        """Search BM25 index for the given query."""
        if not self.bm25 or not self.doc_ids:
            return []

        query_tokens = tokenize(query)
        if not query_tokens:
            return []

        scores = self.bm25.get_scores(query_tokens)
        ranked_indices = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)[:top_k]

        results = []
        for idx in ranked_indices:
            score = float(scores[idx])
            if score <= 0.0:
                continue
            normalized_score = min(score / (score + 10.0), 1.0)
            doc_id = self.doc_ids[idx]
            passage = self.corpus_manager.to_evidence_passage(doc_id, score=round(normalized_score, 4))
            if passage:
                results.append(passage)

        return results


def migrate_legacy_bm25_pickle(
    pkl_path: str | Path,
    json_path: str | Path,
    corpus_manager: CorpusManager,
    trust_legacy: bool = False,
) -> None:
    """Explicit opt-in migration utility for trusted legacy BM25 pickle indexes.

    Never invoked automatically; requires trust_legacy=True.
    """
    if not trust_legacy:
        raise ValueError(
            "Refusing to deserialize legacy pickle file without explicit trust_legacy=True."
        )
    import pickle  # Local import strictly inside explicit opt-in migration helper

    src_path = Path(pkl_path)
    with open(src_path, "rb") as f:
        legacy = pickle.load(f)

    bm25_obj = legacy.get("bm25")
    doc_ids = legacy.get("doc_ids")
    if bm25_obj is None or not isinstance(doc_ids, list):
        raise ValueError(f"Invalid legacy BM25 pickle structure at '{src_path}'.")

    retriever = BM25Retriever.__new__(BM25Retriever)
    retriever.corpus_manager = corpus_manager
    retriever.index_path = Path(json_path)
    retriever.bm25 = bm25_obj
    retriever.doc_ids = doc_ids
    retriever.metadata = {}
    retriever.save_index(json_path)
