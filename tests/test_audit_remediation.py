"""Regression tests for Phase 1.5 Audit Remediation.

Covers:
1. Document ID extraction from segmented evidence passages.
2. Recall@5, Precision@5, and MRR alignment with segmented evidence and evidence_sets.
3. scripts/evaluate.py usage of evidence_sets and multiclass Brier prob_vectors.
4. uncertainty.enabled flag and threshold key mapping (including controlled.yaml).
5. Compound-claim VerificationResult.metadata completeness.
6. Empty/missing evaluation input handling.
"""

import json
from pathlib import Path
from unittest.mock import MagicMock

import pytest

from src.evaluation.metrics import (
    compute_abstention_metrics,
    compute_calibration_metrics,
    compute_retrieval_metrics,
    compute_verification_metrics,
)
from src.pipeline.schema import EvidencePassage, NLILabel, SubClaim, Verdict
from src.pipeline.verifier import MisinformationVerifier


def test_extract_document_ids_from_segmented_evidence():
    """Segmented passage IDs (doc#s0, doc#s1) must map back to unique doc_ids in rank order."""
    from src.evaluation.metrics import extract_document_ids

    passages = [
        EvidencePassage(id="wiki_alpha#s0", doc_id="wiki_alpha", text="Sentence 1."),
        EvidencePassage(id="wiki_alpha#s1", doc_id="wiki_alpha", text="Sentence 2."),
        EvidencePassage(id="wiki_beta#s0", doc_id=None, text="Sentence 3."),
        EvidencePassage(id="wiki_gamma", doc_id="wiki_gamma", text="Single sentence."),
    ]
    doc_ids = extract_document_ids(passages)
    assert doc_ids == ["wiki_alpha", "wiki_beta", "wiki_gamma"]


def test_retrieval_metrics_with_segmented_evidence():
    """Multi-hop conjunctive evidence_sets must score 1.0 when segmented passages come from gold docs."""
    from src.evaluation.metrics import extract_document_ids

    passages = [
        EvidencePassage(id="wiki_roman_atwood_1#s0", doc_id="wiki_roman_atwood_1", text="Bio 1."),
        EvidencePassage(id="wiki_roman_atwood_1#s1", doc_id="wiki_roman_atwood_1", text="Bio 2."),
        EvidencePassage(id="wiki_roman_atwood_2#s0", doc_id="wiki_roman_atwood_2", text="Bio 3."),
    ]
    gold = [[["wiki_roman_atwood_1", "wiki_roman_atwood_2"]]]
    retrieved = [extract_document_ids(passages)]

    res = compute_retrieval_metrics(gold, retrieved, k=5)
    assert res["recall@5"] == 1.0
    assert res["mrr"] == 1.0
    assert res["precision@5"] == 1.0


def test_evaluate_script_uses_evidence_sets_and_multiclass_brier(tmp_path, monkeypatch):
    """scripts/evaluate.py must use evidence_sets, doc_id extraction, and prob_vectors."""
    import scripts.evaluate as eval_script

    dataset_path = tmp_path / "mini_eval.jsonl"
    dataset_path.write_text(
        "\n".join(
            [
                json.dumps(
                    {
                        "id": "c1",
                        "claim": "Test claim one.",
                        "label": "SUPPORTED",
                        "evidence_sets": [["doc_a"], ["doc_b"]],
                        "evidence_ids": ["doc_a", "doc_b"],
                    }
                ),
                json.dumps(
                    {
                        "id": "c2",
                        "claim": "Test claim two.",
                        "label": "CONTRADICTED",
                        "evidence_sets": [["doc_c"]],
                        "evidence_ids": ["doc_c"],
                    }
                ),
            ]
        ),
        encoding="utf-8",
    )
    out_path = tmp_path / "eval_out.json"

    fake_verifier = MagicMock()
    from src.pipeline.schema import VerificationResult

    fake_verifier.verify.side_effect = [
        VerificationResult(
            claim="Test claim one.",
            verdict=Verdict.SUPPORTED,
            confidence=0.8,
            uncertainty=0.2,
            evidence=[
                EvidencePassage(id="doc_b#s0", doc_id="doc_b", text="Evidence B."),
            ],
            reasoning="Supported.",
            metadata={"aggregation": {"support_prob": 0.8, "contradict_prob": 0.1, "neutral_prob": 0.1}},
        ),
        VerificationResult(
            claim="Test claim two.",
            verdict=Verdict.CONTRADICTED,
            confidence=0.7,
            uncertainty=0.3,
            evidence=[
                EvidencePassage(id="doc_c#s1", doc_id="doc_c", text="Evidence C."),
            ],
            reasoning="Contradicted.",
            metadata={"aggregation": {"support_prob": 0.1, "contradict_prob": 0.7, "neutral_prob": 0.2}},
        ),
    ]
    monkeypatch.setattr(eval_script, "MisinformationVerifier", lambda config_path: fake_verifier)

    eval_script.evaluate("configs/default.yaml", str(dataset_path), str(out_path))
    metrics = json.loads(out_path.read_text(encoding="utf-8"))

    # Disjunctive evidence_sets [["doc_a"], ["doc_b"]] matched by doc_b -> recall@5 == 1.0
    assert metrics["retrieval"]["recall@5"] == 1.0
    assert metrics["retrieval"]["mrr"] == 1.0
    # Multiclass Brier != binary top-label Brier:
    # Sample 1: (0.8-1)^2 + 0.1^2 + 0.1^2 = 0.06; Sample 2: 0.1^2 + (0.7-1)^2 + 0.2^2 = 0.14; mean = 0.10
    assert abs(metrics["calibration"]["multiclass_brier"] - 0.10) < 1e-3


