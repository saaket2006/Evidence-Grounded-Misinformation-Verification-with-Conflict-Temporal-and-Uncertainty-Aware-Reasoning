import { Database, Search } from 'lucide-react';
import { useSectionReveal } from '../hooks/useMotion';

export function HistoryPage() {
  const scopeRef = useSectionReveal([]);

  return (
    <div ref={scopeRef} style={{ display: 'flex', flexDirection: 'column', gap: 'var(--space-6)' }}>
      <header className="page-header" data-reveal>
        <h1>Verification History</h1>
        <p className="page-description">
          Inspect and reopen previously executed claim verification reports.
        </p>
      </header>

      {/* Disabled Search/Filter Shell showing planned structure without fake data */}
      <div className="surface-card" data-reveal>
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: 'var(--space-3)', marginBottom: 'var(--space-5)', opacity: 0.6 }}>
          <div style={{ flex: '1 1 240px', position: 'relative' }}>
            <label htmlFor="history-search" className="field-label">Search saved reports</label>
            <div style={{ display: 'flex', alignItems: 'center', gap: 'var(--space-2)' }}>
              <Search size={16} aria-hidden="true" />
              <input id="history-search" className="input" disabled placeholder="Unavailable until persistence is enabled" />
            </div>
          </div>
          <div style={{ flex: '0 0 200px' }}>
            <label htmlFor="history-filter" className="field-label">Filter by verdict</label>
            <select id="history-filter" className="select" disabled>
              <option>All verdicts</option>
            </select>
          </div>
        </div>

        <div className="alert">
          <Database size={18} strokeWidth={1.75} style={{ flexShrink: 0, marginTop: '2px' }} aria-hidden="true" />
          <div>
            <strong>Persistent History Unavailable (Post-Phase 5)</strong>
            <p style={{ margin: '4px 0 0', color: 'var(--text-secondary)' }}>
              No backend database or persistent storage is configured in Phase 2. In accordance with NFR-12 (Privacy) and data integrity rules, no fabricated history records or browser-storage persistence claims are presented here.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
