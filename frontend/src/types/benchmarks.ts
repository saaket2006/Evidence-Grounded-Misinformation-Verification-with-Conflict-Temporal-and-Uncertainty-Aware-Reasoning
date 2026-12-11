import type { Verdict } from './verification';

export type BenchmarkSuiteKey = 'fever' | 'controlled';
export type BenchmarkTabKey = BenchmarkSuiteKey | 'research';

export type ExperimentKey =
  | 'baseline'
  | 'evidence_aware'
  | 'temporal_conflict'
  | 'full_system'
  | 'llm_assisted';

export type IntegrityStatus = 'valid' | 'unverified_hash' | 'missing' | 'invalid';
export type ExperimentStatus = 'available' | 'not_evaluated' | 'unavailable' | 'invalid';

export interface ArtifactIntegrity {
  artifact_id: string;
  relative_path: string;
  status: IntegrityStatus;
  actual_sha256: string | null;
  expected_sha256: string | null;
  hash_verified: boolean | null;
  byte_size: number | null;
}

export interface HistoricalProvenance {
  recorded_in_sidecar: boolean;
  config_profile: string | null;
  dataset_split: string | null;
  generating_script: string | null;
  evaluation_timestamp: string | null;
  git_commit: string | null;
  corpus_sha256_at_run_time: string | null;
  index_hashes_at_run_time: Record<string, unknown> | null;
  environment: Record<string, unknown> | null;
  missing_provenance_fields: string[];
}

export interface BenchmarkSuiteSummaryItem {
  suite_id: BenchmarkSuiteKey;
  title: string;
  description: string;
  dataset_path: string;
  corpus_info: string;
  num_claims: number;
  is_synthetic: boolean;
  ece_bins: number;
  available_experiments: number;
  total_experiments: number;
}

export interface BenchmarkSuitesResponse {
  suites: BenchmarkSuiteSummaryItem[];
}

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

export interface ExperimentIndexItem {
  experiment_key: ExperimentKey;
  name: string;
  status: ExperimentStatus;
  llm_status: string;
  num_claims: number | null;
  note?: string | null;
  integrity: ArtifactIntegrity;
  historical_provenance: HistoricalProvenance;
}

export interface BenchmarkSuiteResponse {
  suite_id: BenchmarkSuiteKey;
  title: string;
  description: string;
  dataset_path: string;
  corpus_info: string;
  num_claims: number;
  is_synthetic: boolean;
  ece_bins: number;
  summary: SummaryRow[];
  summary_integrity: ArtifactIntegrity;
  experiments: ExperimentIndexItem[];
}

export interface PerClassMetric {
  precision: number;
  recall: number;
  f1: number;
  support: number;
}

export interface VerificationMetrics {
  accuracy: number;
  macro_f1: number;
  macro_precision: number;
  macro_recall: number;
  confusion_matrix: number[][];
  labels: Verdict[];
  per_class: Record<string, PerClassMetric>;
  total_evaluated: number;
}

export interface RetrievalMetrics {
  'recall@5': number;
  'precision@5': number;
  mrr: number;
}

export interface CalibrationMetrics {
  ece: number;
  brier_score: number;
  multiclass_brier: number;
  normalized_brier: number;
}

export interface AbstentionMetrics {
  coverage: number;
  selective_accuracy: number;
  selective_risk: number;
  overall_accuracy: number;
  covered_count: number;
  abstained_count: number;
  total_count: number;
}

export interface EvaluatedClaimRecord {
  id: string;
  claim: string;
  true_label: Verdict;
  pred_label: Verdict;
  correct: boolean;
  confidence: number;
  uncertainty: number;
  conflict_detected: boolean;
  reasoning: string;
}

export interface ExperimentDetailResponse {
  suite_id: BenchmarkSuiteKey;
  experiment_key: ExperimentKey;
  name: string;
  num_claims: number;
  llm_status: string;
  llm_calls_succeeded: number;
  note?: string | null;
  verification_metrics: VerificationMetrics | null;
  retrieval_metrics: RetrievalMetrics | null;
  calibration_metrics: CalibrationMetrics | null;
  abstention_metrics: AbstentionMetrics | null;
  claims_evaluated: EvaluatedClaimRecord[];
  integrity: ArtifactIntegrity;
  historical_provenance: HistoricalProvenance;
}

export interface BudgetSliceMetrics {
  count: number;
  accuracy: number;
  macro_f1: number;
  'candidate_recall@20'?: number | null;
  'recall@5'?: number | null;
  'precision@5'?: number | null;
  mrr?: number | null;
  'ndcg@5'?: number | null;
}

export interface BudgetSplitReport {
  num_claims: number;
  avg_passages_rerank: number;
  max_passages_rerank: number;
  rerank_total_s: number;
  rerank_per_claim_ms: number;
  e2e_total_s: number;
  e2e_per_claim_ms: number;
  avg_rss_mb: number;
  peak_rss_mb: number;
  all_claims: BudgetSliceMetrics;
  all_verifiable: BudgetSliceMetrics;
  in_corpus_verifiable: BudgetSliceMetrics;
  absent_verifiable: BudgetSliceMetrics;
  nei_claims: BudgetSliceMetrics;
  verdict_changes_vs_null: Array<Record<string, unknown>>;
  retrieval_regressions_vs_null: Array<Record<string, unknown>>;
}

export interface BudgetEvaluationEntry {
  budget_key: string;
  budget: number | null;
  splits: Record<string, BudgetSplitReport>;
}

export interface ExpandedBudgetsResponse {
  scope: 'exploratory_research_evaluation';
  is_primary_benchmark: false;
  title: string;
  description: string;
  config_profile: string;
  dataset_and_splits: string[];
  caveats: string[];
  corpus_sha256: string | null;
  index_sha256: Record<string, string>;
  budgets: BudgetEvaluationEntry[];
  integrity: ArtifactIntegrity;
  manifest_integrity: ArtifactIntegrity;
}

export interface StageTimingMetric {
  total_s: number;
  per_claim_ms: number;
  pct_e2e: number;
}

export interface ProfileSplitReport {
  num_claims: number;
  e2e_wall_s: number;
  e2e_per_claim_ms: number;
  cpu_time_s: number;
  cpu_utilization_ratio: number;
  avg_rss_mb: number;
  peak_rss_mb: number;
  avg_counts: Record<string, number>;
  max_counts: Record<string, number>;
  stages: Record<string, StageTimingMetric>;
}

export interface ProfileBenchmarkEntry {
  profile_key: string;
  config: string;
  corpus_docs: number;
  cold_init_s: number;
  warmup_s: number;
  memory_after_warmup_mb: Record<string, number>;
  devices: Record<string, string>;
  splits: Record<string, ProfileSplitReport>;
}

export interface ProfilingResponse {
  scope: 'diagnostic_profile';
  is_primary_benchmark: false;
  title: string;
  description: string;
  environment: Record<string, unknown>;
  profiles: ProfileBenchmarkEntry[];
  integrity: ArtifactIntegrity;
  manifest_integrity: ArtifactIntegrity;
}
