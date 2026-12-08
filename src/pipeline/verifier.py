"""End-to-end evidence-grounded misinformation verification pipeline."""

import copy
from pathlib import Path
import threading
from typing import Any, Dict, List, Optional, Union
import torch

from src.aggregation.aggregator import EvidenceAggregator
from src.claim_processing.decomposer import RuleBasedClaimDecomposer
from src.conflict.detector import ConflictDetector
from src.decision.decider import VerificationDecider
from src.nli.classifier import TransformerNLIClassifier
from src.pipeline.schema import EvidencePassage, SubClaim, Verdict, VerificationResult
from src.reasoning.engine import get_reasoning_engine
from src.reranking.cross_encoder import CrossEncoderReranker
from src.retrieval.bm25 import BM25Retriever
from src.retrieval.corpus import CorpusManager
from src.retrieval.dense import DenseRetriever
from src.retrieval.hybrid import HybridRetriever
from src.retrieval.segmenter import EvidenceSegmenter
from src.temporal.analyzer import TemporalAnalyzer
from src.uncertainty.estimator import UncertaintyEstimator
from src.utils.config import ConfigurationError, load_config, validate_config_schema
from src.utils.logging import log_stage, logger

DEFAULT_MAX_CLAIM_LENGTH = 2000


class ClaimValidationError(ValueError):
    """Raised when a submitted claim fails input validation."""


def validate_claim(claim: Any, max_length: int = DEFAULT_MAX_CLAIM_LENGTH) -> str:
    """Validate and normalize a claim string before pipeline execution."""
    if not isinstance(claim, str):
        raise ClaimValidationError("Claim must be a string.")
    cleaned = claim.strip()
    if not cleaned:
        raise ClaimValidationError("Claim must not be empty or whitespace-only.")
    if len(cleaned) > max_length:
        raise ClaimValidationError(
            f"Claim exceeds maximum length of {max_length} characters (got {len(cleaned)})."
        )
    return cleaned