def test_uncertainty_disabled_respected_by_verifier():
    """When uncertainty.enabled is False, UncertaintyEstimator must be bypassed and abstention disabled by default."""
    cfg = {
        "claim_processing": {"enable_decomposition": False},
        "retrieval": {"enabled": False},
        "reranking": {"enabled": False},
        "nli": {"model_name": "models/distilbert-base-uncased-mnli", "device": "cpu"},
        "temporal": {"enabled": False},
        "conflict": {"enabled": False},
        "uncertainty": {"enabled": False},
        "thresholds": {"support_threshold": 0.5, "contradict_threshold": 0.5, "max_uncertainty_threshold": 0.6},
        "reasoning": {"llm_enabled": False},
    }
    verifier = MisinformationVerifier(config=cfg)
    assert verifier.use_uncertainty is False
    assert verifier.decider.enable_abstention is False

    res = verifier.verify("Test claim without retrieval.")
    assert res.uncertainty == 0.0
    assert res.metadata["uncertainty_profile"]["total_uncertainty"] == 0.0


def test_controlled_yaml_threshold_mapping():
    """configs/controlled.yaml threshold keys (confidence, abstention_uncertainty) must map to decider."""
    verifier = MisinformationVerifier(config_path="configs/controlled.yaml")
    assert verifier.use_uncertainty is True
    assert verifier.decider.support_threshold == 0.65
    assert verifier.decider.contradict_threshold == 0.65
    assert verifier.decider.max_uncertainty_threshold == 0.40
    assert verifier.conflict_detector.balance_threshold == 0.30


def test_compound_claim_metadata_completeness():
    """Compound claims (>1 subclaim) must populate aggregation, conflict, temporal, and uncertainty metadata."""
    verifier = MisinformationVerifier(config_path="configs/default.yaml")
    claim = "Margaret Thatcher served as Prime Minister of the United Kingdom and she was born in Grantham."
    res = verifier.verify(claim)

    assert len(res.subclaims) >= 2
    for key in (
        "aggregation",
        "conflict_report",
        "temporal_report",
        "uncertainty_profile",
        "subclaim_count",
        "subclaim_verdicts",
        "subclaim_results",
    ):
        assert key in res.metadata, f"Missing '{key}' in compound claim metadata"
    assert isinstance(res.metadata["aggregation"].get("support_prob"), float)
    assert len(res.metadata["subclaim_results"]) == len(res.subclaims)


def test_empty_evaluation_inputs():
    """Metric functions must handle empty/missing inputs gracefully without crashing."""
    assert compute_verification_metrics([], [])["total_evaluated"] == 0
    assert compute_retrieval_metrics([], [])["recall@5"] == 0.0
    assert compute_calibration_metrics([])["multiclass_brier"] == 0.0
    assert compute_abstention_metrics([], [])["coverage"] == 0.0
