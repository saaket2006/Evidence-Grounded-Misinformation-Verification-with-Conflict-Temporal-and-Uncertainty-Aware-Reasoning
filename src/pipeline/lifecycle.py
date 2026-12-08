"""Thread-safe model caching, offline detection, and verifier lifecycle management."""

from contextlib import nullcontext
import copy
import hashlib
import json
import os
import threading
from pathlib import Path
from typing import Any, Callable, Dict, Optional, Tuple, TypeVar, Union

from src.utils.config import load_config, validate_config_schema
from src.utils.logging import logger

T = TypeVar("T")

_OFFLINE_VALUES = {"1", "true", "yes", "on"}


class ModelLoadError(RuntimeError):
    """Raised when a model or tokenizer cannot be initialized safely."""


def is_offline_mode() -> bool:
    """Return True when Hugging Face / Transformers offline mode is enabled."""
    for env_var in ("HF_HUB_OFFLINE", "TRANSFORMERS_OFFLINE"):
        val = os.environ.get(env_var, "").strip().lower()
        if val in _OFFLINE_VALUES:
            return True
    return False


class ThreadSafeModelCache:
    """Thread-safe cache for shared ML models keyed by (model_type, model_name, device).

    Uses per-key initialization locks so concurrent threads requesting the same
    model wait for a single load instead of duplicating heavy weights, while
    unrelated models can still initialize independently. Failed loads are never
    cached.
    """

    def __init__(self) -> None:
        self._registry_lock = threading.Lock()
        self._key_locks: Dict[Tuple[str, str, str], threading.RLock] = {}
        self._models: Dict[Tuple[str, str, str], Any] = {}
        self._inference_locks: Dict[str, threading.Lock] = {}

    def _get_key_lock(self, key: Tuple[str, str, str]) -> threading.RLock:
        with self._registry_lock:
            lock = self._key_locks.get(key)
            if lock is None:
                lock = threading.RLock()
                self._key_locks[key] = lock
            return lock

    def get_or_load(
        self,
        model_type: str,
        model_name: str,
        device: str,
        loader_fn: Callable[[], T],
    ) -> T:
        """Return a cached model or initialize it safely once across threads."""
        key = (str(model_type), str(model_name), str(device))
        cached = self._models.get(key)
        if cached is not None:
            return cached

        key_lock = self._get_key_lock(key)
        with key_lock:
            cached = self._models.get(key)
            if cached is not None:
                return cached
            loaded = loader_fn()
            if loaded is None:
                raise ModelLoadError(
                    f"Model loader for ({model_type}, {model_name}, {device}) returned None."
                )
            self._models[key] = loaded
            return loaded

    def get_inference_lock(self, device: str):
        """Return a per-device lock for CUDA inference, or a no-op context on CPU."""
        dev = str(device).lower()
        if not dev.startswith("cuda"):
            return nullcontext()
        with self._registry_lock:
            lock = self._inference_locks.get(dev)
            if lock is None:
                lock = threading.Lock()
                self._inference_locks[dev] = lock
            return lock

    def remove(self, model_type: str, model_name: str, device: str) -> bool:
        """Remove a specific cached model entry."""
        key = (str(model_type), str(model_name), str(device))
        with self._registry_lock:
            existed = key in self._models
            self._models.pop(key, None)
            self._key_locks.pop(key, None)
            return existed

    def clear(self) -> None:
        """Clear all cached models and locks."""
        with self._registry_lock:
            self._models.clear()
            self._key_locks.clear()
            self._inference_locks.clear()

    def stats(self) -> Dict[str, Any]:
        """Return diagnostic information about cached models."""
        with self._registry_lock:
            return {
                "cached_models": len(self._models),
                "keys": [f"{t}:{n}@{d}" for (t, n, d) in sorted(self._models.keys())],
            }


shared_model_cache = ThreadSafeModelCache()


def reset_model_cache() -> None:
    """Reset the shared model cache (intended for tests and shutdown cleanup)."""
    shared_model_cache.clear()


