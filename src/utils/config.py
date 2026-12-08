"""Configuration management, allowlist resolution, and schema validation."""

from pathlib import Path
from typing import Any, Dict, Optional
import yaml

CONFIG_DIR = Path(__file__).resolve().parent.parent.parent / "configs"

ALLOWED_CONFIGS: Dict[str, str] = {
    "default": "default.yaml",
    "baseline": "baseline.yaml",
    "controlled": "controlled.yaml",
    "expanded": "expanded.yaml",
}

_CANONICAL_ALIASES: Dict[str, str] = {
    **{name: filename for name, filename in ALLOWED_CONFIGS.items()},
    **{f"configs/{filename}": filename for filename in ALLOWED_CONFIGS.values()},
}


class ConfigurationError(ValueError):
    """Raised when configuration resolution, parsing, or schema validation fails."""


def _is_int(val: Any) -> bool:
    return isinstance(val, int) and not isinstance(val, bool)


def _is_number(val: Any) -> bool:
    return isinstance(val, (int, float)) and not isinstance(val, bool)


def _check_bool(section: str, cfg: Dict[str, Any], key: str) -> None:
    if key in cfg and not isinstance(cfg[key], bool):
        raise ConfigurationError(f"Config '{section}.{key}' must be a boolean.")


def _check_int_min(section: str, cfg: Dict[str, Any], key: str, min_val: int) -> None:
    if key in cfg:
        val = cfg[key]
        if not _is_int(val) or val < min_val:
            raise ConfigurationError(f"Config '{section}.{key}' must be an integer >= {min_val}.")


def _check_float_range(
    section: str, cfg: Dict[str, Any], key: str, min_val: float, max_val: float, strict_min: bool = False
) -> None:
    if key in cfg:
        val = cfg[key]
        if not _is_number(val):
            raise ConfigurationError(f"Config '{section}.{key}' must be numeric.")
        too_low = val <= min_val if strict_min else val < min_val
        if too_low or val > max_val:
            op = ">" if strict_min else ">="
            raise ConfigurationError(f"Config '{section}.{key}' must be {op} {min_val} and <= {max_val}.")


def _check_str(section: str, cfg: Dict[str, Any], key: str, allow_none: bool = False) -> None:
    if key in cfg:
        val = cfg[key]
        if val is None and allow_none:
            return
        if not isinstance(val, str) or not val.strip():
            raise ConfigurationError(f"Config '{section}.{key}' must be a non-empty string.")


def _check_section_dict(config: Dict[str, Any], section: str) -> Optional[Dict[str, Any]]:
    if section not in config:
        return None
    val = config[section]
    if not isinstance(val, dict):
        raise ConfigurationError(f"Config section '{section}' must be a mapping.")
    return val


def resolve_config_path(config_name_or_path: str | Path) -> Path:
    """Resolve an allowlisted config name or canonical relative alias inside CONFIG_DIR."""
    if not isinstance(config_name_or_path, (str, Path)):
        raise ConfigurationError("Configuration identifier must be a string or Path.")

    raw = str(config_name_or_path).strip().replace("\\", "/")
    if not raw or ".." in raw.split("/") or Path(raw).is_absolute():
        raise ConfigurationError(
            f"Unsupported or unsafe configuration reference '{config_name_or_path}'. "
            f"Allowed configurations: {sorted(ALLOWED_CONFIGS.keys())}."
        )

    filename = _CANONICAL_ALIASES.get(raw)
    if not filename:
        raise ConfigurationError(
            f"Unknown configuration '{config_name_or_path}'. "
            f"Allowed configurations: {sorted(ALLOWED_CONFIGS.keys())}."
        )

    base_dir = CONFIG_DIR.resolve()
    resolved = (base_dir / filename).resolve()
    if resolved.parent != base_dir:
        raise ConfigurationError("Resolved configuration path escapes trusted configs directory.")
    if not resolved.exists() or not resolved.is_file():
        raise ConfigurationError(f"Configuration file not found for profile '{raw}'.")
    return resolved


