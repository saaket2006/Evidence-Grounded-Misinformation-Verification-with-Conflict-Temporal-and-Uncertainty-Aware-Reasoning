import assert from 'node:assert/strict';
import test from 'node:test';

import {
  fetchConfigurations,
  fetchHealthStatus,
  MAX_CLAIM_LENGTH,
  submitClaimForVerification,
} from './verificationClient.ts';

function jsonResponse(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  });
}

test('submitClaimForVerification sends expected payload and maps nested result', async () => {
  let capturedUrl = '';
  let capturedBody: Record<string, unknown> = {};

  const mockFetch: typeof fetch = async (input, init) => {
    capturedUrl = String(input);
    capturedBody = JSON.parse(String(init?.body ?? '{}'));
    return jsonResponse({
      profile: 'expanded',
      processing_time_ms: 4123.5,
      result: {
        claim: 'The Earth orbits the Sun.',
        verdict: 'SUPPORTED',
        confidence: 0.91,
        uncertainty: 0.09,
        conflict_detected: false,
        subclaims: [],
        evidence: [
          {
            id: 'doc1#0',
            doc_id: null,
            text: 'Earth orbits the Sun.',
            source: null,
            published_date: null,
            retrieval_score: 0.9,
            relevance_score: 0.95,
            nli_label: null,
            nli_score: null,
            nli_probs: {},
            temporal_validity: null,
            temporal_notes: null,
          },
        ],
        reasoning: 'Supported by evidence.',
        metadata: {},
      },
    });
  };

  const res = await submitClaimForVerification('  The Earth orbits the Sun.  ', 'expanded', {
    fetchImpl: mockFetch,
  });

  assert.equal(capturedUrl, '/api/verify');
  assert.deepEqual(capturedBody, { claim: 'The Earth orbits the Sun.', profile: 'expanded' });
  assert.equal(res.ok, true);
  assert.equal(res.profile, 'expanded');
  assert.equal(res.processingTimeMs, 4123.5);
  assert.equal(res.result?.verdict, 'SUPPORTED');
  assert.equal(res.result?.evidence.length, 1);
  assert.equal(res.result?.evidence[0].published_date, null);
});

test('fetchConfigurations excludes baseline and handles failures explicitly', async () => {
  const okFetch: typeof fetch = async () =>
    jsonResponse({
      default_profile: 'default',
      profiles: [
        {
          id: 'default',
          label: 'Default',
          description: 'Standard',
          category: 'standard',
          user_facing: true,
          retrieval_enabled: true,
          retrieval_mode: 'hybrid',
          uncertainty_enabled: true,
          llm_enabled: false,
          max_claim_length: 2000,
        },
        {
          id: 'expanded',
          label: 'Expanded',
          description: 'Advanced',
          category: 'advanced',
          user_facing: true,
          retrieval_enabled: true,
          retrieval_mode: 'hybrid',
          uncertainty_enabled: true,
          llm_enabled: false,
          max_claim_length: 2000,
          warning: 'Higher latency (~4-5s/claim).',
        },
        {
          id: 'controlled',
          label: 'Controlled',
          description: 'Experimental',
          category: 'experimental',
          user_facing: true,
          retrieval_enabled: true,
          retrieval_mode: 'hybrid',
          uncertainty_enabled: true,
          llm_enabled: false,
          max_claim_length: 2000,
          warning: 'Experimental corpus.',
        },
        {
          id: 'baseline',
          label: 'Baseline',
          description: 'Diagnostic',
          category: 'diagnostic',
          user_facing: false,
          retrieval_enabled: false,
          retrieval_mode: 'bm25',
          uncertainty_enabled: false,
          llm_enabled: false,
          max_claim_length: 2000,
        },
      ],
    });

  const ok = await fetchConfigurations(okFetch);
  assert.equal(ok.ok, true);
  assert.deepEqual(
    ok.profiles.map((p) => p.id),
    ['default', 'expanded', 'controlled'],
  );

  const failHttp = await fetchConfigurations(async () => jsonResponse({}, 500));
  assert.equal(failHttp.ok, false);
  assert.equal(failHttp.profiles.length, 0);

  const failNet = await fetchConfigurations(async () => {
    throw new TypeError('Failed to fetch');
  });
  assert.equal(failNet.ok, false);
  assert.equal(failNet.errorCode, 'BACKEND_UNAVAILABLE');
});

