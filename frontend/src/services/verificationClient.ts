import type {
  ApiErrorResponse,
  ConfigurationsApiResponse,
  ProfileMetadata,
  ReadinessApiResponse,
  UserFacingProfileId,
  VerificationResult,
  VerifyApiResponse,
} from '../types/verification';

export const DEFAULT_VERIFY_TIMEOUT_MS = 35_000;
export const DEFAULT_CONTROL_TIMEOUT_MS = 5_000;
export const MAX_CLAIM_LENGTH = 2000;

export type VerifyErrorCode =
  | 'VALIDATION_ERROR'
  | 'INVALID_CONFIGURATION'
  | 'BACKEND_UNAVAILABLE'
  | 'BACKEND_NOT_READY'
  | 'CAPACITY_EXHAUSTED'
  | 'SERVICE_UNAVAILABLE'
  | 'VERIFICATION_TIMEOUT'
  | 'INTERNAL_ERROR';

export interface VerifyResponse {
  ok: boolean;
  profile?: UserFacingProfileId;
  processingTimeMs?: number;
  result?: VerificationResult;
  errorCode?: VerifyErrorCode;
  errorMessage?: string;
}

export interface HealthStatus {
  processAlive: boolean;
  ready: boolean;
  defaultVerifierStatus: ReadinessApiResponse['default_verifier_status'] | 'unreachable';
  offlineMode?: boolean;
  deviceCudaAvailable?: boolean;
  message?: string | null;
}

export interface ConfigurationsResult {
  ok: boolean;
  defaultProfile?: UserFacingProfileId;
  profiles: ProfileMetadata[];
  errorCode?: 'BACKEND_UNAVAILABLE' | 'INTERNAL_ERROR';
  errorMessage?: string;
}

export type FetchLike = typeof fetch;

async function parseJsonSafely<T>(resp: Response): Promise<T | null> {
  try {
    return (await resp.json()) as T;
  } catch {
    return null;
  }
}

function isUserFacingProfile(p: ProfileMetadata): boolean {
  return p.user_facing === true && p.id !== 'baseline';
}

export async function fetchHealthStatus(
  fetchImpl: FetchLike = fetch,
  timeoutMs: number = DEFAULT_CONTROL_TIMEOUT_MS,
): Promise<HealthStatus> {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), timeoutMs);
  try {
    const liveResp = await fetchImpl('/api/health/live', {
      method: 'GET',
      headers: { Accept: 'application/json' },
      signal: controller.signal,
    });
    if (!liveResp.ok) {
      return {
        processAlive: false,
        ready: false,
        defaultVerifierStatus: 'unreachable',
        message: 'Backend API process is not responding.',
      };
    }

    const readyResp = await fetchImpl('/api/health/ready', {
      method: 'GET',
      headers: { Accept: 'application/json' },
      signal: controller.signal,
    });
    const readyData = await parseJsonSafely<ReadinessApiResponse>(readyResp);
    if (!readyData) {
      return {
        processAlive: true,
        ready: false,
        defaultVerifierStatus: 'failed',
        message: 'Backend returned an invalid readiness payload.',
      };
    }

    return {
      processAlive: true,
      ready: readyResp.ok && readyData.ready === true,
      defaultVerifierStatus: readyData.default_verifier_status,
      offlineMode: readyData.offline_mode,
      deviceCudaAvailable: readyData.device_cuda_available,
      message: readyData.message ?? null,
    };
  } catch {
    return {
      processAlive: false,
      ready: false,
      defaultVerifierStatus: 'unreachable',
      message: 'Backend verification server is unreachable. Start FastAPI on port 8000 to run live verification.',
    };
  } finally {
    clearTimeout(timer);
  }
}

export async function fetchConfigurations(
  fetchImpl: FetchLike = fetch,
  timeoutMs: number = DEFAULT_CONTROL_TIMEOUT_MS,
): Promise<ConfigurationsResult> {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), timeoutMs);
  try {
    const resp = await fetchImpl('/api/configurations', {
      method: 'GET',
      headers: { Accept: 'application/json' },
      signal: controller.signal,
    });

    if (!resp.ok) {
      return {
        ok: false,
        profiles: [],
        errorCode: 'INTERNAL_ERROR',
        errorMessage: `Backend failed to return verification profiles (HTTP ${resp.status}).`,
      };
    }

    const data = await parseJsonSafely<ConfigurationsApiResponse>(resp);
    if (!data || !Array.isArray(data.profiles)) {
      return {
        ok: false,
        profiles: [],
        errorCode: 'INTERNAL_ERROR',
        errorMessage: 'Backend returned a malformed configurations response.',
      };
    }

    const userFacing = data.profiles.filter(isUserFacingProfile);
    return {
      ok: true,
      defaultProfile: (data.default_profile as UserFacingProfileId) || 'default',
      profiles: userFacing,
    };
  } catch {
    return {
      ok: false,
      profiles: [],
      errorCode: 'BACKEND_UNAVAILABLE',
      errorMessage: 'Unable to load verification profiles because the backend API is unreachable.',
    };
  } finally {
    clearTimeout(timer);
  }
}

