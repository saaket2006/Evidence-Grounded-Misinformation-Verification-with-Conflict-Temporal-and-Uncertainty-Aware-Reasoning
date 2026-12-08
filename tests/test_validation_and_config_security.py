"""Regression and security tests for Phase 3.2.2: Input Validation & Config Hardening."""

from pathlib import Path
from unittest.mock import MagicMock

import pytest

from src.pipeline.verifier import MisinformationVerifier
from src.utils.config import load_config, merge_configs


def _make_stub_verifier(max_claim_length: int = 2000) -> MisinformationVerifier:
    """Create a lightweight MisinformationVerifier without loading ML models."""
    v = MisinformationVerifier.__new__(MisinformationVerifier)
    v.max_claim_length = max_claim_length
    v.enable_decomposition = False
    v.decomposer = MagicMock()
    v.verify_single_proposition = MagicMock()
    return v


# -------------------------------------------------------------------------
# Input Validation Tests (1-7)
# -------------------------------------------------------------------------


def test_reject_empty_claim():
    """1. Empty string claim must be rejected."""
    from src.pipeline.verifier import ClaimValidationError

    v = _make_stub_verifier()
    with pytest.raises(ClaimValidationError):
        v.verify("")
    v.verify_single_proposition.assert_not_called()


def test_reject_whitespace_only_claim():
    """2. Whitespace-only claim must be rejected."""
    from src.pipeline.verifier import ClaimValidationError

    v = _make_stub_verifier()
    with pytest.raises(ClaimValidationError):
        v.verify("   \t\n  ")
    v.verify_single_proposition.assert_not_called()


def test_reject_non_string_claim():
    """3. Non-string claim inputs must be rejected."""
    from src.pipeline.verifier import ClaimValidationError

    v = _make_stub_verifier()
    for bad in (None, 123, ["a claim"], {"claim": "text"}):
        with pytest.raises(ClaimValidationError):
            v.verify(bad)  # type: ignore[arg-type]
    v.verify_single_proposition.assert_not_called()


def test_reject_claim_exceeding_max_length():
    """4. Claim exceeding max_claim_length must be rejected."""
    from src.pipeline.verifier import ClaimValidationError

    v = _make_stub_verifier(max_claim_length=50)
    with pytest.raises(ClaimValidationError, match="50"):
        v.verify("a" * 51)
    v.verify_single_proposition.assert_not_called()


def test_valid_claim_strips_surrounding_whitespace():
    """5. Valid claim with leading/trailing whitespace is trimmed while preserving content."""
    from src.aggregation.aggregator import AggregationResult
    from src.conflict.detector import ConflictReport
    from src.pipeline.schema import Verdict
    from src.temporal.analyzer import TemporalReport
    from src.uncertainty.estimator import UncertaintyProfile

    v = _make_stub_verifier()
    v.verify_single_proposition.return_value = {
        "claim": "The Eiffel Tower is in Paris.",
        "verdict": Verdict.SUPPORTED,
        "confidence": 0.9,
        "uncertainty": 0.1,
        "conflict_detected": False,
        "evidence": [],
        "aggregation": AggregationResult(),
        "conflict_report": ConflictReport(),
        "temporal_report": TemporalReport(),
        "uncertainty_profile": UncertaintyProfile(
            total_uncertainty=0.1,
            calibrated_confidence=0.9,
            entropy_uncertainty=0.1,
            conflict_uncertainty=0.0,
            retrieval_deficit_uncertainty=0.0,
            temporal_uncertainty=0.0,
        ),
        "explanation": "Supported.",
        "advice": None,
    }
    res = v.verify("   The Eiffel Tower is in Paris. \n")
    assert res.claim == "The Eiffel Tower is in Paris."
    v.verify_single_proposition.assert_called_once_with("The Eiffel Tower is in Paris.")


def test_valid_claim_at_max_length():
    """6. Claim at exactly max_claim_length is accepted."""
    from src.aggregation.aggregator import AggregationResult
    from src.conflict.detector import ConflictReport
    from src.pipeline.schema import Verdict
    from src.temporal.analyzer import TemporalReport
    from src.uncertainty.estimator import UncertaintyProfile

    v = _make_stub_verifier(max_claim_length=25)
    v.verify_single_proposition.return_value = {
        "claim": "x" * 25,
        "verdict": Verdict.INSUFFICIENT_EVIDENCE,
        "confidence": 0.0,
        "uncertainty": 1.0,
        "conflict_detected": False,
        "evidence": [],
        "aggregation": AggregationResult(),
        "conflict_report": ConflictReport(),
        "temporal_report": TemporalReport(),
        "uncertainty_profile": UncertaintyProfile(
            total_uncertainty=1.0,
            calibrated_confidence=0.0,
            entropy_uncertainty=1.0,
            conflict_uncertainty=0.0,
            retrieval_deficit_uncertainty=1.0,
            temporal_uncertainty=0.0,
        ),
        "explanation": "No evidence.",
        "advice": None,
    }
    res = v.verify("  " + ("x" * 25) + "  ")
    assert res.claim == "x" * 25


