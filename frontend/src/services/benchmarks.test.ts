import assert from 'node:assert/strict';
import test from 'node:test';

import {
  BenchmarkApiError,
  fetchBenchmarkSuite,
  fetchBenchmarkSuites,
  fetchExpandedBudgets,
  fetchExperimentDetail,
  fetchProfilingReport,
  loadBenchmarkSuiteBundle,
  loadResearchBundle,
} from './benchmarks.ts';

function jsonResponse(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  });
}

const VALID_INTEGRITY = {
  artifact_id: 'fever/full_system',
  relative_path: 'results/full_system.json',
  status: 'valid',
  actual_sha256: 'abc123def456',
  expected_sha256: 'abc123def456',
  hash_verified: true,
  byte_size: 2048,
};

const VALID_PROVENANCE = {
  recorded_in_sidecar: true,
  config_profile: 'default',
  dataset_split: 'test',
  generating_script: 'scripts/evaluate.py',
  evaluation_timestamp: null,
  git_commit: null,
  corpus_sha256_at_run_time: null,
  index_hashes_at_run_time: null,
  environment: null,
  missing_provenance_fields: ['evaluation_timestamp', 'git_commit'],
};

test('fetchBenchmarkSuites and fetchBenchmarkSuite call /api/benchmarks/* endpoints', async () => {
  const urls: string[] = [];
  const mockFetch: typeof fetch = async (input) => {
    const url = String(input);
    urls.push(url);
    if (url === '/api/benchmarks/suites') {
      return jsonResponse({
        suites: [
          {
            suite_id: 'fever',
            title: 'Authentic FEVER Held-Out Benchmark (N = 60)',
            description: 'FEVER',
            dataset_path: 'data/processed/test.jsonl',
            corpus_info: '100 authentic Wikipedia abstracts (22.5% in-corpus coverage)',
            num_claims: 60,
            is_synthetic: false,
            ece_bins: 5,
            available_experiments: 4,
            total_experiments: 5,
          },
        ],
      });
    }
    return jsonResponse({
      suite_id: 'fever',
      title: 'Authentic FEVER Held-Out Benchmark (N = 60)',
      description: 'FEVER',
      dataset_path: 'data/processed/test.jsonl',
      corpus_info: '100 authentic Wikipedia abstracts (22.5% in-corpus coverage)',
      num_claims: 60,
      is_synthetic: false,
      ece_bins: 5,
      summary: [],
      summary_integrity: VALID_INTEGRITY,
      experiments: [],
    });
  };

  const suites = await fetchBenchmarkSuites({ fetchImpl: mockFetch });
  assert.equal(suites.suites.length, 1);
  assert.equal(suites.suites[0].suite_id, 'fever');

  const suite = await fetchBenchmarkSuite('fever', { fetchImpl: mockFetch });
  assert.equal(suite.num_claims, 60);
  assert.equal(suite.summary_integrity.hash_verified, true);
  assert.deepEqual(urls, ['/api/benchmarks/suites', '/api/benchmarks/suites/fever']);
});

test('fetchExperimentDetail preserves NOT_EVALUATED null metrics for llm_assisted', async () => {
  let capturedUrl = '';
  const mockFetch: typeof fetch = async (input) => {
    capturedUrl = String(input);
    return jsonResponse({
      suite_id: 'fever',
      experiment_key: 'llm_assisted',
      name: 'Experiment E: LLM-Assisted',
      num_claims: 60,
      llm_status: 'NOT_EVALUATED',
      llm_calls_succeeded: 0,
      note: 'No live LLM API credentials configured.',
      verification_metrics: null,
      retrieval_metrics: null,
      calibration_metrics: null,
      abstention_metrics: null,
      claims_evaluated: [],
      integrity: VALID_INTEGRITY,
      historical_provenance: VALID_PROVENANCE,
    });
  };

  const detail = await fetchExperimentDetail('fever', 'llm_assisted', { fetchImpl: mockFetch });
  assert.equal(capturedUrl, '/api/benchmarks/suites/fever/experiments/llm_assisted');
  assert.equal(detail.llm_status, 'NOT_EVALUATED');
  assert.equal(detail.verification_metrics, null);
  assert.deepEqual(detail.claims_evaluated, []);
  assert.deepEqual(detail.historical_provenance.missing_provenance_fields, [
    'evaluation_timestamp',
    'git_commit',
  ]);
});