export async function submitClaimForVerification(
  claim: string,
  profile: UserFacingProfileId,
  options?: {
    fetchImpl?: FetchLike;
    timeoutMs?: number;
  },
): Promise<VerifyResponse> {
  const trimmed = claim.trim();
  if (!trimmed) {
    return {
      ok: false,
      errorCode: 'VALIDATION_ERROR',
      errorMessage: 'Enter a textual claim before running verification.',
    };
  }
  if (trimmed.length > MAX_CLAIM_LENGTH) {
    return {
      ok: false,
      errorCode: 'VALIDATION_ERROR',
      errorMessage: `Claim exceeds the ${MAX_CLAIM_LENGTH.toLocaleString()}-character input limit.`,
    };
  }

  const fetchImpl = options?.fetchImpl ?? fetch;
  const timeoutMs = options?.timeoutMs ?? DEFAULT_VERIFY_TIMEOUT_MS;
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), timeoutMs);

  try {
    const resp = await fetchImpl('/api/verify', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        Accept: 'application/json',
      },
      body: JSON.stringify({ claim: trimmed, profile }),
      signal: controller.signal,
    });

    if (resp.ok) {
      const data = await parseJsonSafely<VerifyApiResponse>(resp);
      if (!data || !data.result) {
        return {
          ok: false,
          errorCode: 'INTERNAL_ERROR',
          errorMessage: 'Backend returned an invalid verification payload.',
        };
      }
      return {
        ok: true,
        profile: data.profile,
        processingTimeMs: data.processing_time_ms,
        result: data.result,
      };
    }

    const errBody = await parseJsonSafely<ApiErrorResponse>(resp);
    const serverCode = errBody?.error_code;
    const serverMsg = errBody?.message;
    const reason = typeof errBody?.details?.reason === 'string' ? errBody.details.reason : undefined;

    if (resp.status === 400 || resp.status === 422) {
      if (serverCode === 'INVALID_CONFIGURATION') {
        return {
          ok: false,
          errorCode: 'INVALID_CONFIGURATION',
          errorMessage: serverMsg || 'Selected verification profile is invalid or not permitted.',
        };
      }
      return {
        ok: false,
        errorCode: 'VALIDATION_ERROR',
        errorMessage: serverMsg || 'Submitted claim failed backend validation.',
      };
    }

    if (resp.status === 503) {
      if (reason === 'capacity_exhausted') {
        return {
          ok: false,
          errorCode: 'CAPACITY_EXHAUSTED',
          errorMessage:
            serverMsg || 'Verification service is currently busy processing another claim. Please retry shortly.',
        };
      }
      if (reason === 'not_ready' || reason === 'shutting_down') {
        return {
          ok: false,
          errorCode: 'BACKEND_NOT_READY',
          errorMessage: serverMsg || 'Backend verification models are not ready yet.',
        };
      }
      return {
        ok: false,
        errorCode: 'SERVICE_UNAVAILABLE',
        errorMessage: serverMsg || 'Verification service is temporarily unavailable.',
      };
    }

    return {
      ok: false,
      errorCode: 'INTERNAL_ERROR',
      errorMessage: serverMsg || `Unexpected server error (HTTP ${resp.status}).`,
    };
  } catch (err) {
    if (err instanceof Error && err.name === 'AbortError') {
      const seconds = Math.round(timeoutMs / 1000);
      return {
        ok: false,
        errorCode: 'VERIFICATION_TIMEOUT',
        errorMessage: `Request timed out after ${seconds}s while waiting for a response. Backend inference is not cancelled automatically; wait briefly before submitting another request.`,
      };
    }
    return {
      ok: false,
      errorCode: 'BACKEND_UNAVAILABLE',
      errorMessage: 'Unable to reach the FastAPI backend. Ensure the API server is running on port 8000.',
    };
  } finally {
    clearTimeout(timer);
  }
}
