"""FastAPI application factory, exception handlers, and lifespan management."""

from contextlib import asynccontextmanager
import anyio
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from src.api.dependencies import (
    DEFAULT_MAX_CONCURRENT_VERIFICATIONS,
    DEFAULT_SEMAPHORE_WAIT_TIMEOUT_S,
    DEFAULT_SHUTDOWN_DRAIN_TIMEOUT_S,
    drain_concurrency_guard,
    get_cors_origins,
    init_concurrency_guard,
)
from src.api.benchmark_routes import benchmark_router
from src.api.routes import router
from src.api.schemas import ApiErrorResponse
from src.evaluation.artifacts import ArtifactError
from src.pipeline.lifecycle import (
    ModelLoadError,
    get_verifier,
    reset_model_cache,
    reset_verifier_registry,
)
from src.pipeline.verifier import ClaimValidationError
from src.utils.config import ConfigurationError
from src.utils.logging import logger


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize default verifier on startup and release shared resources on shutdown."""
    app.state.shutting_down = False
    app.state.default_verifier_status = "initializing"
    app.state.readiness_message = None

    try:
        get_verifier(config_path="default", preload_models=True)
        app.state.default_verifier_status = "ready"
        logger.info("FastAPI lifespan startup: default verifier is ready.")
    except Exception:
        app.state.default_verifier_status = "failed"
        app.state.readiness_message = (
            "Default verifier initialization failed; verify local model cache or offline settings."
        )
        logger.exception("FastAPI lifespan startup: default verifier initialization failed.")

    try:
        yield
    finally:
        app.state.shutting_down = True
        app.state.default_verifier_status = "shutting_down"
        app.state.readiness_message = "Verification service is shutting down."
        drained = await anyio.to_thread.run_sync(drain_concurrency_guard, app)
        if not drained:
            logger.warning(
                "FastAPI lifespan shutdown: timed out after %.2fs waiting for %d active verification slot(s); "
                "skipping registry and model-cache cleanup to avoid invalidating in-flight inference.",
                getattr(app.state, "shutdown_drain_timeout_s", DEFAULT_SHUTDOWN_DRAIN_TIMEOUT_S),
                getattr(app.state, "verify_max_concurrent", DEFAULT_MAX_CONCURRENT_VERIFICATIONS),
            )
        else:
            reset_verifier_registry()
            reset_model_cache()
            logger.info("FastAPI lifespan shutdown: verifier registry and model cache cleared.")


def _register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(ClaimValidationError)
    async def handle_claim_validation_error(_: Request, exc: ClaimValidationError):
        err = ApiErrorResponse(
            error_code="VALIDATION_ERROR",
            message=str(exc),
            details={"field": "claim"},
        )
        return JSONResponse(status_code=400, content=err.model_dump())

    @app.exception_handler(ConfigurationError)
    async def handle_configuration_error(_: Request, exc: ConfigurationError):
        err = ApiErrorResponse(
            error_code="INVALID_CONFIGURATION",
            message=str(exc),
            details={"field": "profile"},
        )
        return JSONResponse(status_code=400, content=err.model_dump())

    @app.exception_handler(RequestValidationError)
    async def handle_request_validation_error(_: Request, exc: RequestValidationError):
        fields = [
            ".".join(str(loc) for loc in err.get("loc", []) if loc != "body")
            for err in exc.errors()
        ]
        err = ApiErrorResponse(
            error_code="VALIDATION_ERROR",
            message="Request payload failed schema validation.",
            details={"fields": fields},
        )
        return JSONResponse(status_code=422, content=err.model_dump())

    @app.exception_handler(ModelLoadError)
    async def handle_model_load_error(_: Request, exc: ModelLoadError):
        logger.exception("Model initialization failed during API request: %s", exc)
        err = ApiErrorResponse(
            error_code="SERVICE_UNAVAILABLE",
            message="Required verification model could not be initialized.",
            details={"reason": "model_unavailable"},
        )
        return JSONResponse(status_code=503, content=err.model_dump())

    @app.exception_handler(ArtifactError)
    async def handle_artifact_error(_: Request, exc: ArtifactError):
        err = ApiErrorResponse(
            error_code=exc.error_code,
            message=exc.message,
            details=exc.details,
        )
        return JSONResponse(status_code=exc.status_code, content=err.model_dump())

    @app.exception_handler(Exception)
    async def handle_unexpected_error(_: Request, exc: Exception):
        logger.exception("Unhandled error during API request: %s", exc)
        err = ApiErrorResponse(
            error_code="INTERNAL_ERROR",
            message="An internal verification error occurred.",
            details=None,
        )
        return JSONResponse(status_code=500, content=err.model_dump())


def create_app(
    max_concurrent_verifications: int = DEFAULT_MAX_CONCURRENT_VERIFICATIONS,
    verify_wait_timeout_s: float = DEFAULT_SEMAPHORE_WAIT_TIMEOUT_S,
    shutdown_drain_timeout_s: float = DEFAULT_SHUTDOWN_DRAIN_TIMEOUT_S,
) -> FastAPI:
    """Create and configure the FastAPI application."""
    app = FastAPI(
        title="Misinformation Verification API",
        version="0.1.0",
        description="Evidence-grounded misinformation verification API.",
        lifespan=lifespan,
    )

    init_concurrency_guard(
        app,
        max_concurrent=max_concurrent_verifications,
        wait_timeout_s=verify_wait_timeout_s,
        shutdown_drain_timeout_s=shutdown_drain_timeout_s,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=get_cors_origins(),
        allow_credentials=False,
        allow_methods=["GET", "POST", "OPTIONS"],
        allow_headers=["Content-Type", "Accept"],
    )

    _register_exception_handlers(app)
    app.include_router(router)
    app.include_router(benchmark_router)
    return app


app = create_app()
