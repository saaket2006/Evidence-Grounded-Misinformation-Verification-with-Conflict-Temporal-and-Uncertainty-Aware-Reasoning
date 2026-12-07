import type { Verdict } from '../types/verification';

export type BenchmarkSuiteKey = 'fever' | 'controlled';

export interface SummaryRow {
  Experiment: string;
  Accuracy: number | 'N/A';
  'Macro-F1': number | 'N/A';
  'Recall@5': number | 'N/A';
  MRR: number | 'N/A';
  ECE: number | 'N/A';
  'Brier (MC)': number | 'N/A';
  Coverage: number | 'N/A';
  'Selective Acc': number | 'N/A';
}

export interface PerClassMetric {
  precision: number;
  recall: number;
  f1: number;
  support: number;
}

export interface ExperimentDetail {
  experiment_key: string;
  name: string;
  num_claims: number;
  llm_status: string;
  llm_calls_succeeded: number;
  note?: string;
  verification_metrics: {
    accuracy: number;
    macro_f1: number;
    macro_precision: number;
    macro_recall: number;
    confusion_matrix: number[][];
    labels: Verdict[];
    per_class: Record<string, PerClassMetric>;
    total_evaluated: number;
  } | null;
  retrieval_metrics: {
    'recall@5': number;
    'precision@5': number;
    mrr: number;
  } | null;
  calibration_metrics: {
    ece: number;
    brier_score: number;
    multiclass_brier: number;
    normalized_brier: number;
  } | null;
  abstention_metrics: {
    coverage: number;
    selective_accuracy: number;
    selective_risk: number;
    overall_accuracy: number;
    covered_count: number;
    abstained_count: number;
    total_count: number;
  } | null;
  claims_evaluated: Array<{
    id: string;
    claim: string;
    true_label: Verdict;
    pred_label: Verdict;
    correct: boolean;
    confidence: number;
    uncertainty: number;
    conflict_detected: boolean;
    reasoning: string;
  }>;
}

export interface BenchmarkSuiteBundle {
  suite: BenchmarkSuiteKey;
  title: string;
  datasetPath: string;
  corpusInfo: string;
  summary: SummaryRow[];
  experiments: Record<string, ExperimentDetail>;
  unavailableFiles: string[];
}

const EXPERIMENT_FILES: Record<string, string> = {
  baseline: 'baseline.json',
  evidence_aware: 'evidence_aware.json',
  temporal_conflict: 'temporal_conflict.json',
  full_system: 'full_system.json',
  llm_assisted: 'llm_assisted.json',
};

async function fetchJsonSafe<T>(url: string): Promise<T | null> {
  try {
    const res = await fetch(url);
    if (!res.ok) return null;
    return (await res.json()) as T;
  } catch {
    return null;
  }
}

export async function loadBenchmarkSuite(suite: BenchmarkSuiteKey): Promise<BenchmarkSuiteBundle> {
  const basePath = suite === 'fever' ? '/results' : '/results/controlled';
  const summary = await fetchJsonSafe<SummaryRow[]>(`${basePath}/summary_table.json`);

  if (!summary) {
    throw new Error(
      `Benchmark artifacts could not be loaded from ${basePath}/summary_table.json. Ensure the Vite dev/preview server is running with access to the repository results/ directory.`,
    );
  }

  const experiments: Record<string, ExperimentDetail> = {};
  const unavailableFiles: string[] = [];

  await Promise.all(
    Object.entries(EXPERIMENT_FILES).map(async ([key, file]) => {
      const detail = await fetchJsonSafe<ExperimentDetail>(`${basePath}/${file}`);
      if (detail) {
        experiments[key] = detail;
      } else {
        unavailableFiles.push(`${basePath}/${file}`);
      }
    }),
  );

  return {
    suite,
    title:
      suite === 'fever'
        ? 'Authentic FEVER Held-Out Benchmark (N = 60)'
        : 'Controlled Conflict & Temporal Scenarios (N = 9)',
    datasetPath: suite === 'fever' ? 'data/processed/test.jsonl' : 'data/controlled/test.jsonl',
    corpusInfo:
      suite === 'fever'
        ? '100 authentic Wikipedia abstracts (22.5% in-corpus coverage across 40 verifiable claims; zero synthetic passages).'
        : '20 controlled synthetic passages testing opposing audits, temporal superseding, and ungrounded claims.',
    summary,
    experiments,
    unavailableFiles,
  };
}
