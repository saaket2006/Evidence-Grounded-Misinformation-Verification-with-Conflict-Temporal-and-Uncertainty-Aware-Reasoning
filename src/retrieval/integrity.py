"""Corpus hashing, index metadata validation, and atomic persistence helpers."""

import hashlib
import json
import os
from pathlib import Path
from typing import Any, Callable, Dict, Optional

INDEX_FORMAT_VERSION = "2.0"


def compute_file_sha256(path: str | Path) -> str:
    """Compute SHA-256 hex digest for a file."""
    file_path = Path(path)
    if not file_path.exists():
        raise FileNotFoundError(f"Cannot compute SHA-256: file not found at '{file_path}'.")
    digest = hashlib.sha256()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def build_index_metadata(
    index_type: str,
    corpus_sha256: Optional[str],
    num_documents: int,
    model_name: Optional[str] = None,
    embedding_dim: Optional[int] = None,
    config: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Construct standardized index metadata dictionary."""
    meta: Dict[str, Any] = {
        "format_version": INDEX_FORMAT_VERSION,
        "index_type": index_type,
        "corpus_sha256": corpus_sha256,
        "num_documents": int(num_documents),
        "config": config or {},
    }
    if model_name is not None:
        meta["model_name"] = model_name
    if embedding_dim is not None:
        meta["embedding_dim"] = int(embedding_dim)
    return meta


def validate_index_metadata(
    metadata: Any,
    expected_type: str,
    corpus_sha256: Optional[str],
    expected_num_documents: Optional[int] = None,
    expected_model_name: Optional[str] = None,
    index_path: Optional[str | Path] = None,
) -> Dict[str, Any]:
    """Validate index metadata against format version, index type, and source corpus SHA-256."""
    loc = f" at '{index_path}'" if index_path else ""
    if not isinstance(metadata, dict):
        raise ValueError(
            f"Missing or malformed index metadata{loc}. Rebuild the index using 'python scripts/build_index.py'."
        )

    version = metadata.get("format_version")
    if version != INDEX_FORMAT_VERSION:
        raise ValueError(
            f"Incompatible index format version '{version}'{loc} (expected '{INDEX_FORMAT_VERSION}'). "
            f"Rebuild the index using 'python scripts/build_index.py'."
        )

    idx_type = metadata.get("index_type")
    if idx_type != expected_type:
        raise ValueError(
            f"Index type mismatch{loc}: expected '{expected_type}', got '{idx_type}'."
        )

    stored_hash = metadata.get("corpus_sha256")
    if corpus_sha256 is not None:
        if not stored_hash:
            raise ValueError(
                f"Index metadata{loc} is missing 'corpus_sha256'. Rebuild using 'python scripts/build_index.py'."
            )
        if stored_hash != corpus_sha256:
            raise ValueError(
                f"Corpus SHA-256 mismatch{loc}: index is stale relative to source corpus "
                f"(stored={stored_hash[:12]}..., current={corpus_sha256[:12]}...). "
                f"Rebuild the index using 'python scripts/build_index.py'."
            )

    num_docs = metadata.get("num_documents")
    if not isinstance(num_docs, int) or num_docs < 0:
        raise ValueError(f"Invalid 'num_documents' in index metadata{loc}: {num_docs!r}.")
    if expected_num_documents is not None and num_docs != expected_num_documents:
        raise ValueError(
            f"Document count mismatch{loc}: index has {num_docs}, corpus has {expected_num_documents}. "
            f"Rebuild the index using 'python scripts/build_index.py'."
        )

    if expected_model_name is not None:
        stored_model = metadata.get("model_name")
        if stored_model and stored_model != expected_model_name:
            raise ValueError(
                f"Embedding model mismatch{loc}: index was built with '{stored_model}', "
                f"expected '{expected_model_name}'."
            )

    return metadata


def atomic_write_with_temp(target_path: Path, writer_fn: Callable[[Path], None]) -> None:
    """Write via a sibling temporary file and atomically replace target_path."""
    target_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = target_path.with_name(f".{target_path.name}.{os.getpid()}.tmp")
    try:
        writer_fn(tmp_path)
        os.replace(tmp_path, target_path)
    finally:
        if tmp_path.exists():
            tmp_path.unlink(missing_ok=True)


def write_json_atomic(target_path: Path, payload: Dict[str, Any]) -> None:
    """Atomically write JSON payload to disk."""
    def _write(tmp: Path) -> None:
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False)

    atomic_write_with_temp(target_path, _write)
