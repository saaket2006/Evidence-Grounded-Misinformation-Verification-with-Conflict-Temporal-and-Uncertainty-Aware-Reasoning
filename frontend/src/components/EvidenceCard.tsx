import { Calendar, FileText } from 'lucide-react';
import type { EvidencePassage } from '../types/verification';
import { NLIStanceBadge } from './StatusBadge';

export function EvidenceCard({ passage }: { passage: EvidencePassage }) {
  const borderColor =
    passage.nli_label === 'SUPPORT'
      ? 'var(--status-supported-border)'
      : passage.nli_label === 'CONTRADICT'
        ? 'var(--status-contradicted-border)'
        : 'var(--border-default)';

  return (
    <article
      className="surface-card"
      style={{ borderLeftWidth: '4px', borderLeftColor: borderColor }}
    >
      <div
        style={{
          display: 'flex',
          flexWrap: 'wrap',
          alignItems: 'center',
          justifyContent: 'space-between',
          gap: 'var(--space-3)',
          marginBottom: 'var(--space-3)',
        }}
      >
        <div style={{ display: 'flex', flexWrap: 'wrap', alignItems: 'center', gap: 'var(--space-3)' }}>
          <span style={{ display: 'inline-flex', alignItems: 'center', gap: '6px', fontSize: 'var(--text-sm)', fontWeight: 500 }}>
            <FileText size={15} strokeWidth={1.5} aria-hidden="true" />
            {passage.source ?? 'Corpus'}
          </span>
          <span style={{ display: 'inline-flex', alignItems: 'center', gap: '6px', fontSize: 'var(--text-xs)', color: 'var(--text-muted)' }}>
            <Calendar size={14} strokeWidth={1.5} aria-hidden="true" />
            <span className="mono">{passage.published_date ?? 'Undated'}</span>
          </span>
          <span className="mono" style={{ fontSize: 'var(--text-xs)', color: 'var(--text-muted)' }}>
            {passage.id}
          </span>
        </div>

        <NLIStanceBadge label={passage.nli_label} />
      </div>

      <p style={{ marginBottom: 'var(--space-3)', color: 'var(--text-primary)' }}>{passage.text}</p>

      <div
        style={{
          display: 'flex',
          flexWrap: 'wrap',
          gap: 'var(--space-4)',
          fontSize: 'var(--text-xs)',
          color: 'var(--text-secondary)',
          borderTop: '1px solid var(--border-subtle)',
          paddingTop: 'var(--space-3)',
        }}
      >
        <span>
          Relevance: <strong className="mono">{passage.relevance_score.toFixed(2)}</strong>
        </span>
        <span>
          Retrieval: <strong className="mono">{passage.retrieval_score.toFixed(2)}</strong>
        </span>
        {passage.nli_score != null && (
          <span>
            NLI score: <strong className="mono">{(passage.nli_score * 100).toFixed(1)}%</strong>
          </span>
        )}
        {passage.temporal_validity != null && (
          <span>
            Temporal validity: <strong className="mono">{passage.temporal_validity.toFixed(2)}</strong>
          </span>
        )}
      </div>

      {passage.temporal_notes && (
        <p style={{ marginTop: 'var(--space-2)', marginBottom: 0, fontSize: 'var(--text-xs)', color: 'var(--text-muted)' }}>
          Temporal note: {passage.temporal_notes}
        </p>
      )}
    </article>
  );
}
