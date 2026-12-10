"""Pydantic schemas for the Phase 4.2/4.3 FastAPI application."""

from typing import Any, Dict, List, Literal, Optional
from pydantic import BaseModel, ConfigDict, Field

from src.pipeline.schema import VerificationResult


class ApiErrorResponse(BaseModel):
    """Normalized API error envelope."""

    error_code: str = Field(..., description="Machine-readable error classification code")
    message: str = Field(..., description="Sanitized human-readable error message")
    details: Optional[Dict[str, Any]] = Field(default=None, description="Optional structured error metadata")


class VerifyRequest(BaseModel):
    """Request payload for POST /api/verify."""

    model_config = ConfigDict(extra="forbid")

    claim: str = Field(..., description="Textual claim to verify (1-2000 characters after trimming)")
    profile: str = Field(
        default="default",
        description="User-facing verification profile (default, expanded, or controlled)",
    )


class VerifyApiResponse(BaseModel):
    """Response payload for POST /api/verify."""

    profile: str = Field(..., description="Executed configuration profile")
    processing_time_ms: float = Field(..., description="End-to-end verification latency in milliseconds")
    result: VerificationResult = Field(..., description="Grounded verification result")


class LivenessResponse(BaseModel):
    """Process liveness response."""

    status: Literal["alive"] = "alive"


class ReadinessResponse(BaseModel):
    """Application readiness response."""

    status: Literal["ready", "not_ready"]
    ready: bool
    default_verifier_status: Literal["initializing", "ready", "failed", "shutting_down"]
    offline_mode: bool
    device_cuda_available: bool
    registered_verifiers: int
    cached_models: int
    message: Optional[str] = None


ProfileClassification = Literal["standard", "advanced", "experimental", "diagnostic"]


class ProfileMetadata(BaseModel):
    """Public metadata for a registered verification configuration profile."""

    id: str
    label: str
    description: str
    category: ProfileClassification
    user_facing: bool
    retrieval_enabled: bool
    retrieval_mode: str
    uncertainty_enabled: bool
    llm_enabled: bool
    max_claim_length: int
    latency_note: Optional[str] = None
    warning: Optional[str] = None


class ConfigurationsResponse(BaseModel):
    """Response listing registered configuration profiles and exposure classifications."""

    default_profile: str = "default"
    profiles: List[ProfileMetadata]
