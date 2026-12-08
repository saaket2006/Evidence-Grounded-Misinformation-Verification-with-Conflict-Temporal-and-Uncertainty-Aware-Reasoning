"""Claim-Evidence NLI classifier using pretrained transformer models."""

import logging
from pathlib import Path
import threading
from typing import Any, Dict, List, Optional, Tuple
import torch
import torch.nn.functional as F
from transformers import AutoModelForSequenceClassification, AutoTokenizer

from src.nli.base import BaseNLIClassifier
from src.pipeline.lifecycle import ModelLoadError, is_offline_mode, shared_model_cache
from src.pipeline.schema import EvidencePassage, NLILabel

logger = logging.getLogger(__name__)


class TransformerNLIClassifier(BaseNLIClassifier):
    """NLI classifier using pretrained BERT/RoBERTa/DeBERTa models."""

    def __init__(
        self,
        model_name: str = "typeform/distilbert-base-uncased-mnli",
        device: str = "auto",
        batch_size: int = 16,
        max_length: int = 256,
        use_shared_cache: bool = True,
    ):
        self.model_name = model_name
        self.batch_size = batch_size
        self.max_length = max_length
        self.use_shared_cache = use_shared_cache
        self._model_lock = threading.RLock()
        if device == "auto":
            self.device = "cuda" if torch.cuda.is_available() else "cpu"
        else:
            self.device = device

        self.tokenizer = None
        self.model = None
        self._label_index_map: Dict[int, NLILabel] = {}

    def _infer_label_mapping(self, model: Any) -> Dict[int, NLILabel]:
        """Infer canonical NLILabel mapping from a loaded model's configuration."""
        if model is None or not hasattr(model, "config"):
            raise ValueError(f"Cannot configure label mapping: model is not loaded for '{self.model_name}'")

        id2label = getattr(model.config, "id2label", None) or {}
        if not id2label and hasattr(model.config, "label2id") and model.config.label2id:
            id2label = {v: k for k, v in model.config.label2id.items()}

        label_index_map: Dict[int, NLILabel] = {}

        for idx, label_name in id2label.items():
            try:
                idx_int = int(idx)
            except (ValueError, TypeError):
                continue
            label_str = str(label_name).upper()
            if "ENTAIL" in label_str or "SUPPORT" in label_str:
                label_index_map[idx_int] = NLILabel.SUPPORT
            elif "CONTRADICT" in label_str or "REFUT" in label_str:
                label_index_map[idx_int] = NLILabel.CONTRADICT
            elif "NEUTRAL" in label_str:
                label_index_map[idx_int] = NLILabel.NEUTRAL

        # Verify that all 3 canonical classes are present and distinct
        mapped_classes = set(label_index_map.values())
        expected_classes = {NLILabel.SUPPORT, NLILabel.CONTRADICT, NLILabel.NEUTRAL}
        if mapped_classes != expected_classes or len(label_index_map) != 3:
            raise ValueError(
                f"Invalid or unsupported label configuration for model '{self.model_name}'. "
                f"Expected mappings for {expected_classes}, got {label_index_map} from id2label: {id2label}"
            )
        return label_index_map

    def _setup_label_mapping(self) -> None:
        """Infer canonical NLILabel mapping from model configuration."""
        self._label_index_map = self._infer_label_mapping(self.model)

    def _load_model_bundle(self) -> Tuple[Any, Any, Dict[int, NLILabel]]:
        """Atomically load tokenizer, model, and validated label mapping."""
        logger.info(f"Loading NLI model '{self.model_name}' on device '{self.device}'...")
        offline = is_offline_mode() or Path(self.model_name).exists()

        def _load(local_only: bool) -> Tuple[Any, Any, Dict[int, NLILabel]]:
            tokenizer = AutoTokenizer.from_pretrained(self.model_name, local_files_only=local_only)
            model = AutoModelForSequenceClassification.from_pretrained(self.model_name, local_files_only=local_only)
            model.to(self.device)
            model.eval()
            label_map = self._infer_label_mapping(model)
            return tokenizer, model, label_map

        if offline:
            try:
                return _load(local_only=True)
            except ValueError:
                raise
            except Exception as e:
                raise ModelLoadError(
                    f"Failed to load NLI model '{self.model_name}' in offline/local mode ({e}). "
                    f"Ensure the model is cached locally or unset HF_HUB_OFFLINE/TRANSFORMERS_OFFLINE."
                ) from e

        try:
            return _load(local_only=False)
        except ValueError:
            raise
        except Exception as online_err:
            try:
                return _load(local_only=True)
            except ValueError:
                raise
            except Exception as local_err:
                raise ModelLoadError(
                    f"Failed to load NLI model '{self.model_name}' "
                    f"(online error: {online_err}; local cache fallback error: {local_err})."
                ) from local_err

    def _ensure_model(self) -> None:
        """Thread-safe lazy load of tokenizer, model, and label index mapping."""
        if self.model is not None and self.tokenizer is not None and self._label_index_map:
            return
        with self._model_lock:
            if self.model is not None and self.tokenizer is not None:
                if not self._label_index_map:
                    self._setup_label_mapping()
                return
            if self.use_shared_cache:
                tokenizer, model, label_map = shared_model_cache.get_or_load(
                    "nli",
                    self.model_name,
                    self.device,
                    self._load_model_bundle,
                )
            else:
                tokenizer, model, label_map = self._load_model_bundle()

            # Assign atomically only after full bundle initialization succeeds
            self.tokenizer = tokenizer
            self.model = model
            self._label_index_map = dict(label_map)

    def classify_pairs(
        self,
        pairs: List[Tuple[str, str]],
    ) -> List[dict]:
        """Classify pairs into NLI distributions.

        Args:
            pairs: List of (claim, evidence_text) tuples, consistent with BaseNLIClassifier.
                   Under standard NLI semantics, evidence_text is tokenized as Premise
                   (Sequence A) and claim is tokenized as Hypothesis (Sequence B).
        """
        if not pairs:
            return []

        self._ensure_model()
        results = []

        for i in range(0, len(pairs), self.batch_size):
            batch_pairs = pairs[i : i + self.batch_size]
            premises = [p[1] for p in batch_pairs]  # evidence passage is premise (Sequence A)
            hypotheses = [p[0] for p in batch_pairs]  # claim is hypothesis (Sequence B)

            inputs = self.tokenizer(
                premises,
                hypotheses,
                padding=True,
                truncation=True,
                max_length=self.max_length,
                return_tensors="pt",
            )
            if hasattr(inputs, "to"):
                inputs = inputs.to(self.device)
            elif isinstance(inputs, dict):
                inputs = {k: v.to(self.device) if hasattr(v, "to") else v for k, v in inputs.items()}

            with shared_model_cache.get_inference_lock(self.device), torch.no_grad():
                outputs = self.model(**inputs)
                probs = F.softmax(outputs.logits, dim=-1).cpu()

            for prob_tensor in probs:
                prob_map = {
                    NLILabel.SUPPORT.value: 0.0,
                    NLILabel.CONTRADICT.value: 0.0,
                    NLILabel.NEUTRAL.value: 0.0,
                }
                for idx, val in enumerate(prob_tensor.tolist()):
                    canonical_label = self._label_index_map.get(idx)
                    if canonical_label is not None:
                        prob_map[canonical_label.value] = float(val)

                # Normalize probabilities to sum to 1.0 (with 4 decimal places)
                s = sum(prob_map.values())
                if s > 0:
                    prob_map = {k: round(v / s, 4) for k, v in prob_map.items()}

                # Determine argmax label
                best_label_str = max(prob_map, key=prob_map.get)
                best_label = NLILabel(best_label_str)
                best_score = prob_map[best_label_str]

                results.append({
                    "label": best_label,
                    "score": best_score,
                    "probs": prob_map,
                })

        return results

    def evaluate_passages(
        self,
        claim: str,
        passages: List[EvidencePassage],
    ) -> List[EvidencePassage]:
        """Classify each evidence passage relative to the claim."""
        if not passages:
            return passages

        pairs = [(claim, p.text) for p in passages]
        classifications = self.classify_pairs(pairs)

        for p, res in zip(passages, classifications):
            p.nli_label = res["label"]
            p.nli_score = res["score"]
            p.nli_probs = res["probs"]

        return passages

    def classify_premise_hypothesis(
        self,
        premise: str,
        hypothesis: str,
    ) -> dict:
        """Classify an explicit premise-hypothesis pair into an NLI distribution.

        Args:
            premise: Grounding evidence statement (Sequence A).
            hypothesis: Asserted claim proposition to test (Sequence B).
        """
        results = self.classify_pairs([(hypothesis, premise)])
        return results[0]