test('submitClaimForVerification validates claims locally and maps backend error codes', async () => {
  let fetchCalled = false;
  const neverFetch: typeof fetch = async () => {
    fetchCalled = true;
    return jsonResponse({});
  };

  const empty = await submitClaimForVerification('   ', 'default', { fetchImpl: neverFetch });
  assert.equal(empty.ok, false);
  assert.equal(empty.errorCode, 'VALIDATION_ERROR');
  assert.equal(fetchCalled, false);

  const tooLong = await submitClaimForVerification('a'.repeat(MAX_CLAIM_LENGTH + 1), 'default', {
    fetchImpl: neverFetch,
  });
  assert.equal(tooLong.ok, false);
  assert.equal(tooLong.errorCode, 'VALIDATION_ERROR');
  assert.equal(fetchCalled, false);

  const invalidCfg = await submitClaimForVerification('Valid claim.', 'controlled', {
    fetchImpl: async () =>
      jsonResponse({ error_code: 'INVALID_CONFIGURATION', message: 'Disallowed profile.' }, 400),
  });
  assert.equal(invalidCfg.errorCode, 'INVALID_CONFIGURATION');

  const busy = await submitClaimForVerification('Valid claim.', 'default', {
    fetchImpl: async () =>
      jsonResponse(
        { error_code: 'SERVICE_UNAVAILABLE', message: 'Busy', details: { reason: 'capacity_exhausted' } },
        503,
      ),
  });
  assert.equal(busy.errorCode, 'CAPACITY_EXHAUSTED');

  const notReady = await submitClaimForVerification('Valid claim.', 'default', {
    fetchImpl: async () =>
      jsonResponse(
        { error_code: 'SERVICE_UNAVAILABLE', message: 'Not ready', details: { reason: 'not_ready' } },
        503,
      ),
  });
  assert.equal(notReady.errorCode, 'BACKEND_NOT_READY');

  const internal = await submitClaimForVerification('Valid claim.', 'default', {
    fetchImpl: async () =>
      jsonResponse({ error_code: 'INTERNAL_ERROR', message: 'An internal verification error occurred.' }, 500),
  });
  assert.equal(internal.errorCode, 'INTERNAL_ERROR');

  const offline = await submitClaimForVerification('Valid claim.', 'default', {
    fetchImpl: async () => {
      throw new TypeError('connect ECONNREFUSED');
    },
  });
  assert.equal(offline.errorCode, 'BACKEND_UNAVAILABLE');
});

test('submitClaimForVerification handles client timeout without claiming inference cancellation', async () => {
  const slowFetch: typeof fetch = (_input, init) =>
    new Promise((_resolve, reject) => {
      init?.signal?.addEventListener('abort', () => {
        const err = new Error('The operation was aborted');
        err.name = 'AbortError';
        reject(err);
      });
    });

  const timedOut = await submitClaimForVerification('Valid claim.', 'expanded', {
    fetchImpl: slowFetch,
    timeoutMs: 25,
  });
  assert.equal(timedOut.ok, false);
  assert.equal(timedOut.errorCode, 'VERIFICATION_TIMEOUT');
  assert.match(timedOut.errorMessage ?? '', /not cancelled automatically/i);
});

test('fetchHealthStatus distinguishes unreachable vs alive-not-ready vs ready', async () => {
  const unreachable = await fetchHealthStatus(async () => {
    throw new TypeError('ECONNREFUSED');
  });
  assert.equal(unreachable.processAlive, false);
  assert.equal(unreachable.ready, false);

  const notReady = await fetchHealthStatus(async (input) => {
    if (String(input).endsWith('/live')) return jsonResponse({ status: 'alive' }, 200);
    return jsonResponse(
      {
        status: 'not_ready',
        ready: false,
        default_verifier_status: 'failed',
        offline_mode: true,
        device_cuda_available: false,
        registered_verifiers: 0,
        cached_models: 0,
        message: 'Default verifier initialization failed.',
      },
      503,
    );
  });
  assert.equal(notReady.processAlive, true);
  assert.equal(notReady.ready, false);
  assert.equal(notReady.defaultVerifierStatus, 'failed');

  const ready = await fetchHealthStatus(async (input) => {
    if (String(input).endsWith('/live')) return jsonResponse({ status: 'alive' }, 200);
    return jsonResponse(
      {
        status: 'ready',
        ready: true,
        default_verifier_status: 'ready',
        offline_mode: true,
        device_cuda_available: true,
        registered_verifiers: 1,
        cached_models: 3,
        message: null,
      },
      200,
    );
  });
  assert.equal(ready.processAlive, true);
  assert.equal(ready.ready, true);
});
