import { useSectionReveal } from '../hooks/useMotion';

const ROADMAP = [
  { phase: 'Phase 1 & 1.5', title: 'Repository, Dataset, & Reproducibility Audit + Remediation', status: 'Completed' },
  { phase: 'Phase 2', title: 'UI/UX Design & React/TypeScript Frontend', status: 'In Progress' },
  { phase: 'Phase 3', title: 'Backend Security & Evidence Retrieval Improvements', status: 'Planned' },
  { phase: 'Phase 4', title: 'FastAPI Integration with Textual Verification Pipeline', status: 'Planned' },
  { phase: 'Phase 5', title: 'Live Benchmark Dashboard & Artifact Pipeline', status: 'Planned' },
  { phase: 'Phase 6', title: 'Article URL & PDF Document Claim Extraction', status: 'Planned' },
  { phase: 'Phase 7', title: 'Image OCR & Cross-Modal Consistency Verification', status: 'Planned' },
  { phase: 'Phase 8', title: 'Video Transcription & Multimodal Verification', status: 'Planned' },
  { phase: 'Phase 9', title: 'End-to-End Testing & Final Research Evaluation', status: 'Planned' },
];

export function AboutPage() {
  const scopeRef = useSectionReveal([]);

  return (
    <div ref={scopeRef} style={{ display: 'flex', flexDirection: 'column', gap: 'var(--space-6)' }}>
      <header className="page-header" data-reveal>
        <h1>About & Limitations</h1>
        <p className="page-description">
          Research scope, dataset provenance, known technical boundaries, and the 9-phase development roadmap.
        </p>
      </header>

      <div className="grid-2" data-reveal>
        <section className="surface-card">
          <h2 style={{ fontSize: 'var(--text-lg)', marginBottom: 'var(--space-3)' }}>Research Objective</h2>
          <p style={{ fontSize: 'var(--text-sm)', color: 'var(--text-secondary)', marginBottom: 'var(--space-3)' }}>
            Conventional fact-checking models often force binary true/false labels, rely on parametric LLM memory, or hide conflicting evidence. This project investigates whether combining hybrid retrieval, sentence-level NLI, conflict detection, temporal validation, and multi-signal uncertainty improves selective reliability and auditability.
          </p>
          <h3 style={{ fontSize: 'var(--text-base)', marginBottom: 'var(--space-2)' }}>Dataset Suites</h3>
          <ul style={{ margin: 0, paddingLeft: '20px', fontSize: 'var(--text-sm)', color: 'var(--text-secondary)', display: 'flex', flexDirection: 'column', gap: '6px' }}>
            <li><strong>Authentic FEVER:</strong> <span className="mono">N=60</span> held-out test claims (<span className="mono">N=30</span> dev) over <span className="mono">100</span> authentic Wikipedia abstracts selected independently from <span className="mono">dev_pool</span>.</li>
            <li><strong>Controlled Suite:</strong> <span className="mono">N=9</span> test claims over <span className="mono">20</span> synthetic passages isolating conflicting audits and temporal superseding.</li>
          </ul>
        </section>

        <section className="surface-card">
          <h2 style={{ fontSize: 'var(--text-lg)', marginBottom: 'var(--space-3)' }}>Known Limitations</h2>
          <ul style={{ margin: 0, paddingLeft: '20px', fontSize: 'var(--text-sm)', color: 'var(--text-secondary)', display: 'flex', flexDirection: 'column', gap: 'var(--space-2)' }}>
            <li><strong>Corpus Coverage (22.5%):</strong> The 100-document Wikipedia slice covers 9 of 40 verifiable held-out FEVER claims; out-of-corpus claims score 0.0 recall honestly.</li>
            <li><strong>Experiment E Unexecuted:</strong> No external LLM API key is configured; Experiment E is reported as <span className="mono">N/A — Not Evaluated</span>.</li>
            <li><strong>Rule-Based Decomposition:</strong> Does not resolve coreference or filter subjective non-factual statements.</li>
            <li><strong>Regex Temporal Analysis:</strong> Extracts 4-digit years and present markers; numbers inside proper nouns (e.g., “Fox 2000 Pictures”) can trigger false timeline gaps.</li>
            <li><strong>Index Deserialization (Backend):</strong> <code className="mono">pickle.load</code> / <code className="mono">torch.load</code> hardening is scheduled before Phase 4 API exposure.</li>
          </ul>
        </section>
      </div>

      <section className="surface-card" data-reveal>
        <h2 style={{ fontSize: 'var(--text-lg)', marginBottom: 'var(--space-4)' }}>Development Roadmap</h2>
        <div className="table-wrap">
          <table className="data-table">
            <thead>
              <tr>
                <th>Phase</th>
                <th>Scope</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              {ROADMAP.map((row) => (
                <tr key={row.phase}>
                  <td className="mono" style={{ whiteSpace: 'nowrap', fontSize: 'var(--text-xs)' }}>{row.phase}</td>
                  <td>{row.title}</td>
                  <td>
                    <span
                      className={`badge ${
                        row.status === 'Completed'
                          ? 'badge-supported'
                          : row.status === 'In Progress'
                            ? 'badge-accent'
                            : 'badge-neutral'
                      }`}
                    >
                      {row.status}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  );
}
