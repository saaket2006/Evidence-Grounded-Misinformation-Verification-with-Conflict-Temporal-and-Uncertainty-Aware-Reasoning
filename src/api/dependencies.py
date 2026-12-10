"""Configuration classification, CORS settings, and concurrency guard helpers."""

import os
import threading
import time
from typing import Any, Dict, FrozenSet, List, Optional

from src.api.schemas import ConfigurationsResponse, ProfileMetadata
from src.utils.config import ALLOWED_CONFIGS, ConfigurationError, load_config

DEFAULT_MAX_CONCURRENT_VERIFICATIONS = 1
DEFAULT_SEMAPHORE_WAIT_TIMEOUT_S = 0.5
DEFAULT_SHUTDOWN_DRAIN_TIMEOUT_S = 30.0

USER_FACING_PROFILES: FrozenSet[str] = frozenset({"default", "expanded", "controlled"})

DEFAULT_CORS_ORIGINS: List[str] = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

_PROFILE_ORDER = ("default", "expanded", "controlled", "baseline")

_PROFILE_CLASSIFICATIONS: Dict[str, Dict[str, Any]] = {
    "default": {
        "label": "Default (Authentic FEVER Corpus)",
        "description": "Hybrid BM25 + Dense retrieval over 100 FEVER Wikipedia documents with NLI, conflict, temporal, and abstention.",
        "category": "standard",
        "user_facing": True,
        "latency_note": "~0.3s per claim",
        "warning": None,
    },
    "expanded": {
        "label": "Expanded (982-Doc FEVER Snapshot)",
        "description": "Hybrid retrieval over a bounded 982-document dev_pool-selected Wikipedia snapshot (seed 42).",
        "category": "advanced",
        "user_facing": True,
        "latency_note": "~4-5s per claim",
        "warning": "Higher latency (~4-5s per claim) due to full-article CrossEncoder reranking over 982 documents.",
    },
    "controlled": {
        "label": "Controlled Scenarios (Experimental)",
        "description": "20 curated/synthetic passages targeting conflicting financial audits, temporal evolution, and ungrounded claims.",
        "category": "experimental",
        "user_facing": True,
        "latency_note": "~0.4s per claim",
        "warning": "Experimental controlled corpus only; not an open-domain benchmark.",
    },
    "baseline": {
        "label": "Baseline (Diagnostic Claim-Only)",
        "description": "Retrieval, temporal, conflict, and abstention disabled for direct baseline ablation.",
        "category": "diagnostic",
        "user_facing": False,
        "latency_note": "~0.3s per claim",
        "warning": "Diagnostic ablation only; retrieval-disabled behavior can produce misleading SUPPORTED verdicts.",
    },
}


def get_cors_origins() -> List[str]:
    """Return configured CORS origins from MISINFO_CORS_ORIGINS or local Vite defaults."""
    raw = os.environ.get("MISINFO_CORS_ORIGINS", "").strip()
    if not raw:
        return list(DEFAULT_CORS_ORIGINS)
    origins = [origin.strip() for origin in raw.split(",") if origin.strip()]
    return origins or list(DEFAULT_CORS_ORIGINS)


def build_configurations_response() -> ConfigurationsResponse:
    """Build sanitized profile metadata directly from validated allowlisted configurations."""
    profiles: List[ProfileMetadata] = []
    ordered_names = [name for name in _PROFILE_ORDER if name in ALLOWED_CONFIGS] + [
        name for name in sorted(ALLOWED_CONFIGS.keys()) if name not in _PROFILE_ORDER
    ]

    for name in ordered_names:
        cfg = load_config(name)
        meta = _PROFILE_CLASSIFICATIONS[name]
        retrieval = cfg.get("retrieval", {})
        uncertainty = cfg.get("uncertainty", {})
        reasoning = cfg.get("reasoning", {})
        claim_proc = cfg.get("claim_processing", {})

        profiles.append(
            ProfileMetadata(
                id=name,
                label=meta["label"],
                description=meta["description"],
                category=meta["category"],
                user_facing=meta["user_facing"],
                retrieval_enabled=bool(retrieval.get("enabled", True)),
                retrieval_mode=str(retrieval.get("retrieval_mode", "hybrid")),
                uncertainty_enabled=bool(uncertainty.get("enabled", True)),
                llm_enabled=bool(reasoning.get("llm_enabled", False)),
                max_claim_length=int(claim_proc.get("max_claim_length", 2000)),
                latency_note=meta.get("latency_note"),
                warning=meta.get("warning"),
            )
        )

    return ConfigurationsResponse(default_profile="default", profiles=profiles)


def validate_verify_profile(profile: str) -> str:
    """Validate that the requested profile is allowed for public API verification."""
    cleaned = profile.strip() if isinstance(profile, str) else ""
    if cleaned == "baseline":
        raise ConfigurationError(
            "Profile 'baseline' is diagnostic-only and is not permitted on the verification API."
        )
    if cleaned not in USER_FACING_PROFILES:
        raise ConfigurationError(
            f"Unsupported verification profile '{profile}'. "
            f"Allowed profiles: {sorted(USER_FACING_PROFILES)}."
        )
    return cleaned


def init_concurrency_guard(
    app: Any,
    max_concurrent: int = DEFAULT_MAX_CONCURRENT_VERIFICATIONS,
    wait_timeout_s: float = DEFAULT_SEMAPHORE_WAIT_TIMEOUT_S,
    shutdown_drain_timeout_s: float = DEFAULT_SHUTDOWN_DRAIN_TIMEOUT_S,
) -> None:
    """Attach a bounded threading.Semaphore concurrency guard to app.state."""
    if max_concurrent < 1:
        raise ValueError("max_concurrent must be >= 1")
    if wait_timeout_s < 0:
        raise ValueError("wait_timeout_s must be >= 0")
    if shutdown_drain_timeout_s < 0:
        raise ValueError("shutdown_drain_timeout_s must be >= 0")
    app.state.verify_semaphore = threading.Semaphore(max_concurrent)
    app.state.verify_max_concurrent = int(max_concurrent)
    app.state.verify_wait_timeout_s = float(wait_timeout_s)
    app.state.shutdown_drain_timeout_s = float(shutdown_drain_timeout_s)
    app.state.shutting_down = False


def drain_concurrency_guard(app: Any, timeout_s: Optional[float] = None) -> bool:
    """Wait for all active verifications to finish by acquiring all semaphore permits."""
    semaphore: Optional[threading.Semaphore] = getattr(app.state, "verify_semaphore", None)
    if semaphore is None:
        return True
    max_concurrent = int(getattr(app.state, "verify_max_concurrent", 1))
    effective_timeout = float(
        getattr(app.state, "shutdown_drain_timeout_s", DEFAULT_SHUTDOWN_DRAIN_TIMEOUT_S)
        if timeout_s is None
        else timeout_s
    )
    deadline = time.monotonic() + effective_timeout
    for _ in range(max_concurrent):
        remaining = max(0.0, deadline - time.monotonic())
        if not semaphore.acquire(timeout=remaining):
            return False
    return True

