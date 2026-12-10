import { useState } from 'react';
import { AlertTriangle, ChevronDown, ChevronRight, Clock, GitBranch, Layers, ShieldAlert } from 'lucide-react';
import type { ConfigMode, VerificationResult } from '../types/verification';
import { EvidenceCard } from './EvidenceCard';
import { ConflictBadge, VerdictBadge } from './StatusBadge';

type EvidenceFilter = 'ALL' | 'SUPPORT' | 'CONTRADICT' | 'NEUTRAL';

interface VerificationReportViewProps {
  result: VerificationResult;
  mode: ConfigMode;
  processingTimeMs?: number | null;
  isLayoutPreview?: boolean;
}

export function VerificationReportView({
  result,
  mode,
  processingTimeMs = null,
  isLayoutPreview = false,
}: VerificationReportViewProps) {
  const [evidenceFilter, setEvidenceFilter] = useState<EvidenceFilter>('ALL');
  const [showRawDiagnostics, setShowRawDiagnostics] = useState(false);

  const agg = result.metadata.aggregation;
  const conflict = result.metadata.conflict_report;
  const temporal = result.metadata.temporal_report;
  const unc = result.metadata.uncertainty_profile;

  const supCount = result.evidence.filter((p) => p.nli_label === 'SUPPORT').length;
  const conCount = result.evidence.filter((p) => p.nli_label === 'CONTRADICT').length;
  const neuCount = result.evidence.length - supCount - conCount;

  const filteredEvidence = result.evidence.filter((p) => {
    if (evidenceFilter === 'ALL') return true;
    if (evidenceFilter === 'NEUTRAL') return p.nli_label !== 'SUPPORT' && p.nli_label !== 'CONTRADICT';
    return p.nli_label === evidenceFilter;
  });

  return (
    <section aria-label="Verification Report" style={{ display: 'flex', flexDirection: 'column', gap: 'var(--space-6)' }}>
      {isLayoutPreview && (
        <div className="alert alert-warning" role="note">
          <AlertTriangle size={18} strokeWidth={1.75} style={{ flexShrink: 0, marginTop: '2px' }} aria-hidden="true" />
          <div>
            <strong>UI Layout Preview — Sample Fixture</strong>
            <p style={{ margin: '4px 0 0' }}>
              This report renders a static sample fixture to demonstrate the Phase 2 Verification Report and Evidence Explorer layout. It is not live backend inference.
            </p>
          </div>
        </div>
      )}

      {/* Overall Decision Header */}
      <div className="surface-card" data-reveal>
        <div
          style={{
            display: 'flex',
            flexWrap: 'wrap',
            alignItems: 'center',
            justifyContent: 'space-between',
            gap: 'var(--space-3)',
            marginBottom: 'var(--space-4)',
          }}
        >
          <VerdictBadge verdict={result.verdict} />
          <ConflictBadge detected={result.conflict_detected} />
        </div>

        <h2 style={{ marginBottom: 'var(--space-4)', fontSize: 'var(--text-lg)' }}>
          “{result.claim}”
        </h2>

        <div className="grid-4">
          <div className="surface-subtle" style={{ padding: 'var(--space-4)' }}>
            <div style={{ fontSize: 'var(--text-xs)', color: 'var(--text-muted)' }}>Calibrated confidence</div>
            <div className="mono" style={{ fontSize: 'var(--text-xl)', fontWeight: 600, marginTop: '4px' }}>
              {(result.confidence * 100).toFixed(1)}%
            </div>
            <div className="meter-track" style={{ marginTop: 'var(--space-2)' }}>
              <div className="meter-fill" style={{ width: `${Math.round(result.confidence * 100)}%` }} />
            </div>
          </div>

          <div className="surface-subtle" style={{ padding: 'var(--space-4)' }}>
            <div style={{ fontSize: 'var(--text-xs)', color: 'var(--text-muted)' }}>Total uncertainty</div>
            <div className="mono" style={{ fontSize: 'var(--text-xl)', fontWeight: 600, marginTop: '4px' }}>
              {(result.uncertainty * 100).toFixed(1)}%
            </div>
            <div className="meter-track" style={{ marginTop: 'var(--space-2)' }}>
              <div
                className="meter-fill"
                style={{
                  width: `${Math.round(result.uncertainty * 100)}%`,
                  backgroundColor: 'var(--status-insufficient-fg)',
                }}
              />
            </div>
          </div>

          <div className="surface-subtle" style={{ padding: 'var(--space-4)' }}>
            <div style={{ fontSize: 'var(--text-xs)', color: 'var(--text-muted)' }}>Evidence passages</div>
            <div className="mono" style={{ fontSize: 'var(--text-xl)', fontWeight: 600, marginTop: '4px' }}>
              {result.evidence.length}
            </div>
            <div style={{ fontSize: 'var(--text-xs)', color: 'var(--text-secondary)', marginTop: '4px' }}>
              {agg ? `${agg.num_documents} distinct doc(s)` : 'Document count unavailable'}
            </div>
          </div>

          <div className="surface-subtle" style={{ padding: 'var(--space-4)' }}>
            <div style={{ fontSize: 'var(--text-xs)', color: 'var(--text-muted)' }}>Active mode</div>
            <div className="mono" style={{ fontSize: 'var(--text-base)', fontWeight: 600, marginTop: '6px' }}>
              {mode}
            </div>
            <div style={{ fontSize: 'var(--text-xs)', color: 'var(--text-secondary)', marginTop: '4px' }}>
              {mode === 'baseline' ? 'Retrieval disabled' : 'Hybrid + NLI'}
              {processingTimeMs != null ? ` • ${processingTimeMs.toFixed(0)} ms` : ''}
            </div>
          </div>
        </div>

        <div style={{ marginTop: 'var(--space-5)', paddingTop: 'var(--space-4)', borderTop: '1px solid var(--border-subtle)' }}>
          <div style={{ fontSize: 'var(--text-sm)', fontWeight: 600, marginBottom: 'var(--space-2)' }}>
            Reasoning Explanation
          </div>
          <p style={{ margin: 0, color: 'var(--text-secondary)' }}>{result.reasoning}</p>
        </div>
      </div>

      {/* Claim Decomposition */}
      {result.subclaims.length > 0 && (
        <div className="surface-card" data-reveal>
          <div style={{ display: 'flex', alignItems: 'center', gap: 'var(--space-2)', marginBottom: 'var(--space-4)' }}>
            <GitBranch size={18} strokeWidth={1.5} aria-hidden="true" />
            <h3 style={{ margin: 0 }}>Claim Decomposition ({result.subclaims.length} proposition{result.subclaims.length > 1 ? 's' : ''})</h3>
          </div>
          <div style={{ display: 'flex', flexDirection: 'column', gap: 'var(--space-3)' }}>
            {result.subclaims.map((sc) => (
              <div
                key={sc.id}
                className="surface-subtle"
                style={{
                  padding: 'var(--space-3) var(--space-4)',
                  display: 'flex',
                  flexWrap: 'wrap',
                  alignItems: 'center',
                  justifyContent: 'space-between',
                  gap: 'var(--space-3)',
                }}
              >
                <div style={{ flex: '1 1 300px' }}>
                  <span className="mono" style={{ fontSize: 'var(--text-xs)', color: 'var(--text-muted)', marginRight: 'var(--space-2)' }}>
                    {sc.id}
                  </span>
                  <span>{sc.text}</span>
                </div>
                <div style={{ display: 'flex', alignItems: 'center', gap: 'var(--space-3)' }}>
                  {sc.confidence != null && (
                    <span className="mono" style={{ fontSize: 'var(--text-xs)', color: 'var(--text-secondary)' }}>
                      {(sc.confidence * 100).toFixed(1)}%
                    </span>
                  )}
                  {sc.verdict && <VerdictBadge verdict={sc.verdict} />}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Reasoning Analysis: Aggregation, Conflict, Temporal, Uncertainty */}
      <div className="grid-2" data-reveal>
        <div className="surface-card">
          <div style={{ display: 'flex', alignItems: 'center', gap: 'var(--space-2)', marginBottom: 'var(--space-4)' }}>
            <Layers size={18} strokeWidth={1.5} aria-hidden="true" />
            <h3 style={{ margin: 0 }}>Evidence Aggregation & Conflict</h3>
          </div>

          {agg ? (
            <div style={{ display: 'flex', flexDirection: 'column', gap: 'var(--space-3)', fontSize: 'var(--text-sm)' }}>
              <div>
                <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '4px' }}>
                  <span>Support mass probability</span>
                  <span className="mono">{(agg.support_prob * 100).toFixed(1)}%</span>
                </div>
                <div className="meter-track">
                  <div className="meter-fill" style={{ width: `${agg.support_prob * 100}%`, backgroundColor: 'var(--status-supported-fg)' }} />
                </div>
              </div>
              <div>
                <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '4px' }}>
                  <span>Contradict mass probability</span>
                  <span className="mono">{(agg.contradict_prob * 100).toFixed(1)}%</span>
                </div>
                <div className="meter-track">
                  <div className="meter-fill" style={{ width: `${agg.contradict_prob * 100}%`, backgroundColor: 'var(--status-contradicted-fg)' }} />
                </div>
              </div>
              <div>
                <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '4px' }}>
                  <span>Neutral probability</span>
                  <span className="mono">{(agg.neutral_prob * 100).toFixed(1)}%</span>
                </div>
                <div className="meter-track">
                  <div className="meter-fill" style={{ width: `${agg.neutral_prob * 100}%`, backgroundColor: 'var(--status-neutral-fg)' }} />
                </div>
              </div>
            </div>
          ) : (
            <p style={{ color: 'var(--text-muted)', fontSize: 'var(--text-sm)' }}>Aggregation metadata not provided.</p>
          )}

          {conflict && (
            <div style={{ marginTop: 'var(--space-4)', paddingTop: 'var(--space-3)', borderTop: '1px solid var(--border-subtle)', fontSize: 'var(--text-sm)' }}>
              <div>
                Conflict score: <strong className="mono">{conflict.conflict_score.toFixed(2)}</strong>
              </div>
              {conflict.description && (
                <p style={{ margin: '4px 0 0', color: 'var(--text-secondary)', fontSize: 'var(--text-xs)' }}>
                  {conflict.description}
                </p>
              )}
            </div>
          )}
        </div>

        <div className="surface-card">
          <div style={{ display: 'flex', alignItems: 'center', gap: 'var(--space-2)', marginBottom: 'var(--space-4)' }}>
            <ShieldAlert size={18} strokeWidth={1.5} aria-hidden="true" />
            <h3 style={{ margin: 0 }}>Uncertainty & Temporal Signals</h3>
          </div>

          {unc ? (
            <div style={{ display: 'flex', flexDirection: 'column', gap: 'var(--space-2)', fontSize: 'var(--text-sm)' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                <span>NLI entropy uncertainty</span>
                <span className="mono">{unc.entropy_uncertainty.toFixed(3)}</span>
              </div>
              <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                <span>Conflict uncertainty</span>
                <span className="mono">{unc.conflict_uncertainty.toFixed(3)}</span>
              </div>
              <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                <span>Retrieval deficit</span>
                <span className="mono">{unc.retrieval_deficit_uncertainty.toFixed(3)}</span>
              </div>
              <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                <span>Temporal penalty</span>
                <span className="mono">{unc.temporal_uncertainty.toFixed(3)}</span>
              </div>
            </div>
          ) : (
            <p style={{ color: 'var(--text-muted)', fontSize: 'var(--text-sm)' }}>Uncertainty profile unavailable.</p>
          )}

          {temporal && (
            <div style={{ marginTop: 'var(--space-4)', paddingTop: 'var(--space-3)', borderTop: '1px solid var(--border-subtle)', fontSize: 'var(--text-sm)' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '6px', fontWeight: 500 }}>
                <Clock size={14} strokeWidth={1.5} aria-hidden="true" />
                <span>Temporal check: {temporal.has_temporal_mismatch ? 'Mismatch flagged' : 'Consistent'}</span>
              </div>
              {temporal.notes && (
                <p style={{ margin: '4px 0 0', color: 'var(--text-secondary)', fontSize: 'var(--text-xs)' }}>
                  {temporal.notes}
                </p>
              )}
            </div>
          )}
        </div>
      </div>

      {/* Evidence Explorer */}
      <div className="surface-card" data-reveal>
        <h3 style={{ marginBottom: 'var(--space-4)' }}>Evidence Explorer ({result.evidence.length} passages)</h3>

        {result.evidence.length === 0 ? (
          <div className="alert">
            <div>
              <strong>{mode === 'baseline' ? 'Retrieval disabled (Baseline mode)' : 'No matching external evidence found'}</strong>
              <p style={{ margin: '4px 0 0', color: 'var(--text-secondary)' }}>
                {mode === 'baseline'
                  ? 'Baseline mode evaluates the claim without querying the evidence corpus.'
                  : 'No relevant passages were retrieved from the active corpus. Absence of evidence is distinct from contradicting evidence.'}
              </p>
            </div>
          </div>
        ) : (
          <>
            <div className="tablist" role="tablist" aria-label="Filter evidence by NLI stance">
              {(
                [
                  ['ALL', `All (${result.evidence.length})`],
                  ['SUPPORT', `Supporting (${supCount})`],
                  ['CONTRADICT', `Contradicting (${conCount})`],
                  ['NEUTRAL', `Neutral (${neuCount})`],
                ] as const
              ).map(([key, label]) => (
                <button
                  key={key}
                  type="button"
                  role="tab"
                  aria-selected={evidenceFilter === key}
                  className="tab-btn"
                  onClick={() => setEvidenceFilter(key)}
                >
                  {label}
                </button>
              ))}
            </div>

            <div style={{ display: 'flex', flexDirection: 'column', gap: 'var(--space-4)' }}>
              {filteredEvidence.length === 0 ? (
                <p style={{ color: 'var(--text-muted)', fontSize: 'var(--text-sm)' }}>
                  No evidence passages in this stance category.
                </p>
              ) : (
                filteredEvidence.map((p) => <EvidenceCard key={p.id} passage={p} />)
              )}
            </div>
          </>
        )}
      </div>

      {/* Progressive Disclosure: Raw Diagnostic Metadata */}
      <div className="surface-card" data-reveal>
        <button
          type="button"
          className="btn btn-ghost"
          aria-expanded={showRawDiagnostics}
          onClick={() => setShowRawDiagnostics((v) => !v)}
          style={{ width: '100%', justifyContent: 'space-between', padding: '0' }}
        >
          <span style={{ fontWeight: 600 }}>Diagnostic Metadata (Raw VerificationResult.metadata)</span>
          {showRawDiagnostics ? <ChevronDown size={18} aria-hidden="true" /> : <ChevronRight size={18} aria-hidden="true" />}
        </button>

        {showRawDiagnostics && (
          <pre
            className="mono"
            style={{
              marginTop: 'var(--space-4)',
              padding: 'var(--space-4)',
              backgroundColor: 'var(--bg-surface-subtle)',
              borderRadius: 'var(--radius-md)',
              overflowX: 'auto',
              fontSize: 'var(--text-xs)',
              lineHeight: 1.5,
            }}
          >
            {JSON.stringify(result.metadata, null, 2)}
          </pre>
        )}
      </div>
    </section>
  );
}
