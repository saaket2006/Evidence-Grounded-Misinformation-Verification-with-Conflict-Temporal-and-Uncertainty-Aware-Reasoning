export type Verdict = 'SUPPORTED' | 'CONTRADICTED' | 'INSUFFICIENT_EVIDENCE';
export type NLILabel = 'SUPPORT' | 'CONTRADICT' | 'NEUTRAL';
export type UserFacingProfileId = 'default' | 'expanded' | 'controlled';
export type ConfigMode = UserFacingProfileId | 'baseline';
export type ProfileClassification = 'standard' | 'advanced' | 'experimental' | 'diagnostic';

export interface ProfileMetadata {
  id: ConfigMode;
  label: string;
  description: string;
  category: ProfileClassification;
  user_facing: boolean;
  retrieval_enabled: boolean;
  retrieval_mode: string;
  uncertainty_enabled: boolean;
  llm_enabled: boolean;
  max_claim_length: number;
  latency_note?: string | null;
  warning?: string | null;
}

export interface ConfigurationsApiResponse {
  default_profile: string;
  profiles: ProfileMetadata[];
}

export interface LivenessApiResponse {
  status: 'alive';
}

export interface ReadinessApiResponse {
  status: 'ready' | 'not_ready';
  ready: boolean;
  default_verifier_status: 'initializing' | 'ready' | 'failed' | 'shutting_down';
  offline_mode: boolean;
  device_cuda_available: boolean;
  registered_verifiers: number;
  cached_models: number;
  message?: string | null;
}

export interface ApiErrorResponse {
  error_code: string;
  message: string;
  details?: Record<string, unknown> | null;
}

export interface VerifyApiResponse {
  profile: UserFacingProfileId;
  processing_time_ms: number;
  result: VerificationResult;
}

export interface EvidencePassage {
  id: string;
  doc_id?: string | null;
  text: string;
  source?: string | null;
  published_date?: string | null;
  retrieval_score: number;
  relevance_score: number;
  nli_label?: NLILabel | null;
  nli_score?: number | null;
  nli_probs?: Record<string, number>;
  temporal_validity?: number | null;
  temporal_notes?: string | null;
}

export interface SubClaim {
  id: string;
  text: string;
  verdict?: Verdict | null;
  confidence?: number | null;
}

export interface AggregationMetadata {
  support_prob: number;
  contradict_prob: number;
  neutral_prob: number;
  effective_mass: number;
  num_supporting: number;
  num_contradicting: number;
  num_neutral: number;
  num_documents: number;
  dominant_label: string;
}

export interface ConflictReportMetadata {
  conflict_detected: boolean;
  conflict_score: number;
  support_mass: number;
  contradict_mass: number;
  supporting_ids?: string[];
  contradicting_ids?: string[];
  neutral_ids?: string[];
  supporting_sources?: string[];
  contradicting_sources?: string[];
  description?: string;
}

export interface TemporalReportMetadata {
  claim_years?: number[];
  is_present_oriented?: boolean;
  has_temporal_mismatch: boolean;
  temporal_uncertainty_penalty: number;
  notes?: string;
}

export interface UncertaintyProfileMetadata {
  total_uncertainty: number;
  calibrated_confidence: number;
  entropy_uncertainty: number;
  conflict_uncertainty: number;
  retrieval_deficit_uncertainty: number;
  temporal_uncertainty: number;
  component_weights?: Record<string, number>;
}

export interface ReasoningMetadata {
  synthesized_explanation?: string;
  suggested_verdict?: Verdict | null;
  flags?: string[];
  llm_executed?: boolean;
  provider?: string | null;
  model_name?: string | null;
}

export interface SubClaimSummary {
  claim: string;
  verdict: Verdict;
  confidence: number;
  uncertainty: number;
  conflict_detected: boolean;
}

export interface VerificationResult {
  claim: string;
  verdict: Verdict;
  confidence: number;
  uncertainty: number;
  conflict_detected: boolean;
  subclaims: SubClaim[];
  evidence: EvidencePassage[];
  reasoning: string;
  metadata: {
    aggregation?: AggregationMetadata;
    conflict_report?: ConflictReportMetadata;
    temporal_report?: TemporalReportMetadata;
    uncertainty_profile?: UncertaintyProfileMetadata;
    reasoning?: ReasoningMetadata;
    subclaim_count?: number;
    subclaim_verdicts?: Verdict[];
    subclaim_results?: SubClaimSummary[];
  };
}
