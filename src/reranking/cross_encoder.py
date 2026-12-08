"""Cross-encoder re-ranking engine for candidate evidence passages."""

import logging
from pathlib import Path
import re
import threading
from typing import Dict, List, Optional, Tuple
import numpy as np
import torch
from sentence_transformers import CrossEncoder

from src.pipeline.lifecycle import ModelLoadError, is_offline_mode, shared_model_cache
from src.pipeline.schema import EvidencePassage
from src.reranking.base import BaseReranker

logger = logging.getLogger(__name__)


def sigmoid(x: float) -> float:
    """Compute numerical sigmoid."""
    return float(1.0 / (1.0 + np.exp(-x)))


def _tokenize_for_budget(text: str) -> set[str]:
    return set(re.findall(r"\b\w+\b", (text or "").lower()))


def apply_passage_budget(
    query: str,
    passages: List[EvidencePassage],
    max_passages: Optional[int] = None,
) -> List[EvidencePassage]:
    """Deterministically cap passages sent to CrossEncoder while preserving document coverage.

    Groups passages by parent doc_id in retrieval order, prioritizes passages with higher
    query-token overlap within each document (breaking ties by original sentence order),
    selects round-robin across documents up to max_passages, and restores original order.
    """
    if not passages or max_passages is None or max_passages <= 0 or len(passages) <= max_passages:
        return passages

    query_tokens = _tokenize_for_budget(query)
    doc_order: List[str] = []
    doc_buckets: Dict[str, List[Tuple[int, int, EvidencePassage]]] = {}

    for orig_idx, p in enumerate(passages):
        doc_id = p.doc_id or str(p.id).split("#")[0]
        if doc_id not in doc_buckets:
            doc_buckets[doc_id] = []
            doc_order.append(doc_id)
        p_tokens = _tokenize_for_budget(p.text)
        overlap = len(query_tokens & p_tokens) if query_tokens else 0
        # Sort key: higher overlap first, then earlier sentence index
        doc_buckets[doc_id].append((-overlap, orig_idx, p))

    for doc_id in doc_order:
        doc_buckets[doc_id].sort(key=lambda item: (item[0], item[1]))

    selected_with_idx: List[Tuple[int, EvidencePassage]] = []
    round_idx = 0
    while len(selected_with_idx) < max_passages:
        added_in_round = False
        for doc_id in doc_order:
            bucket = doc_buckets[doc_id]
            if round_idx < len(bucket):
                _, orig_idx, passage = bucket[round_idx]
                selected_with_idx.append((orig_idx, passage))
                added_in_round = True
                if len(selected_with_idx) >= max_passages:
                    break
        if not added_in_round:
            break
        round_idx += 1

    # Preserve original (doc_rank, sentence_order) determinism
    selected_with_idx.sort(key=lambda item: item[0])
    return [p for _, p in selected_with_idx]


class CrossEncoderReranker(BaseReranker):
    """Re-ranks candidate passages using a cross-encoder model."""

    def __init__(
        self,
        model_name: str = "cross-encoder/ms-marco-MiniLM-L-6-v2",
        device: str = "auto",
        use_shared_cache: bool = True,
        max_passages: Optional[int] = None,
    ):
        self.model_name = model_name
        self.use_shared_cache = use_shared_cache
        self.max_passages = max_passages
        self._model_lock = threading.RLock()
        if device == "auto":
            self.device = "cuda" if torch.cuda.is_available() else "cpu"
        else:
            self.device = device
        self.model: Optional[CrossEncoder] = None

    def _load_model(self) -> CrossEncoder:
        """Load CrossEncoder with offline-safe handling and actionable errors."""
        logger.info(f"Loading CrossEncoder re-ranking model: {self.model_name} on {self.device}")
        offline = is_offline_mode() or Path(self.model_name).exists()
        if offline:
            try:
                return CrossEncoder(self.model_name, device=self.device, local_files_only=True)
            except Exception as e:
                raise ModelLoadError(
                    f"Failed to load CrossEncoder model '{self.model_name}' in offline/local mode ({e}). "
                    f"Ensure the model is cached locally or unset HF_HUB_OFFLINE/TRANSFORMERS_OFFLINE."
                ) from e
        try:
            return CrossEncoder(self.model_name, device=self.device)
        except Exception as online_err:
            try:
                return CrossEncoder(self.model_name, device=self.device, local_files_only=True)
            except Exception as local_err:
                raise ModelLoadError(
                    f"Failed to load CrossEncoder model '{self.model_name}' "
                    f"(online error: {online_err}; local cache fallback error: {local_err})."
                ) from local_err

    def _ensure_model(self) -> CrossEncoder:
        if self.model is not None:
            return self.model
        with self._model_lock:
            if self.model is not None:
                return self.model
            if self.use_shared_cache:
                self.model = shared_model_cache.get_or_load(
                    "cross_encoder",
                    self.model_name,
                    self.device,
                    self._load_model,
                )
            else:
                self.model = self._load_model()
        return self.model

    def rerank(self, query: str, passages: List[EvidencePassage], top_k: int = 5) -> List[EvidencePassage]:
        if not passages:
            return []

        budgeted_passages = apply_passage_budget(query, passages, max_passages=self.max_passages)

        try:
            model = self._ensure_model()
            pairs = [[query, p.text] for p in budgeted_passages]
            with shared_model_cache.get_inference_lock(self.device):
                raw_scores = model.predict(pairs, show_progress_bar=False)

            # Assign sigmoid-normalized relevance scores
            for p, score in zip(budgeted_passages, raw_scores):
                # Sigmoid maps logit to [0, 1]
                p.relevance_score = round(sigmoid(float(score)), 4)

            # Sort descending by relevance score
            sorted_passages = sorted(budgeted_passages, key=lambda p: p.relevance_score, reverse=True)
            return sorted_passages[:top_k]
        except Exception as e:
            logger.warning(f"CrossEncoder re-ranking encountered error ({e}). Falling back to retrieval scores.")
            sorted_passages = sorted(budgeted_passages, key=lambda p: p.retrieval_score, reverse=True)
            return sorted_passages[:top_k]
