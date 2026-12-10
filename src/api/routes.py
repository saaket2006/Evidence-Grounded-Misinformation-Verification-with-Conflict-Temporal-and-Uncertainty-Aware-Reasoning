"""FastAPI routes for health, configurations, and claim verification."""

import threading
import time
from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
import torch

from src.api.dependencies import (
    DEFAULT_SEMAPHORE_WAIT_TIMEOUT_S,
    build_configurations_response,
    validate_verify_profile,
)
from src.api.schemas import (
    ApiErrorResponse,
    ConfigurationsResponse,
    LivenessResponse,
    ReadinessResponse,
    VerifyApiResponse,
    VerifyRequest,
)
from src.pipeline.lifecycle import (
    default_verifier_registry,
    get_verifier,
    is_offline_mode,
    shared_model_cache,
)
from src.pipeline.verifier import validate_claim

router = APIRouter(prefix="/api", tags=["system"])


@router.get("/health/live", response_model=LivenessResponse)
def health_live() -> LivenessResponse:
    """Liveness probe: returns 200 whenever the API process is responsive."""
    return LivenessResponse(status="alive")


@router.get("/health/ready", response_model=ReadinessResponse)
def health_ready(request: Request):
    """Readiness probe: returns 200 only when the default verifier is initialized."""
    verifier_status = getattr(request.app.state, "default_verifier_status", "initializing")
    readiness_msg = getattr(request.app.state, "readiness_message", None)
    ready = verifier_status == "ready"

    registry_stats = default_verifier_registry.stats()
    cache_stats = shared_model_cache.stats()

    payload = ReadinessResponse(
        status="ready" if ready else "not_ready",
        ready=ready,
        default_verifier_status=verifier_status,
        offline_mode=is_offline_mode(),
        device_cuda_available=torch.cuda.is_available(),
        registered_verifiers=int(registry_stats["registered_verifiers"]),
        cached_models=int(cache_stats["cached_models"]),
        message=None if ready else (readiness_msg or "Default verifier initialization is incomplete."),
    )
    if not ready:
        return JSONResponse(status_code=503, content=payload.model_dump())
    return payload


@router.get("/configurations", response_model=ConfigurationsResponse)
def get_configurations() -> ConfigurationsResponse:
    """Return registered verification profiles with user-facing exposure classifications."""
    return build_configurations_response()


@router.post(
    "/verify",
    response_model=VerifyApiResponse,
    responses={
        400: {"model": ApiErrorResponse},
        422: {"model": ApiErrorResponse},
        503: {"model": ApiErrorResponse},
        500: {"model": ApiErrorResponse},
    },
)
def verify_claim(payload: VerifyRequest, request: Request):
    """Verify a textual claim synchronously under a bounded concurrency semaphore."""
    if getattr(request.app.state, "shutting_down", False):
        err = ApiErrorResponse(
            error_code="SERVICE_UNAVAILABLE",
            message="Verification service is shutting down.",
            details={"reason": "shutting_down"},
        )
        return JSONResponse(status_code=503, content=err.model_dump())

    verifier_status = getattr(request.app.state, "default_verifier_status", "initializing")
    if verifier_status != "ready":
        err = ApiErrorResponse(
            error_code="SERVICE_UNAVAILABLE",
            message="Verification service is not ready.",
            details={"reason": "not_ready", "default_verifier_status": verifier_status},
        )
        return JSONResponse(status_code=503, content=err.model_dump())

    profile = validate_verify_profile(payload.profile)
    cleaned_claim = validate_claim(payload.claim)

    semaphore: threading.Semaphore = request.app.state.verify_semaphore
    wait_timeout_s = float(
        getattr(request.app.state, "verify_wait_timeout_s", DEFAULT_SEMAPHORE_WAIT_TIMEOUT_S)
    )

    if not semaphore.acquire(timeout=wait_timeout_s):
        err = ApiErrorResponse(
            error_code="SERVICE_UNAVAILABLE",
            message="Verification capacity is currently exhausted; please retry shortly.",
            details={"reason": "capacity_exhausted"},
        )
        return JSONResponse(status_code=503, content=err.model_dump())

    try:
        if getattr(request.app.state, "shutting_down", False):
            err = ApiErrorResponse(
                error_code="SERVICE_UNAVAILABLE",
                message="Verification service is shutting down.",
                details={"reason": "shutting_down"},
            )
            return JSONResponse(status_code=503, content=err.model_dump())

        t0 = time.perf_counter()
        verifier = get_verifier(config_path=profile, preload_models=True)
        result = verifier.verify(cleaned_claim)
        elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        return VerifyApiResponse(
            profile=profile,
            processing_time_ms=elapsed_ms,
            result=result,
        )
    finally:
        semaphore.release()