class MisinformationVerifier:
    """Core evidence-grounded misinformation verification system."""

    def __init__(
        self,
        config: Optional[Union[Dict[str, Any], str, Path]] = None,
        config_path: str = "default",
        max_claim_length: int = DEFAULT_MAX_CLAIM_LENGTH,
    ):
        if isinstance(config, (str, Path)):
            self.config = copy.deepcopy(load_config(config))
        elif isinstance(config, dict):
            self.config = copy.deepcopy(validate_config_schema(config))
        elif config is None:
            self.config = copy.deepcopy(load_config(config_path))
        else:
            raise ConfigurationError("Verifier 'config' must be a dict, config name, or Path.")
        self._warmup_lock = threading.RLock()

        # 1. Claim processing
        claim_cfg = self.config.get("claim_processing", {})
        self.max_claim_length = int(claim_cfg.get("max_claim_length", max_claim_length))
        self.enable_decomposition = claim_cfg.get("enable_decomposition", True)
        self.decomposer = RuleBasedClaimDecomposer(
            min_tokens_for_split=claim_cfg.get("min_tokens_for_split", 8)
        )

        # 2. Retrieval setup
        ret_cfg = self.config.get("retrieval", {})
        self.use_retrieval = ret_cfg.get("enabled", True)
        corpus_path = Path(ret_cfg.get("corpus_path", "data/processed/corpus.jsonl"))
        self.corpus_manager = CorpusManager(corpus_path) if corpus_path.exists() else None

        self.retrieval_mode = ret_cfg.get("retrieval_mode", "hybrid")
        self.top_k_candidates = ret_cfg.get("top_k_candidates", 20)
        device = ret_cfg.get("device", "auto")

        if self.use_retrieval and self.corpus_manager:
            bm25_raw = ret_cfg.get("bm25_index_path")
            bm25_path = Path(bm25_raw) if bm25_raw else None
            dense_raw = ret_cfg.get("dense_index_path")
            dense_path = Path(dense_raw) if dense_raw else None
            dense_model = ret_cfg.get("dense_model_name", "sentence-transformers/all-MiniLM-L6-v2")

            self.bm25 = BM25Retriever(self.corpus_manager, index_path=bm25_path if (bm25_path and bm25_path.exists()) else None)
            self.dense = DenseRetriever(
                self.corpus_manager,
                model_name=dense_model,
                index_path=dense_path if (dense_path and dense_path.exists()) else None,
                device=device,
            )
            self.hybrid = HybridRetriever(
                self.bm25,
                self.dense,
                weight_bm25=ret_cfg.get("hybrid_weight_bm25", 0.5),
                weight_dense=ret_cfg.get("hybrid_weight_dense", 0.5),
            )
        else:
            self.bm25 = None
            self.dense = None
            self.hybrid = None

        # 2.5 Evidence Granularity Segmenter
        gran_cfg = self.config.get("evidence_granularity", {})
        self.evidence_segmenter = EvidenceSegmenter(
            enabled=gran_cfg.get("enabled", True),
            unit=gran_cfg.get("unit", "sentence"),
            max_sentences_per_passage=gran_cfg.get("max_sentences_per_passage", 1),
            max_characters=gran_cfg.get("max_characters", 400),
            min_characters=gran_cfg.get("min_characters", 15),
            overlap_sentences=gran_cfg.get("overlap_sentences", 0),
        )

        # 3. Re-ranking
        rerank_cfg = self.config.get("reranking", {})
        self.use_reranking = rerank_cfg.get("enabled", True)
        self.top_k_evidence = rerank_cfg.get("top_k", 5)
        if self.use_reranking:
            self.reranker = CrossEncoderReranker(
                model_name=rerank_cfg.get("model_name", "cross-encoder/ms-marco-MiniLM-L-6-v2"),
                device=rerank_cfg.get("device", "auto"),
                max_passages=rerank_cfg.get("max_passages_for_rerank"),
            )
        else:
            self.reranker = None

        # 4. NLI
        nli_cfg = self.config.get("nli", {})
        self.nli_classifier = TransformerNLIClassifier(
            model_name=nli_cfg.get("model_name", "typeform/distilbert-base-uncased-mnli"),
            device=nli_cfg.get("device", "auto"),
            batch_size=nli_cfg.get("batch_size", 16),
            max_length=nli_cfg.get("max_length", 256),
        )

        # 5. Temporal
        temp_cfg = self.config.get("temporal", {})
        self.use_temporal = temp_cfg.get("enabled", True)
        self.temporal_analyzer = TemporalAnalyzer(
            outdated_penalty=temp_cfg.get("outdated_penalty", 0.3),
            mismatch_penalty=temp_cfg.get("future_mismatch_penalty", 0.5),
        )

        # 6. Conflict
        conf_cfg = self.config.get("conflict", {})
        thresh_cfg = self.config.get("thresholds", {})
        self.use_conflict = conf_cfg.get("enabled", True)
        self.conflict_detector = ConflictDetector(
            balance_threshold=conf_cfg.get("balance_threshold", thresh_cfg.get("contradiction_ratio", 0.3))
        )

        # 7. Aggregator
        agg_cfg = self.config.get("aggregation", {})
        self.aggregator = EvidenceAggregator(
            temperature=agg_cfg.get("relevance_temperature", 1.0),
            pooling_mode=agg_cfg.get("pooling_mode", "document_aware"),
        )

        # 8. Uncertainty
        unc_cfg = self.config.get("uncertainty", {})
        self.use_uncertainty = unc_cfg.get("enabled", True)
        self.uncertainty_estimator = UncertaintyEstimator(
            entropy_weight=unc_cfg.get("entropy_weight", 0.35),
            conflict_weight=unc_cfg.get("conflict_weight", 0.35),
            retrieval_deficit_weight=unc_cfg.get("retrieval_deficit_weight", 0.20),
            temporal_penalty_weight=unc_cfg.get("temporal_penalty_weight", 0.10),
            min_evidence_count=self.config.get("thresholds", {}).get("min_evidence_count", 1),
        )

        # 9. Decider & Abstention
        self.decider = VerificationDecider(
            support_threshold=thresh_cfg.get("support_threshold", thresh_cfg.get("confidence", 0.55)),
            contradict_threshold=thresh_cfg.get("contradict_threshold", thresh_cfg.get("confidence", 0.55)),
            max_uncertainty_threshold=thresh_cfg.get("max_uncertainty_threshold", thresh_cfg.get("abstention_uncertainty", 0.60)),
            min_relevance_score=thresh_cfg.get("min_relevance_score", 0.10),
            enable_abstention=self.config.get("experiments", {}).get("use_abstention", self.use_uncertainty),
        )

        # 10. Reasoning engine advisor
        self.reasoning_engine = get_reasoning_engine(self.config)

    def warm_up(self) -> None:
        """Eagerly initialize lazy ML models in a thread-safe manner."""
        with self._warmup_lock:
            if self.use_retrieval and self.dense is not None and self.retrieval_mode in ("dense", "hybrid"):
                self.dense._ensure_model()
            if self.use_reranking and self.reranker is not None:
                self.reranker._ensure_model()
            if self.nli_classifier is not None:
                self.nli_classifier._ensure_model()

    def close(self) -> None:
        """Release per-instance references during lifecycle shutdown."""
        # Shared models in ThreadSafeModelCache are managed separately via reset_model_cache().
        pass

    def _retrieve_candidates(self, query: str) -> List[EvidencePassage]:
        """Retrieve candidate passages using the active retrieval strategy."""
        if not self.use_retrieval or not self.corpus_manager:
            return []

        if self.retrieval_mode == "bm25" and self.bm25:
            return self.bm25.search(query, top_k=self.top_k_candidates)
        elif self.retrieval_mode == "dense" and self.dense:
            return self.dense.search(query, top_k=self.top_k_candidates)
        elif self.hybrid:
            return self.hybrid.search(query, top_k=self.top_k_candidates)
        return []

    def _retrieve_candidates_multi(self, queries: List[str]) -> List[EvidencePassage]:
        """Retrieve and merge candidates across one or more queries, keeping max score per doc."""
        if len(queries) <= 1:
            return self._retrieve_candidates(queries[0]) if queries else []

        best_by_id: Dict[str, EvidencePassage] = {}
        for q in queries:
            for passage in self._retrieve_candidates(q):
                existing = best_by_id.get(passage.id)
                if existing is None or passage.retrieval_score > existing.retrieval_score:
                    best_by_id[passage.id] = passage

        merged = sorted(best_by_id.values(), key=lambda p: p.retrieval_score, reverse=True)
        return merged[: self.top_k_candidates]

    def verify_single_proposition(
        self,
        claim_text: str,
        extra_retrieval_queries: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """Execute verification pipeline on a single atomic claim proposition."""
        log_stage("CLAIM", claim_text)

        # Stage 1: Retrieval
        log_stage("RETRIEVAL", f"Retrieving candidates (mode={self.retrieval_mode})")
        queries = [claim_text]
        if extra_retrieval_queries:
            for eq in extra_retrieval_queries:
                if eq and eq not in queries:
                    queries.append(eq)
        candidates = self._retrieve_candidates_multi(queries)
        log_stage("RETRIEVAL", f"Retrieved {len(candidates)} candidate passage(s)")

        # Stage 1.5: Evidence Granularity Segmentation
        segmenter = getattr(self, "evidence_segmenter", None)
        if segmenter and segmenter.enabled:
            log_stage("GRANULARITY", f"Segmenting candidate documents into bounded units (unit={segmenter.unit})")
            candidates = segmenter.segment_passages(candidates)
            log_stage("GRANULARITY", f"Extracted {len(candidates)} granular candidate passage(s)")

        # Stage 2: Re-ranking
        if self.use_reranking and self.reranker and candidates:
            log_stage("RERANKING", f"Re-ranking top-{self.top_k_evidence} evidence passages")
            passages = self.reranker.rerank(claim_text, candidates, top_k=self.top_k_evidence)
        else:
            passages = candidates[: self.top_k_evidence]

        # Stage 3: Claim-Evidence NLI
        log_stage("NLI", f"Classifying {len(passages)} claim-evidence pair(s)")
        passages = self.nli_classifier.evaluate_passages(claim_text, passages)

        # Stage 4: Temporal Analysis
        if self.use_temporal:
            log_stage("TEMPORAL", "Evaluating chronological consistency")
            passages, temporal_report = self.temporal_analyzer.analyze(claim_text, passages)
        else:
            from src.temporal.analyzer import TemporalReport
            temporal_report = TemporalReport()

        # Stage 5: Conflict Analysis
        if self.use_conflict:
            log_stage("CONFLICT", "Checking for opposing evidence consensus")
            conflict_report = self.conflict_detector.analyze(passages)
        else:
            from src.conflict.detector import ConflictReport
            conflict_report = ConflictReport()

        # Stage 6: Evidence Aggregation
        log_stage("AGGREGATION", "Aggregating evidence mass")
        aggregation = self.aggregator.aggregate(passages)

        # Stage 7: Uncertainty Estimation
        if getattr(self, "use_uncertainty", True):
            log_stage("UNCERTAINTY", "Computing multi-signal calibrated uncertainty")
            uncertainty_profile = self.uncertainty_estimator.estimate(
                aggregation, conflict_report, temporal_report, passages
            )
        else:
            from src.uncertainty.estimator import UncertaintyProfile
            raw_conf = (
                round(float(max(aggregation.support_prob, aggregation.contradict_prob, aggregation.neutral_prob)), 4)
                if aggregation.effective_mass > 0
                else 0.0
            )
            uncertainty_profile = UncertaintyProfile(
                total_uncertainty=0.0,
                calibrated_confidence=raw_conf,
                entropy_uncertainty=0.0,
                conflict_uncertainty=0.0,
                retrieval_deficit_uncertainty=0.0,
                temporal_uncertainty=0.0,
                component_weights={},
            )

        # Stage 8: Verdict Decision & Abstention
        log_stage("VERDICT", "Evaluating verification thresholds and abstention criteria")
        verdict, explanation = self.decider.decide(aggregation, conflict_report, uncertainty_profile)

        # Stage 9: Reasoning Engine Synthesis (Advisory only)
        try:
            if self.reasoning_engine:
                advice = self.reasoning_engine.reason(
                    claim_text, passages, aggregation, conflict_report, temporal_report, verdict
                )
            else:
                from src.reasoning.engine import ReasoningAdvice
                advice = ReasoningAdvice(
                    synthesized_explanation=explanation,
                    suggested_verdict=verdict,
                    flags=["NO_ADVISOR"],
                    llm_executed=False,
                )
        except Exception as e:
            logger.warning(
                f"Reasoning engine failed or returned malformed output: {e}. Falling back to decision explanation."
            )
            from src.reasoning.engine import ReasoningAdvice
            advice = ReasoningAdvice(
                synthesized_explanation=explanation,
                suggested_verdict=verdict,
                flags=["ADVISOR_ERROR"],
                llm_executed=False,
            )

        # Fix B: Decider's evidence-based verdict remains authoritative.
        # The advisor's suggested_verdict is kept as advisory metadata only (in advice / metadata)
        # and MUST NOT overwrite the evidence decider's verdict or abstention decisions.
        final_explanation = (
            advice.synthesized_explanation
            if (advice and getattr(advice, "synthesized_explanation", None))
            else explanation
        )

        return {
            "claim": claim_text,
            "verdict": verdict,
            "confidence": uncertainty_profile.calibrated_confidence,
            "uncertainty": uncertainty_profile.total_uncertainty,
            "conflict_detected": conflict_report.conflict_detected,
            "evidence": passages,
            "aggregation": aggregation,
            "conflict_report": conflict_report,
            "temporal_report": temporal_report,
            "uncertainty_profile": uncertainty_profile,
            "explanation": final_explanation,
            "advice": advice,
        }

    def verify(self, claim: str) -> VerificationResult:
        """Main verification entrypoint for any textual claim."""
        max_len = getattr(self, "max_claim_length", DEFAULT_MAX_CLAIM_LENGTH)
        claim = validate_claim(claim, max_length=max_len)
        log_stage("CLAIM", f"Incoming claim: '{claim}'")

        # Claim decomposition
        if self.enable_decomposition:
            log_stage("DECOMPOSITION", "Analyzing claim propositions")
            subclaims = self.decomposer.decompose(claim)
        else:
            subclaims = [SubClaim(id="subclaim_1", text=claim)]

        log_stage("DECOMPOSITION", f"Extracted {len(subclaims)} proposition(s)")

        # Verify each subclaim
        subclaim_results = []
        all_evidence: List[EvidencePassage] = []
        any_conflict = False

        extra_queries = [claim] if len(subclaims) > 1 else None
        for sub in subclaims:
            if extra_queries:
                res = self.verify_single_proposition(sub.text, extra_retrieval_queries=extra_queries)
            else:
                res = self.verify_single_proposition(sub.text)
            sub.verdict = res["verdict"]
            sub.confidence = res["confidence"]
            subclaim_results.append(res)
            all_evidence.extend(res["evidence"])
            if res["conflict_detected"]:
                any_conflict = True

        # Deduplicate evidence across subclaims
        seen_ids = set()
        unique_evidence = []
        for p in all_evidence:
            if p.id not in seen_ids:
                seen_ids.add(p.id)
                unique_evidence.append(p)

        # If single claim proposition
        if len(subclaims) == 1:
            primary = subclaim_results[0]
            advice_obj = primary.get("advice")
            advice_meta = (
                advice_obj.model_dump()
                if (advice_obj and hasattr(advice_obj, "model_dump"))
                else {}
            )
            return VerificationResult(
                claim=claim,
                verdict=primary["verdict"],
                confidence=primary["confidence"],
                uncertainty=primary["uncertainty"],
                conflict_detected=primary["conflict_detected"],
                subclaims=subclaims,
                evidence=primary["evidence"],
                reasoning=primary["explanation"],
                metadata={
                    "aggregation": primary["aggregation"].model_dump() if hasattr(primary["aggregation"], "model_dump") else {},
                    "conflict_report": primary["conflict_report"].model_dump() if hasattr(primary["conflict_report"], "model_dump") else {},
                    "temporal_report": primary["temporal_report"].model_dump() if hasattr(primary["temporal_report"], "model_dump") else {},
                    "uncertainty_profile": primary["uncertainty_profile"].model_dump() if hasattr(primary["uncertainty_profile"], "model_dump") else {},
                    "reasoning": advice_meta,
                },
            )

        # Compound Claim Aggregation:
        # A compound statement (conjunction of propositions) is CONTRADICTED if any subclaim is CONTRADICTED.
        # It is SUPPORTED only if ALL subclaims are SUPPORTED.
        # Otherwise, if any subclaim has INSUFFICIENT_EVIDENCE, the compound claim is INSUFFICIENT_EVIDENCE.
        verdicts = [sub.verdict for sub in subclaims]
        confidences = [sub.confidence for sub in subclaims if sub.confidence is not None]

        if Verdict.CONTRADICTED in verdicts:
            final_verdict = Verdict.CONTRADICTED
            reasoning = "Compound claim is CONTRADICTED because at least one constitutive subclaim was refuted by evidence."
        elif all(v == Verdict.SUPPORTED for v in verdicts):
            final_verdict = Verdict.SUPPORTED
            reasoning = "Compound claim is SUPPORTED because all constituent propositions are verified by evidence."
        else:
            final_verdict = Verdict.INSUFFICIENT_EVIDENCE
            reasoning = "Compound claim has INSUFFICIENT_EVIDENCE because one or more subclaims could not be definitively verified."

        avg_confidence = round(sum(confidences) / len(confidences), 4) if confidences else 0.5
        uncertainties = [res["uncertainty"] for res in subclaim_results]
        avg_uncertainty = round(sum(uncertainties) / len(uncertainties), 4) if uncertainties else 0.5

        n_sub = len(subclaim_results)
        agg_list = [r["aggregation"] for r in subclaim_results]
        sup_avg = round(sum(a.support_prob for a in agg_list) / n_sub, 4)
        con_avg = round(sum(a.contradict_prob for a in agg_list) / n_sub, 4)
        neu_avg = round(sum(a.neutral_prob for a in agg_list) / n_sub, 4)
        dom_map = {"SUPPORT": sup_avg, "CONTRADICT": con_avg, "NEUTRAL": neu_avg}

        conf_list = [r["conflict_report"] for r in subclaim_results]
        temp_list = [r["temporal_report"] for r in subclaim_results]
        unc_list = [r["uncertainty_profile"] for r in subclaim_results]

        return VerificationResult(
            claim=claim,
            verdict=final_verdict,
            confidence=avg_confidence,
            uncertainty=avg_uncertainty,
            conflict_detected=any_conflict,
            subclaims=subclaims,
            evidence=unique_evidence,
            reasoning=reasoning,
            metadata={
                "aggregation": {
                    "support_prob": sup_avg,
                    "contradict_prob": con_avg,
                    "neutral_prob": neu_avg,
                    "effective_mass": round(sum(a.effective_mass for a in agg_list), 4),
                    "num_supporting": sum(a.num_supporting for a in agg_list),
                    "num_contradicting": sum(a.num_contradicting for a in agg_list),
                    "num_neutral": sum(a.num_neutral for a in agg_list),
                    "num_documents": len({p.doc_id or p.id.split("#")[0] for p in unique_evidence}),
                    "dominant_label": max(dom_map, key=dom_map.get),
                },
                "conflict_report": {
                    "conflict_detected": any_conflict,
                    "conflict_score": max((c.conflict_score for c in conf_list), default=0.0),
                    "support_mass": round(sum(c.support_mass for c in conf_list), 4),
                    "contradict_mass": round(sum(c.contradict_mass for c in conf_list), 4),
                },
                "temporal_report": {
                    "has_temporal_mismatch": any(t.has_temporal_mismatch for t in temp_list),
                    "temporal_uncertainty_penalty": max((t.temporal_uncertainty_penalty for t in temp_list), default=0.0),
                    "notes": "; ".join(dict.fromkeys(t.notes for t in temp_list if t.notes)),
                },
                "uncertainty_profile": {
                    "total_uncertainty": avg_uncertainty,
                    "calibrated_confidence": avg_confidence,
                    "entropy_uncertainty": round(sum(u.entropy_uncertainty for u in unc_list) / n_sub, 4),
                    "conflict_uncertainty": round(sum(u.conflict_uncertainty for u in unc_list) / n_sub, 4),
                    "retrieval_deficit_uncertainty": round(sum(u.retrieval_deficit_uncertainty for u in unc_list) / n_sub, 4),
                    "temporal_uncertainty": round(sum(u.temporal_uncertainty for u in unc_list) / n_sub, 4),
                },
                "subclaim_count": len(subclaims),
                "subclaim_verdicts": [v.value for v in verdicts],
                "subclaim_results": [
                    {
                        "claim": r["claim"],
                        "verdict": r["verdict"].value,
                        "confidence": r["confidence"],
                        "uncertainty": r["uncertainty"],
                        "conflict_detected": r["conflict_detected"],
                    }
                    for r in subclaim_results
                ],
            },
        )