test('loadBenchmarkSuiteBundle surfaces partial unavailable experiments without failing available ones', async () => {
  const mockFetch: typeof fetch = async (input) => {
    const url = String(input);
    if (url === '/api/benchmarks/suites/controlled') {
      return jsonResponse({
        suite_id: 'controlled',
        title: 'Controlled Scenarios Benchmark (N = 9)',
        description: 'Controlled synthetic',
        dataset_path: 'data/controlled/test.jsonl',
        corpus_info: '20 synthetic passages',
        num_claims: 9,
        is_synthetic: true,
        ece_bins: 5,
        summary: [],
        summary_integrity: VALID_INTEGRITY,
        experiments: [
          {
            experiment_key: 'full_system',
            name: 'Exp D',
            status: 'available',
            llm_status: 'DISABLED',
            num_claims: 9,
            integrity: VALID_INTEGRITY,
            historical_provenance: VALID_PROVENANCE,
          },
          {
            experiment_key: 'baseline',
            name: 'Exp A',
            status: 'unavailable',
            llm_status: 'DISABLED',
            num_claims: null,
            note: 'baseline.json missing on disk',
            integrity: { ...VALID_INTEGRITY, status: 'missing', hash_verified: false },
            historical_provenance: VALID_PROVENANCE,
          },
        ],
      });
    }
    if (url === '/api/benchmarks/suites/controlled/experiments/full_system') {
      return jsonResponse({
        suite_id: 'controlled',
        experiment_key: 'full_system',
        name: 'Exp D',
        num_claims: 9,
        llm_status: 'DISABLED',
        llm_calls_succeeded: 0,
        verification_metrics: null,
        retrieval_metrics: null,
        calibration_metrics: null,
        abstention_metrics: null,
        claims_evaluated: [],
        integrity: VALID_INTEGRITY,
        historical_provenance: VALID_PROVENANCE,
      });
    }
    return jsonResponse({ error_code: 'NOT_FOUND', message: 'Unexpected URL' }, 404);
  };

  const bundle = await loadBenchmarkSuiteBundle('controlled', { fetchImpl: mockFetch });
  assert.equal(bundle.suite.is_synthetic, true);
  assert.ok(bundle.experiments.full_system);
  assert.equal(bundle.experiments.baseline, undefined);
  assert.match(bundle.experimentErrors.baseline ?? '', /missing on disk/i);
});

test('loadResearchBundle calls exploratory endpoints and isolates partial failures', async () => {
  const mockFetch: typeof fetch = async (input) => {
    const url = String(input);
    if (url === '/api/benchmarks/research/expanded-budgets') {
      return jsonResponse({
        scope: 'exploratory_research_evaluation',
        is_primary_benchmark: false,
        title: 'Expanded Budgets',
        description: 'Exploratory budget sweep',
        config_profile: 'expanded',
        dataset_and_splits: ['test (N=60)'],
        caveats: ['Exploratory only'],
        corpus_sha256: 'deadbeef',
        index_sha256: {},
        budgets: [],
        integrity: VALID_INTEGRITY,
        manifest_integrity: VALID_INTEGRITY,
      });
    }
    if (url === '/api/benchmarks/research/profiling') {
      return jsonResponse(
        {
          error_code: 'ARTIFACT_UNAVAILABLE',
          message: 'Profiling artifact missing on disk.',
          details: { artifact_id: 'research/profiling', reason: 'file_missing' },
        },
        503,
      );
    }
    return jsonResponse({}, 404);
  };

  const research = await loadResearchBundle({ fetchImpl: mockFetch });
  assert.equal(research.expandedBudgets?.is_primary_benchmark, false);
  assert.equal(research.expandedBudgetsError, null);
  assert.equal(research.profiling, null);
  assert.match(research.profilingError ?? '', /Profiling artifact missing/i);
});

test('fetchExpandedBudgets and fetchProfilingReport surface structured API and network errors', async () => {
  await assert.rejects(
    () =>
      fetchExpandedBudgets({
        fetchImpl: async () =>
          jsonResponse(
            {
              error_code: 'ARTIFACT_INVALID',
              message: 'Hash mismatch',
              details: { reason: 'hash_mismatch' },
            },
            500,
          ),
      }),
    (err: unknown) => {
      assert.ok(err instanceof BenchmarkApiError);
      assert.equal(err.status, 500);
      assert.equal(err.errorCode, 'ARTIFACT_INVALID');
      assert.deepEqual(err.details, { reason: 'hash_mismatch' });
      return true;
    },
  );

  await assert.rejects(
    () =>
      fetchProfilingReport({
        fetchImpl: async () => {
          throw new TypeError('connect ECONNREFUSED');
        },
      }),
    (err: unknown) => {
      assert.ok(err instanceof BenchmarkApiError);
      assert.equal(err.errorCode, 'BACKEND_UNAVAILABLE');
      return true;
    },
  );
});