def test_invalid_input_rejected_before_decomposition_or_retrieval():
    """7. Invalid claim must not invoke decomposer or retrieval."""
    from src.pipeline.verifier import ClaimValidationError

    v = _make_stub_verifier()
    v.enable_decomposition = True
    with pytest.raises(ClaimValidationError):
        v.verify("   ")
    v.decomposer.decompose.assert_not_called()
    v.verify_single_proposition.assert_not_called()


# -------------------------------------------------------------------------
# Configuration Security & Schema Validation Tests (8-15)
# -------------------------------------------------------------------------


def test_all_three_registered_configs_load_successfully():
    """8. Registered configurations (default, baseline, controlled) load cleanly."""
    for name in ("default", "baseline", "controlled"):
        cfg = load_config(name)
        assert isinstance(cfg, dict)
        assert "nli" in cfg


def test_unknown_config_name_rejected():
    """9. Unknown config names must be rejected with ConfigurationError."""
    from src.utils.config import ConfigurationError

    with pytest.raises(ConfigurationError):
        load_config("nonexistent_profile")


def test_arbitrary_absolute_path_rejected(tmp_path):
    """10. Arbitrary absolute filesystem paths must be rejected."""
    from src.utils.config import ConfigurationError

    evil_cfg = tmp_path / "evil.yaml"
    evil_cfg.write_text("seed: 1\n", encoding="utf-8")
    with pytest.raises(ConfigurationError):
        load_config(str(evil_cfg))
    with pytest.raises(ConfigurationError):
        MisinformationVerifier(config_path=str(evil_cfg))


def test_relative_path_traversal_rejected():
    """11. Relative path traversal attempts must be rejected."""
    from src.utils.config import ConfigurationError

    for bad_path in ("../configs/default.yaml", "configs/../configs/default.yaml", "..\\README.md"):
        with pytest.raises(ConfigurationError):
            load_config(bad_path)


def test_missing_config_file_raises_clear_error(monkeypatch, tmp_path):
    """12. Missing registered config file produces ConfigurationError (no silent fallback)."""
    import src.utils.config as cfg_mod

    monkeypatch.setattr(cfg_mod, "CONFIG_DIR", tmp_path)
    with pytest.raises(cfg_mod.ConfigurationError, match="not found"):
        cfg_mod.load_config("default")


def test_malformed_yaml_rejected(monkeypatch, tmp_path):
    """13. Malformed YAML in a registered config file is rejected."""
    import src.utils.config as cfg_mod

    bad_file = tmp_path / "default.yaml"
    bad_file.write_text("thresholds:\n  support_threshold: [unclosed", encoding="utf-8")
    monkeypatch.setattr(cfg_mod, "CONFIG_DIR", tmp_path)
    with pytest.raises(cfg_mod.ConfigurationError, match="YAML|parse"):
        cfg_mod.load_config("default")


def test_invalid_config_types_and_values_rejected():
    """14. Invalid configuration types and out-of-range values are rejected."""
    from src.utils.config import ConfigurationError, validate_config_schema

    with pytest.raises(ConfigurationError):
        validate_config_schema({"thresholds": {"support_threshold": 1.5}})
    with pytest.raises(ConfigurationError):
        validate_config_schema({"retrieval": {"retrieval_mode": "invalid_mode"}})
    with pytest.raises(ConfigurationError):
        validate_config_schema({"claim_processing": {"min_tokens_for_split": True}})
    with pytest.raises(ConfigurationError):
        validate_config_schema({"nli": {"batch_size": 0}})


def test_merge_configs_preserved():
    """15. Existing merge_configs deep-merge behavior is preserved."""
    base = {"retrieval": {"enabled": True, "top_k_candidates": 20}, "seed": 42}
    override = {"retrieval": {"enabled": False}}
    merged = merge_configs(base, override)
    assert merged["retrieval"]["enabled"] is False
    assert merged["retrieval"]["top_k_candidates"] == 20
    assert merged["seed"] == 42
