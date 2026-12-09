"""Provenance metadata builder for reproducible evaluation and profiling scripts."""

from datetime import datetime, timezone
import hashlib
from pathlib import Path
import platform
import subprocess
from typing import Any, Dict, List, Optional

import sentence_transformers
import torch
import transformers

METRIC_DEFINITIONS_VERSION = "1.1"


def sha256_file(path: Optional[Path]) -> Optional[str]:
    if path is None or not path.exists() or not path.is_file():
        return None
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def get_git_commit() -> Optional[str]:
    try:
        res = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
        if res.returncode == 0 and res.stdout.strip():
            return res.stdout.strip()
    except Exception:
        pass
    return None


def build_provenance_record(
    *,
    experiment_id: str,
    profile: str,
    config: Dict[str, Any],
    datasets: Dict[str, str],
    script_path: str,
    scope: str = "research_evaluation",
) -> Dict[str, Any]:
    """Construct a structured provenance dictionary for evaluation outputs."""
    ret = config.get("retrieval", {})
    corpus_path = Path(ret["corpus_path"]) if ret.get("corpus_path") else None
    bm25_path = Path(ret["bm25_index_path"]) if ret.get("bm25_index_path") else None
    dense_path = Path(ret["dense_index_path"]) if ret.get("dense_index_path") else None

    return {
        "experiment_id": experiment_id,
        "scope": scope,
        "profile": profile,
        "datasets": datasets,
        "corpus_path": ret.get("corpus_path"),
        "corpus_sha256": sha256_file(corpus_path),
        "bm25_index_path": ret.get("bm25_index_path"),
        "bm25_index_sha256": sha256_file(bm25_path),
        "dense_index_path": ret.get("dense_index_path"),
        "dense_index_sha256": sha256_file(dense_path),
        "models": {
            "dense_model_name": ret.get("dense_model_name"),
            "reranker_model_name": config.get("reranking", {}).get("model_name"),
            "nli_model_name": config.get("nli", {}).get("model_name"),
        },
        "seed": config.get("seed"),
        "metric_definitions_version": METRIC_DEFINITIONS_VERSION,
        "evaluated_utc": datetime.now(timezone.utc).isoformat(),
        "script": script_path,
        "git_commit": get_git_commit(),
        "environment": {
            "os": platform.platform(),
            "python": platform.python_version(),
            "cuda_available": torch.cuda.is_available(),
            "torch": torch.__version__,
            "transformers": transformers.__version__,
            "sentence_transformers": sentence_transformers.__version__,
        },
    }