def _normalize_config_key(
    config: Optional[Union[Dict[str, Any], str, Path]] = None,
    config_path: str = "default",
    max_claim_length: Optional[int] = None,
) -> Tuple[str, Dict[str, Any], int]:
    """Resolve and canonicalize a verifier configuration into a deterministic key."""
    if isinstance(config, (str, Path)):
        resolved_cfg = load_config(config)
    elif isinstance(config, dict):
        resolved_cfg = validate_config_schema(copy.deepcopy(config))
    elif config is None:
        resolved_cfg = load_config(config_path)
    else:
        raise ValueError("Verifier 'config' must be a dict, config name, or Path.")

    # Deep copy to isolate caller state from registry state
    isolated_cfg = copy.deepcopy(resolved_cfg)
    effective_max_len = (
        int(isolated_cfg.get("claim_processing", {}).get("max_claim_length", max_claim_length))
        if max_claim_length is not None
        else int(isolated_cfg.get("claim_processing", {}).get("max_claim_length", 2000))
    )
    canonical_payload = json.dumps(
        {"config": isolated_cfg, "max_claim_length": effective_max_len},
        sort_keys=True,
        separators=(",", ":"),
        default=str,
    )
    digest = hashlib.sha256(canonical_payload.encode("utf-8")).hexdigest()
    return digest, isolated_cfg, effective_max_len


class VerifierRegistry:
    """Thread-safe registry managing reusable MisinformationVerifier instances.

    - Identical configurations reuse the same MisinformationVerifier instance.
    - Different configurations remain strictly isolated.
    - Failed initializations are never cached.
    - Suitable for FastAPI lifespan startup/shutdown without forcing a global singleton.
    """

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._key_locks: Dict[str, threading.RLock] = {}
        self._instances: Dict[str, Any] = {}

    def _get_key_lock(self, key: str) -> threading.RLock:
        with self._lock:
            lock = self._key_locks.get(key)
            if lock is None:
                lock = threading.RLock()
                self._key_locks[key] = lock
            return lock

    def get_or_create(
        self,
        config: Optional[Union[Dict[str, Any], str, Path]] = None,
        config_path: str = "default",
        max_claim_length: int = 2000,
        preload_models: bool = False,
    ) -> Any:
        """Return an existing verifier for the resolved config or initialize one safely."""
        from src.pipeline.verifier import MisinformationVerifier

        key, isolated_cfg, effective_max_len = _normalize_config_key(
            config=config,
            config_path=config_path,
            max_claim_length=max_claim_length,
        )

        existing = self._instances.get(key)
        if existing is not None:
            if preload_models:
                existing.warm_up()
            return existing

        key_lock = self._get_key_lock(key)
        with key_lock:
            existing = self._instances.get(key)
            if existing is not None:
                if preload_models:
                    existing.warm_up()
                return existing

            verifier = MisinformationVerifier(
                config=isolated_cfg,
                max_claim_length=effective_max_len,
            )
            if preload_models:
                verifier.warm_up()

            self._instances[key] = verifier
            logger.info(f"Registered MisinformationVerifier instance (key={key[:12]}).")
            return verifier

    def remove(
        self,
        config: Optional[Union[Dict[str, Any], str, Path]] = None,
        config_path: str = "default",
        max_claim_length: int = 2000,
    ) -> bool:
        """Remove and close a specific verifier instance if present."""
        key, _, _ = _normalize_config_key(
            config=config,
            config_path=config_path,
            max_claim_length=max_claim_length,
        )
        with self._lock:
            verifier = self._instances.pop(key, None)
            self._key_locks.pop(key, None)
        if verifier is not None and hasattr(verifier, "close"):
            verifier.close()
            return True
        return verifier is not None

    def clear(self) -> None:
        """Close and clear all registered verifier instances."""
        with self._lock:
            instances = list(self._instances.values())
            self._instances.clear()
            self._key_locks.clear()
        for verifier in instances:
            if hasattr(verifier, "close"):
                verifier.close()

    def stats(self) -> Dict[str, Any]:
        """Return registry summary statistics."""
        with self._lock:
            return {
                "registered_verifiers": len(self._instances),
                "keys": [k[:12] for k in sorted(self._instances.keys())],
            }

    def __len__(self) -> int:
        with self._lock:
            return len(self._instances)


default_verifier_registry = VerifierRegistry()


def get_verifier(
    config: Optional[Union[Dict[str, Any], str, Path]] = None,
    config_path: str = "default",
    max_claim_length: int = 2000,
    preload_models: bool = False,
) -> Any:
    """Convenience accessor for the default VerifierRegistry."""
    return default_verifier_registry.get_or_create(
        config=config,
        config_path=config_path,
        max_claim_length=max_claim_length,
        preload_models=preload_models,
    )


def reset_verifier_registry() -> None:
    """Clear the default VerifierRegistry (intended for tests and shutdown cleanup)."""
    default_verifier_registry.clear()
