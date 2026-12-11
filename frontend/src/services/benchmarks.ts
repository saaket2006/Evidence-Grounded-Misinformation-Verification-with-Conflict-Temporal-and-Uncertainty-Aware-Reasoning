import type {
  BenchmarkSuiteKey,
  BenchmarkSuiteResponse,
  BenchmarkSuitesResponse,
  ExpandedBudgetsResponse,
  ExperimentDetailResponse,
  ExperimentIndexItem,
  ExperimentKey,
  ProfilingResponse,
} from '../types/benchmarks';
import type { ApiErrorResponse } from '../types/verification';

export const DEFAULT_BENCHMARK_TIMEOUT_MS = 10_000;

export type FetchLike = typeof fetch;

export interface BenchmarkFetchOptions {
  fetchImpl?: FetchLike;
  timeoutMs?: number;
}

export class BenchmarkApiError extends Error {
  readonly status?: number;
  readonly errorCode: string;
  readonly details?: Record<string, unknown> | null;

  constructor(
    message: string,
    options?: {
      status?: number;
      errorCode?: string;
      details?: Record<string, unknown> | null;
    },
  ) {
    super(message);
    this.name = 'BenchmarkApiError';
    this.status = options?.status;
    this.errorCode = options?.errorCode ?? 'BENCHMARK_FETCH_ERROR';
    this.details = options?.details ?? null;
  }
}

async function parseJsonSafely<T>(resp: Response): Promise<T | null> {
  try {
    return (await resp.json()) as T;
  } catch {
    return null;
  }
}

async function fetchBenchmarkJson<T>(
  url: string,
  options?: BenchmarkFetchOptions,
): Promise<T> {
  const fetchImpl = options?.fetchImpl ?? fetch;
  const timeoutMs = options?.timeoutMs ?? DEFAULT_BENCHMARK_TIMEOUT_MS;
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), timeoutMs);

  try {
    const resp = await fetchImpl(url, {
      method: 'GET',
      headers: { Accept: 'application/json' },
      signal: controller.signal,
    });

    if (!resp.ok) {
      const errBody = await parseJsonSafely<ApiErrorResponse>(resp);
      throw new BenchmarkApiError(
        errBody?.message || `Benchmark API request failed (HTTP ${resp.status}).`,
        {
          status: resp.status,
          errorCode: errBody?.error_code || `HTTP_${resp.status}`,
          details: errBody?.details ?? null,
        },
      );
    }

    const data = await parseJsonSafely<T>(resp);
    if (data === null) {
      throw new BenchmarkApiError(
        `Benchmark API returned a malformed JSON payload from ${url}.`,
        {
          status: resp.status,
          errorCode: 'ARTIFACT_INVALID',
        },
      );
    }
    return data;
  } catch (err) {
    if (err instanceof BenchmarkApiError) {
      throw err;
    }
    if (err instanceof Error && err.name === 'AbortError') {
      throw new BenchmarkApiError(
        `Benchmark API request timed out after ${Math.round(timeoutMs / 1000)}s.`,
        { errorCode: 'TIMEOUT' },
      );
    }
    throw new BenchmarkApiError(
      'Unable to reach the backend benchmark API. Ensure FastAPI is running on port 8000.',
      { errorCode: 'BACKEND_UNAVAILABLE' },
    );
  } finally {
    clearTimeout(timer);
  }
}

export function fetchBenchmarkSuites(
  options?: BenchmarkFetchOptions,
): Promise<BenchmarkSuitesResponse> {
  return fetchBenchmarkJson<BenchmarkSuitesResponse>('/api/benchmarks/suites', options);
}

export function fetchBenchmarkSuite(
  suiteId: BenchmarkSuiteKey,
  options?: BenchmarkFetchOptions,
): Promise<BenchmarkSuiteResponse> {
  return fetchBenchmarkJson<BenchmarkSuiteResponse>(
    `/api/benchmarks/suites/${encodeURIComponent(suiteId)}`,
    options,
  );
}

export function fetchExperimentDetail(
  suiteId: BenchmarkSuiteKey,
  experimentKey: ExperimentKey,
  options?: BenchmarkFetchOptions,
): Promise<ExperimentDetailResponse> {
  return fetchBenchmarkJson<ExperimentDetailResponse>(
    `/api/benchmarks/suites/${encodeURIComponent(suiteId)}/experiments/${encodeURIComponent(experimentKey)}`,
    options,
  );
}

export function fetchExpandedBudgets(
  options?: BenchmarkFetchOptions,
): Promise<ExpandedBudgetsResponse> {
  return fetchBenchmarkJson<ExpandedBudgetsResponse>(
    '/api/benchmarks/research/expanded-budgets',
    options,
  );
}

export function fetchProfilingReport(
  options?: BenchmarkFetchOptions,
): Promise<ProfilingResponse> {
  return fetchBenchmarkJson<ProfilingResponse>(
    '/api/benchmarks/research/profiling',
    options,
  );
}

export interface BenchmarkSuiteBundle {
  suite: BenchmarkSuiteResponse;
  experiments: Partial<Record<ExperimentKey, ExperimentDetailResponse>>;
  experimentErrors: Partial<Record<ExperimentKey, string>>;
}

export async function loadBenchmarkSuiteBundle(
  suiteId: BenchmarkSuiteKey,
  options?: BenchmarkFetchOptions,
): Promise<BenchmarkSuiteBundle> {
  const suite = await fetchBenchmarkSuite(suiteId, options);
  const experiments: Partial<Record<ExperimentKey, ExperimentDetailResponse>> = {};
  const experimentErrors: Partial<Record<ExperimentKey, string>> = {};

  await Promise.all(
    suite.experiments.map(async (item: ExperimentIndexItem) => {
      if (item.status === 'unavailable' || item.status === 'invalid') {
        experimentErrors[item.experiment_key] =
          item.note ||
          `Experiment '${item.experiment_key}' artifact is ${item.status} (${item.integrity.status}).`;
        return;
      }

      try {
        const detail = await fetchExperimentDetail(suiteId, item.experiment_key, options);
        experiments[item.experiment_key] = detail;
      } catch (err) {
        experimentErrors[item.experiment_key] =
          err instanceof Error ? err.message : `Failed to load experiment '${item.experiment_key}'.`;
      }
    }),
  );

  return {
    suite,
    experiments,
    experimentErrors,
  };
}

export interface ResearchBundle {
  expandedBudgets: ExpandedBudgetsResponse | null;
  expandedBudgetsError: string | null;
  profiling: ProfilingResponse | null;
  profilingError: string | null;
}

export async function loadResearchBundle(
  options?: BenchmarkFetchOptions,
): Promise<ResearchBundle> {
  const [budgetsRes, profilingRes] = await Promise.allSettled([
    fetchExpandedBudgets(options),
    fetchProfilingReport(options),
  ]);

  return {
    expandedBudgets: budgetsRes.status === 'fulfilled' ? budgetsRes.value : null,
    expandedBudgetsError:
      budgetsRes.status === 'rejected'
        ? budgetsRes.reason instanceof Error
          ? budgetsRes.reason.message
          : 'Failed to load expanded budget evaluation.'
        : null,
    profiling: profilingRes.status === 'fulfilled' ? profilingRes.value : null,
    profilingError:
      profilingRes.status === 'rejected'
        ? profilingRes.reason instanceof Error
          ? profilingRes.reason.message
          : 'Failed to load diagnostic profiling report.'
        : null,
  };
}
