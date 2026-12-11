"""Read-only FastAPI routes for benchmark suites, experiment details, and research artifacts."""

from fastapi import APIRouter

from src.api.benchmark_schemas import (
    BenchmarkSuiteResponse,
    BenchmarkSuitesResponse,
    ExpandedBudgetsResponse,
    ExperimentDetailResponse,
    ProfilingResponse,
)
from src.api.schemas import ApiErrorResponse
from src.evaluation.artifacts import (
    list_benchmark_suites,
    load_benchmark_experiment,
    load_benchmark_suite,
    load_expanded_budgets,
    load_profiling_report,
)

benchmark_router = APIRouter(prefix="/api/benchmarks", tags=["benchmarks"])


@benchmark_router.get(
    "/suites",
    response_model=BenchmarkSuitesResponse,
    responses={
        500: {"model": ApiErrorResponse},
        503: {"model": ApiErrorResponse},
    },
)
def get_benchmark_suites() -> BenchmarkSuitesResponse:
    """List primary benchmark suites with metadata and artifact availability."""
    return list_benchmark_suites()


@benchmark_router.get(
    "/suites/{suite_id}",
    response_model=BenchmarkSuiteResponse,
    responses={
        404: {"model": ApiErrorResponse},
        500: {"model": ApiErrorResponse},
        503: {"model": ApiErrorResponse},
    },
)
def get_benchmark_suite(suite_id: str) -> BenchmarkSuiteResponse:
    """Return summary comparison table, experiment index, and integrity for a suite."""
    return load_benchmark_suite(suite_id)


@benchmark_router.get(
    "/suites/{suite_id}/experiments/{experiment_key}",
    response_model=ExperimentDetailResponse,
    responses={
        404: {"model": ApiErrorResponse},
        500: {"model": ApiErrorResponse},
        503: {"model": ApiErrorResponse},
    },
)
def get_benchmark_experiment(suite_id: str, experiment_key: str) -> ExperimentDetailResponse:
    """Return full metrics, per-claim records, provenance, and integrity for an experiment."""
    return load_benchmark_experiment(suite_id, experiment_key)


@benchmark_router.get(
    "/research/expanded-budgets",
    response_model=ExpandedBudgetsResponse,
    responses={
        500: {"model": ApiErrorResponse},
        503: {"model": ApiErrorResponse},
    },
)
def get_expanded_budgets() -> ExpandedBudgetsResponse:
    """Return exploratory passage-budget evaluation results and manifest provenance."""
    return load_expanded_budgets()


@benchmark_router.get(
    "/research/profiling",
    response_model=ProfilingResponse,
    responses={
        500: {"model": ApiErrorResponse},
        503: {"model": ApiErrorResponse},
    },
)
def get_profiling_report() -> ProfilingResponse:
    """Return diagnostic pipeline latency/memory profiling and manifest provenance."""
    return load_profiling_report()