def validate_config_schema(config: Any) -> Dict[str, Any]:
    """Validate configuration structure, types, and value bounds."""
    if not isinstance(config, dict):
        raise ConfigurationError("Configuration root must be a mapping.")

    if "seed" in config and (not _is_int(config["seed"]) or config["seed"] < 0):
        raise ConfigurationError("Config 'seed' must be a non-negative integer.")

    if (cp := _check_section_dict(config, "claim_processing")) is not None:
        _check_bool("claim_processing", cp, "enable_decomposition")
        _check_int_min("claim_processing", cp, "min_tokens_for_split", 1)
        _check_int_min("claim_processing", cp, "max_claim_length", 1)

    if (ret := _check_section_dict(config, "retrieval")) is not None:
        _check_bool("retrieval", ret, "enabled")
        _check_str("retrieval", ret, "corpus_path")
        _check_str("retrieval", ret, "bm25_index_path", allow_none=True)
        _check_str("retrieval", ret, "dense_index_path", allow_none=True)
        _check_str("retrieval", ret, "dense_model_name")
        _check_str("retrieval", ret, "device")
        if "retrieval_mode" in ret and ret["retrieval_mode"] not in {"bm25", "dense", "hybrid"}:
            raise ConfigurationError("Config 'retrieval.retrieval_mode' must be 'bm25', 'dense', or 'hybrid'.")
        _check_int_min("retrieval", ret, "top_k_candidates", 1)
        _check_float_range("retrieval", ret, "hybrid_weight_bm25", 0.0, 1.0)
        _check_float_range("retrieval", ret, "hybrid_weight_dense", 0.0, 1.0)

    if (gran := _check_section_dict(config, "evidence_granularity")) is not None:
        _check_bool("evidence_granularity", gran, "enabled")
        if "unit" in gran and gran["unit"] not in {"sentence", "bounded_passage", "document"}:
            raise ConfigurationError("Config 'evidence_granularity.unit' must be 'sentence', 'bounded_passage', or 'document'.")
        _check_int_min("evidence_granularity", gran, "max_sentences_per_passage", 1)
        _check_int_min("evidence_granularity", gran, "max_characters", 1)
        _check_int_min("evidence_granularity", gran, "min_characters", 0)
        _check_int_min("evidence_granularity", gran, "overlap_sentences", 0)

    if (rerank := _check_section_dict(config, "reranking")) is not None:
        _check_bool("reranking", rerank, "enabled")
        _check_str("reranking", rerank, "model_name")
        _check_str("reranking", rerank, "device")
        _check_int_min("reranking", rerank, "top_k", 1)
        if "max_passages_for_rerank" in rerank and rerank["max_passages_for_rerank"] is not None:
            _check_int_min("reranking", rerank, "max_passages_for_rerank", 1)

    if (nli := _check_section_dict(config, "nli")) is not None:
        _check_str("nli", nli, "model_name")
        _check_str("nli", nli, "device")
        _check_int_min("nli", nli, "batch_size", 1)
        _check_int_min("nli", nli, "max_length", 8)

    if (temp := _check_section_dict(config, "temporal")) is not None:
        _check_bool("temporal", temp, "enabled")
        _check_float_range("temporal", temp, "outdated_penalty", 0.0, 1.0)
        _check_float_range("temporal", temp, "future_mismatch_penalty", 0.0, 1.0)

    if (conf := _check_section_dict(config, "conflict")) is not None:
        _check_bool("conflict", conf, "enabled")
        _check_float_range("conflict", conf, "balance_threshold", 0.0, 1.0)
        _check_float_range("conflict", conf, "conflict_uncertainty_scale", 0.0, 1.0)

    if (agg := _check_section_dict(config, "aggregation")) is not None:
        if "method" in agg and agg["method"] not in {"relevance_weighted", "simple_average", "direct_prior"}:
            raise ConfigurationError("Config 'aggregation.method' is invalid.")
        if "pooling_mode" in agg and agg["pooling_mode"] not in {"document_aware", "passage_flat"}:
            raise ConfigurationError("Config 'aggregation.pooling_mode' must be 'document_aware' or 'passage_flat'.")
        _check_float_range("aggregation", agg, "relevance_temperature", 0.0, 100.0, strict_min=True)

    if (unc := _check_section_dict(config, "uncertainty")) is not None:
        _check_bool("uncertainty", unc, "enabled")
        for w_key in ("entropy_weight", "conflict_weight", "retrieval_deficit_weight", "temporal_penalty_weight"):
            _check_float_range("uncertainty", unc, w_key, 0.0, 1.0)

    if (thresh := _check_section_dict(config, "thresholds")) is not None:
        for t_key in (
            "support_threshold",
            "contradict_threshold",
            "max_uncertainty_threshold",
            "min_relevance_score",
            "confidence",
            "abstention_uncertainty",
            "contradiction_ratio",
        ):
            _check_float_range("thresholds", thresh, t_key, 0.0, 1.0)
        _check_int_min("thresholds", thresh, "min_evidence_count", 0)

    if (reas := _check_section_dict(config, "reasoning")) is not None:
        _check_bool("reasoning", reas, "llm_enabled")
        _check_str("reasoning", reas, "provider")
        _check_float_range("reasoning", reas, "timeout", 0.0, 600.0, strict_min=True)
        _check_float_range("reasoning", reas, "timeout_seconds", 0.0, 600.0, strict_min=True)
        _check_int_min("reasoning", reas, "retry_count", 0)

    return config


def load_config(config_path: str | Path = "default") -> Dict[str, Any]:
    """Load and validate an allowlisted configuration profile."""
    resolved = resolve_config_path(config_path)
    try:
        with open(resolved, "r", encoding="utf-8") as f:
            config = yaml.safe_load(f)
    except yaml.YAMLError as e:
        raise ConfigurationError(f"Failed to parse YAML configuration '{resolved.name}': {e}") from e

    if config is None:
        config = {}
    return validate_config_schema(config)


def merge_configs(base: Dict[str, Any], override: Optional[Dict[str, Any]]) -> Dict[str, Any]:
    """Deep merge two configuration dictionaries."""
    if not override:
        return base.copy()

    merged = base.copy()
    for key, value in override.items():
        if key in merged and isinstance(merged[key], dict) and isinstance(value, dict):
            merged[key] = merge_configs(merged[key], value)
        else:
            merged[key] = value
    return merged
