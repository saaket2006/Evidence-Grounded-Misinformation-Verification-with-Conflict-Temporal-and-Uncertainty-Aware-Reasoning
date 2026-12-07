import type { ConfigMode, VerificationResult } from '../types/verification';

export interface VerifyResponse {
  ok: boolean;
  result?: VerificationResult;
  errorCode?: 'BACKEND_UNAVAILABLE' | 'VALIDATION_ERROR';
  errorMessage?: string;
}

export const ALLOWED_CONFIG_MODES: Array<{
  id: ConfigMode;
  label: string;
  description: string;
}> = [
  {
    id: 'default',
    label: 'Default (Authentic FEVER Corpus)',
    description: 'Hybrid BM25 + Dense retrieval over 100 Wikipedia abstracts with NLI, conflict, temporal, and abstention.',
  },
  {
    id: 'controlled',
    label: 'Controlled Scenarios Corpus',
    description: '20 synthetic passages targeting conflicting financial audits, temporal evolution, and ungrounded claims.',
  },
  {
    id: 'baseline',
    label: 'Baseline (Claim-Only)',
    description: 'Retrieval, temporal, conflict, and abstention disabled for direct baseline comparison.',
  },
];

export const SAMPLE_CLAIMS: Array<{ label: string; claim: string; mode: ConfigMode }> = [
  {
    label: 'Factual (FEVER)',
    claim: 'Margaret Thatcher served as Prime Minister of the United Kingdom.',
    mode: 'default',
  },
  {
    label: 'Compound Proposition',
    claim: 'Margaret Thatcher served as Prime Minister of the United Kingdom and she was born in Grantham.',
    mode: 'default',
  },
  {
    label: 'Conflicting Evidence (Controlled)',
    claim: 'NovaTech achieved $10 million in enterprise revenue in 2024.',
    mode: 'controlled',
  },
  {
    label: 'Temporal Superseding (Controlled)',
    claim: 'Acme Corporation is currently the global market leader in autonomous delivery drones.',
    mode: 'controlled',
  },
  {
    label: 'Ungrounded / Abstention',
    claim: 'The mysterious civilization of Atlantis built a crystal pyramid on Europa in 1492.',
    mode: 'default',
  },
];

/**
 * Phase 2 verification client boundary.
 * FastAPI integration is scheduled for Phase 4. Live submissions explicitly report
 * BACKEND_UNAVAILABLE rather than fabricating inference results.
 */
export async function submitClaimForVerification(
  claim: string,
  mode: ConfigMode,
): Promise<VerifyResponse> {
  const trimmed = claim.trim();
  if (!trimmed) {
    return {
      ok: false,
      errorCode: 'VALIDATION_ERROR',
      errorMessage: 'Enter a factual claim before running verification.',
    };
  }
  if (trimmed.length > 2000) {
    return {
      ok: false,
      errorCode: 'VALIDATION_ERROR',
      errorMessage: 'Claim exceeds the 2,000-character input limit.',
    };
  }

  // Brief non-blocking yield to exercise processing UI state cleanly
  await new Promise((resolve) => setTimeout(resolve, 260));

  return {
    ok: false,
    errorCode: 'BACKEND_UNAVAILABLE',
    errorMessage: `Live verification API is not connected in Phase 2 (selected mode: "${mode}"). FastAPI backend integration is scheduled for Phase 4. You can inspect the Verification Report layout using the explicit Sample Fixture Preview below, or run the existing Streamlit UI.`,
  };
}

/**
 * Explicit Phase 2 layout-preview fixture matching VerificationResult schema.
 * Always rendered with a prominent "UI LAYOUT PREVIEW — SAMPLE FIXTURE" banner.
 */
