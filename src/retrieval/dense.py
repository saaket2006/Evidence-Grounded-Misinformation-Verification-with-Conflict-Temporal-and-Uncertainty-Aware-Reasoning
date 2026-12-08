"""Dense semantic retrieval engine using Sentence Transformers with safe loading."""

import threading
from pathlib import Path
from typing import Any, Dict, List, Optional
import torch
from sentence_transformers import SentenceTransformer

from src.pipeline.lifecycle import ModelLoadError, is_offline_mode, shared_model_cache
from src.pipeline.schema import EvidencePassage
from src.retrieval.base import BaseRetriever
from src.retrieval.corpus import CorpusManager
from src.retrieval.integrity import (
    atomic_write_with_temp,
    build_index_metadata,
    validate_index_metadata,
)


class DenseRetriever(BaseRetriever):
    """Dense retriever using bi-encoder sentence embeddings."""

    def __init__(
        self,
        corpus_manager: CorpusManager,
        model_name: str = "sentence-transformers/all-MiniLM-L6-v2",
        index_path: Optional[str | Path] = None,
        device: str = "auto",
        use_shared_cache: bool = True,
    ):
        self.corpus_manager = corpus_manager
        self.model_name = model_name
        self.index_path = Path(index_path) if index_path else None
        self.use_shared_cache = use_shared_cache
        self._model_lock = threading.RLock()

        if device == "auto":
            self.device = "cuda" if torch.cuda.is_available() else "cpu"
        else:
            self.device = device

        self.model: Optional[SentenceTransformer] = None
        self.doc_ids: List[str] = []
        self.embeddings: Optional[torch.Tensor] = None
        self.metadata: Dict[str, Any] = {}

        if self.index_path and self.index_path.exists():
            self.load_index(self.index_path)

    def _load_model(self) -> SentenceTransformer:
        """Load SentenceTransformer with offline-safe handling and clear errors."""
        offline = is_offline_mode() or Path(self.model_name).exists()
        if offline:
            try:
                return SentenceTransformer(self.model_name, device=self.device, local_files_only=True)
            except Exception as e:
                raise ModelLoadError(
                    f"Failed to load dense embedding model '{self.model_name}' in offline/local mode ({e}). "
                    f"Ensure the model is cached locally or unset HF_HUB_OFFLINE/TRANSFORMERS_OFFLINE."
                ) from e
        try:
            return SentenceTransformer(self.model_name, device=self.device)
        except Exception as online_err:
            try:
                return SentenceTransformer(self.model_name, device=self.device, local_files_only=True)
            except Exception as local_err:
                raise ModelLoadError(
                    f"Failed to load dense embedding model '{self.model_name}' "
                    f"(online error: {online_err}; local cache fallback error: {local_err})."
                ) from local_err

    def _ensure_model(self) -> SentenceTransformer:
        """Thread-safe lazy load of the sentence transformer model."""
        if self.model is not None:
            return self.model
        with self._model_lock:
            if self.model is not None:
                return self.model
            if self.use_shared_cache:
                self.model = shared_model_cache.get_or_load(
                    "dense",
                    self.model_name,
                    self.device,
                    self._load_model,
                )
            else:
                self.model = self._load_model()
        return self.model

    def build_index(self, batch_size: int = 32) -> None:
        """Encode all documents in the corpus and build dense tensor index."""
        model = self._ensure_model()
        self.doc_ids = []
        texts = []

        for doc in self.corpus_manager.documents:
            text = f"{doc.get('title', '')}: {doc.get('text', '')}"
            texts.append(text)
            self.doc_ids.append(doc["id"])

        if texts:
            with shared_model_cache.get_inference_lock(self.device), torch.no_grad():
                embeds = model.encode(
                    texts,
                    convert_to_tensor=True,
                    batch_size=batch_size,
                    show_progress_bar=False,
                    normalize_embeddings=True,
                )
                self.embeddings = embeds.to(self.device)
                self.metadata = build_index_metadata(
                    index_type="dense",
                    corpus_sha256=self.corpus_manager.compute_sha256(),
                    num_documents=len(self.doc_ids),
                    model_name=self.model_name,
                    embedding_dim=int(self.embeddings.shape[1]),
                    config={"normalized": True, "dtype": str(self.embeddings.dtype)},
                )

    def save_index(self, path: Optional[str | Path] = None) -> None:
        """Atomically save embeddings, doc_ids, and integrity metadata to disk."""
        target_path = Path(path) if path else self.index_path
        if not target_path:
            raise ValueError("No path specified to save dense index.")
        if self.embeddings is None:
            raise ValueError("Cannot save dense index before building embeddings.")
        if self.embeddings.ndim != 2 or self.embeddings.shape[0] != len(self.doc_ids):
            raise ValueError(
                f"Invalid dense embeddings shape {tuple(self.embeddings.shape)} for {len(self.doc_ids)} doc_ids."
            )

        metadata = build_index_metadata(
            index_type="dense",
            corpus_sha256=self.corpus_manager.compute_sha256(),
            num_documents=len(self.doc_ids),
            model_name=self.model_name,
            embedding_dim=int(self.embeddings.shape[1]),
            config={"normalized": True, "dtype": str(self.embeddings.dtype)},
        )
        self.metadata = metadata

        payload = {
            "embeddings": self.embeddings.detach().cpu(),
            "doc_ids": self.doc_ids,
            "model_name": self.model_name,
            "metadata": metadata,
        }
        atomic_write_with_temp(target_path, lambda tmp: torch.save(payload, tmp))

    def load_index(self, path: str | Path) -> None:
        """Safely load embeddings using weights_only=True and validate metadata & tensor shape."""
        idx_path = Path(path)
        try:
            data = torch.load(idx_path, map_location=self.device, weights_only=True)
        except Exception as e:
            raise ValueError(
                f"Failed to safely load dense index '{idx_path}' with weights_only=True ({e}). "
                f"Rebuild the index using 'python scripts/build_index.py'."
            ) from e

        if not isinstance(data, dict):
            raise ValueError(f"Malformed dense index at '{idx_path}': expected dict payload.")

        corpus_sha = self.corpus_manager.compute_sha256()
        expected_docs = len(self.corpus_manager) if len(self.corpus_manager) > 0 else None
        metadata = validate_index_metadata(
            data.get("metadata"),
            expected_type="dense",
            corpus_sha256=corpus_sha,
            expected_num_documents=expected_docs,
            expected_model_name=self.model_name,
            index_path=idx_path,
        )

        embeddings = data.get("embeddings")
        doc_ids = data.get("doc_ids")
        if not isinstance(embeddings, torch.Tensor) or not isinstance(doc_ids, list):
            raise ValueError(f"Malformed dense index tensors/doc_ids at '{idx_path}'.")
        if embeddings.ndim != 2:
            raise ValueError(
                f"Invalid dense embedding dimensions at '{idx_path}': expected 2D tensor, got {embeddings.ndim}D."
            )
        if not embeddings.is_floating_point():
            raise ValueError(
                f"Invalid dense embedding dtype at '{idx_path}': expected floating-point, got {embeddings.dtype}."
            )
        if not torch.isfinite(embeddings).all():
            raise ValueError(f"Dense embeddings at '{idx_path}' contain NaN or Inf values.")

        expected_dim = metadata.get("embedding_dim")
        if not isinstance(expected_dim, int) or expected_dim <= 0:
            raise ValueError(f"Invalid 'embedding_dim' in dense metadata at '{idx_path}': {expected_dim!r}.")
        if embeddings.shape[0] != len(doc_ids) or embeddings.shape[0] != metadata["num_documents"]:
            raise ValueError(
                f"Dense embedding row count ({embeddings.shape[0]}) does not match doc_ids ({len(doc_ids)}) "
                f"or metadata num_documents ({metadata['num_documents']})."
            )
        if embeddings.shape[1] != expected_dim:
            raise ValueError(
                f"Dense embedding dimension mismatch at '{idx_path}': tensor has {embeddings.shape[1]}, "
                f"metadata specifies {expected_dim}."
            )

        self.embeddings = embeddings.to(self.device)
        self.doc_ids = [str(d) for d in doc_ids]
        self.model_name = data.get("model_name", self.model_name)
        self.metadata = metadata

    def search(self, query: str, top_k: int = 10) -> List[EvidencePassage]:
        """Search dense embeddings using cosine similarity."""
        if self.embeddings is None or not self.doc_ids:
            return []

        model = self._ensure_model()
        with shared_model_cache.get_inference_lock(self.device), torch.no_grad():
            query_emb = model.encode(query, convert_to_tensor=True, normalize_embeddings=True).to(self.device)
            scores = torch.mv(self.embeddings, query_emb)
            top_k_actual = min(top_k, len(self.doc_ids))
            top_scores, top_indices = torch.topk(scores, k=top_k_actual)

        results = []
        for score, idx in zip(top_scores.tolist(), top_indices.tolist()):
            doc_id = self.doc_ids[idx]
            norm_score = max(0.0, min(1.0, (score + 1.0) / 2.0))
            passage = self.corpus_manager.to_evidence_passage(doc_id, score=norm_score)
            if passage:
                results.append(passage)

        return results