export const SAMPLE_LAYOUT_FIXTURES: Record<'conflict' | 'supported' | 'contradicted', VerificationResult> = {
  conflict: {
    claim: 'NovaTech achieved $10 million in enterprise revenue in 2024.',
    verdict: 'INSUFFICIENT_EVIDENCE',
    confidence: 0.3429,
    uncertainty: 0.6571,
    conflict_detected: true,
    subclaims: [
      {
        id: 'subclaim_1',
        text: 'NovaTech achieved $10 million in enterprise revenue in 2024.',
        verdict: 'INSUFFICIENT_EVIDENCE',
        confidence: 0.3429,
      },
    ],
    evidence: [
      {
        id: 'wiki_novatech_revenue_press',
        doc_id: 'wiki_novatech_revenue_press',
        text: 'NovaTech launched its flagship enterprise platform in 2024 and achieved $10 million in revenue during that fiscal year.',
        source: 'NovaTech Annual Financials',
        published_date: '2025-01-15',
        retrieval_score: 0.94,
        relevance_score: 0.92,
        nli_label: 'SUPPORT',
        nli_score: 0.96,
        nli_probs: { SUPPORT: 0.96, CONTRADICT: 0.02, NEUTRAL: 0.02 },
        temporal_validity: 1.0,
        temporal_notes: 'Temporally aligned: evidence explicitly describes events in [2024].',
      },
      {
        id: 'wiki_novatech_revenue_audit',
        doc_id: 'wiki_novatech_revenue_audit',
        text: 'Auditors revealed that NovaTech enterprise platform revenue fell short of $4 million in 2024, disputing press announcements.',
        source: 'Independent Financial Audit',
        published_date: '2025-02-10',
        retrieval_score: 0.91,
        relevance_score: 0.89,
        nli_label: 'CONTRADICT',
        nli_score: 0.95,
        nli_probs: { SUPPORT: 0.02, CONTRADICT: 0.95, NEUTRAL: 0.03 },
        temporal_validity: 1.0,
        temporal_notes: 'Temporally aligned: evidence explicitly describes events in [2024].',
      },
    ],
    reasoning:
      'Evidence is irreconcilably divided between supporting (0.88) and contradicting (0.85) sources (conflict score: 0.98). Abstaining due to empirical conflict.',
    metadata: {
      aggregation: {
        support_prob: 0.485,
        contradict_prob: 0.485,
        neutral_prob: 0.03,
        effective_mass: 1.81,
        num_supporting: 1,
        num_contradicting: 1,
        num_neutral: 0,
        num_documents: 2,
        dominant_label: 'SUPPORT',
      },
      conflict_report: {
        conflict_detected: true,
        conflict_score: 0.98,
        support_mass: 0.88,
        contradict_mass: 0.85,
        supporting_sources: ['NovaTech Annual Financials'],
        contradicting_sources: ['Independent Financial Audit'],
        description: 'Opposing evidence consensus detected across independent financial sources.',
      },
      temporal_report: {
        claim_years: [2024],
        is_present_oriented: false,
        has_temporal_mismatch: false,
        temporal_uncertainty_penalty: 0.0,
        notes: 'Evidence chronology is consistent with claim temporal context.',
      },
      uncertainty_profile: {
        total_uncertainty: 0.6571,
        calibrated_confidence: 0.3429,
        entropy_uncertainty: 0.72,
        conflict_uncertainty: 0.98,
        retrieval_deficit_uncertainty: 0.08,
        temporal_uncertainty: 0.0,
      },
      reasoning: {
        llm_executed: false,
        provider: 'heuristic',
        flags: ['CONFLICT_DETECTED'],
      },
    },
  },
  supported: {
    claim: 'Margaret Thatcher served as Prime Minister of the United Kingdom and she was born in Grantham.',
    verdict: 'SUPPORTED',
    confidence: 0.812,
    uncertainty: 0.188,
    conflict_detected: false,
    subclaims: [
      {
        id: 'subclaim_1',
        text: 'Margaret Thatcher served as Prime Minister of the United Kingdom.',
        verdict: 'SUPPORTED',
        confidence: 0.84,
      },
      {
        id: 'subclaim_2',
        text: 'Margaret Thatcher was born in Grantham.',
        verdict: 'SUPPORTED',
        confidence: 0.784,
      },
    ],
    evidence: [
      {
        id: 'wiki_margaret_thatcher#s0',
        doc_id: 'wiki_margaret_thatcher',
        text: 'Margaret Hilda Thatcher was a British stateswoman who served as Prime Minister of the United Kingdom from 1979 to 1990.',
        source: 'Wikipedia: Margaret Thatcher',
        published_date: '2021-01-01',
        retrieval_score: 0.95,
        relevance_score: 0.96,
        nli_label: 'SUPPORT',
        nli_score: 0.94,
        nli_probs: { SUPPORT: 0.94, CONTRADICT: 0.02, NEUTRAL: 0.04 },
        temporal_validity: 1.0,
        temporal_notes: 'Temporally aligned.',
      },
      {
        id: 'wiki_margaret_thatcher#s2',
        doc_id: 'wiki_margaret_thatcher',
        text: 'Born in Grantham, Lincolnshire, she studied chemistry at Somerville College, Oxford.',
        source: 'Wikipedia: Margaret Thatcher',
        published_date: '2021-01-01',
        retrieval_score: 0.88,
        relevance_score: 0.91,
        nli_label: 'SUPPORT',
        nli_score: 0.91,
        nli_probs: { SUPPORT: 0.91, CONTRADICT: 0.03, NEUTRAL: 0.06 },
        temporal_validity: 1.0,
        temporal_notes: 'Temporally aligned.',
      },
    ],
    reasoning: 'Compound claim is SUPPORTED because all constituent propositions are verified by evidence.',
    metadata: {
      aggregation: {
        support_prob: 0.895,
        contradict_prob: 0.035,
        neutral_prob: 0.07,
        effective_mass: 1.87,
        num_supporting: 2,
        num_contradicting: 0,
        num_neutral: 0,
        num_documents: 1,
        dominant_label: 'SUPPORT',
      },
      conflict_report: {
        conflict_detected: false,
        conflict_score: 0.0,
        support_mass: 1.72,
        contradict_mass: 0.0,
      },
      temporal_report: {
        has_temporal_mismatch: false,
        temporal_uncertainty_penalty: 0.0,
        notes: 'Temporally aligned.',
      },
      uncertainty_profile: {
        total_uncertainty: 0.188,
        calibrated_confidence: 0.812,
        entropy_uncertainty: 0.34,
        conflict_uncertainty: 0.0,
        retrieval_deficit_uncertainty: 0.04,
        temporal_uncertainty: 0.0,
      },
      subclaim_count: 2,
      subclaim_verdicts: ['SUPPORTED', 'SUPPORTED'],
      subclaim_results: [
        {
          claim: 'Margaret Thatcher served as Prime Minister of the United Kingdom.',
          verdict: 'SUPPORTED',
          confidence: 0.84,
          uncertainty: 0.16,
          conflict_detected: false,
        },
        {
          claim: 'Margaret Thatcher was born in Grantham.',
          verdict: 'SUPPORTED',
          confidence: 0.784,
          uncertainty: 0.216,
          conflict_detected: false,
        },
      ],
    },
  },
  contradicted: {
    claim: 'Acme Corporation is currently the global market leader in autonomous delivery drones.',
    verdict: 'CONTRADICTED',
    confidence: 0.7656,
    uncertainty: 0.2344,
    conflict_detected: false,
    subclaims: [
      {
        id: 'subclaim_1',
        text: 'Acme Corporation is currently the global market leader in autonomous delivery drones.',
        verdict: 'CONTRADICTED',
        confidence: 0.7656,
      },
    ],
    evidence: [
      {
        id: 'wiki_acme_corp_2024',
        doc_id: 'wiki_acme_corp_2024',
        text: 'In 2024, Zenith Dynamics overtook Acme Corporation to become the dominant global market leader in autonomous delivery drones.',
        source: 'Global Logistics Review',
        published_date: '2024-06-15',
        retrieval_score: 0.92,
        relevance_score: 0.94,
        nli_label: 'CONTRADICT',
        nli_score: 0.93,
        nli_probs: { SUPPORT: 0.02, CONTRADICT: 0.93, NEUTRAL: 0.05 },
        temporal_validity: 1.0,
        temporal_notes: 'Temporally aligned.',
      },
      {
        id: 'wiki_acme_corp_2019',
        doc_id: 'wiki_acme_corp_2019',
        text: 'In 2019, Acme Corporation was the global market leader in autonomous delivery drones.',
        source: 'Acme Tech Quarterly',
        published_date: '2019-11-20',
        retrieval_score: 0.87,
        relevance_score: 0.85,
        nli_label: 'SUPPORT',
        nli_score: 0.88,
        nli_probs: { SUPPORT: 0.88, CONTRADICT: 0.04, NEUTRAL: 0.08 },
        temporal_validity: 0.7,
        temporal_notes: 'Potentially outdated publication (2019) relative to newer evidence (2024).',
      },
    ],
    reasoning:
      'Claim is contradicted by recent 2024 evidence (93.0% contradiction); 2019 supporting article was downweighted due to temporal superseding.',
    metadata: {
      aggregation: {
        support_prob: 0.24,
        contradict_prob: 0.71,
        neutral_prob: 0.05,
        effective_mass: 1.54,
        num_supporting: 1,
        num_contradicting: 1,
        num_neutral: 0,
        num_documents: 2,
        dominant_label: 'CONTRADICT',
      },
      conflict_report: {
        conflict_detected: false,
        conflict_score: 0.24,
        support_mass: 0.52,
        contradict_mass: 0.88,
      },
      temporal_report: {
        claim_years: [],
        is_present_oriented: true,
        has_temporal_mismatch: true,
        temporal_uncertainty_penalty: 0.3,
        notes: 'Potentially outdated publication (2019) relative to newer evidence (2024).',
      },
      uncertainty_profile: {
        total_uncertainty: 0.2344,
        calibrated_confidence: 0.7656,
        entropy_uncertainty: 0.51,
        conflict_uncertainty: 0.24,
        retrieval_deficit_uncertainty: 0.06,
        temporal_uncertainty: 0.3,
      },
    },
  },
};
