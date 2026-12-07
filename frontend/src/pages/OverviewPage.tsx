import { Link } from 'react-router-dom';
import { ArrowRight, BarChart3, BookOpen, CheckCircle2, Clock, FileWarning, SearchCheck } from 'lucide-react';
import { useSectionReveal } from '../hooks/useMotion';

const PIPELINE_STEPS = [
  { step: '01', name: 'Claim Decomposition', desc: 'Splits compound statements into atomic propositions with subject carryover.' },
  { step: '02', name: 'Hybrid Retrieval', desc: 'Fuses Okapi BM25 lexical matching with MiniLM dense semantic embeddings.' },
  { step: '03', name: 'Evidence Segmentation', desc: 'Segments candidate documents into bounded sentences while preserving doc_id.' },
  { step: '04', name: 'Cross-Encoder Reranking', desc: 'Scores claim–passage pairs with ms-marco-MiniLM-L-6-v2 to select top-k.' },
  { step: '05', name: 'NLI Classification', desc: 'DistilBERT MNLI assigns SUPPORT, CONTRADICT, and NEUTRAL probabilities.' },
  { step: '06', name: 'Temporal & Conflict', desc: 'Evaluates chronological validity and harmonic opposing-consensus mass.' },
  { step: '07', name: 'Uncertainty & Decision', desc: 'Synthesizes 4 uncertainty signals and abstains as INSUFFICIENT_EVIDENCE when warranted.' },
];

export function OverviewPage() {
  const scopeRef = useSectionReveal([]);

  return (
    <div ref={scopeRef} style={{ display: 'flex', flexDirection: 'column', gap: 'var(--space-6)' }}>
      <header className="page-header" data-reveal>
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: 'var(--space-2)', marginBottom: 'var(--space-3)' }}>
          <span className="badge badge-accent">Research Prototype · Phase 2 UI</span>
          <span className="badge badge-neutral">89 Python Backend Tests Verified</span>
        </div>
        <h1>Evidence-Grounded Misinformation Verification</h1>
        <p className="page-description">
          A claim-level verification framework that retrieves external evidence, models source conflict and temporal validity, quantifies multi-signal uncertainty, and abstains rather than forcing ungrounded binary answers.
        </p>
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: 'var(--space-3)', marginTop: 'var(--space-5)' }}>
          <Link to="/verify" className="btn btn-primary" style={{ textDecoration: 'none' }}>
            <SearchCheck size={17} strokeWidth={1.75} aria-hidden="true" />
            <span>Verify Content</span>
          </Link>
          <Link to="/benchmarks" className="btn btn-secondary" style={{ textDecoration: 'none' }}>
            <BarChart3 size={17} strokeWidth={1.75} aria-hidden="true" />
            <span>Inspect Benchmarks</span>
          </Link>
          <Link to="/methodology" className="btn btn-ghost" style={{ textDecoration: 'none' }}>
            <BookOpen size={17} strokeWidth={1.75} aria-hidden="true" />
            <span>Read Methodology</span>
            <ArrowRight size={15} strokeWidth={1.75} aria-hidden="true" />
          </Link>
        </div>
      </header>

      {/* Implemented vs Planned Status */}
      <div className="grid-2" data-reveal>
        <section className="surface-card">
          <div style={{ display: 'flex', alignItems: 'center', gap: 'var(--space-2)', marginBottom: 'var(--space-3)' }}>
            <CheckCircle2 size={18} strokeWidth={1.75} style={{ color: 'var(--status-supported-fg)' }} aria-hidden="true" />
            <h2 style={{ margin: 0, fontSize: 'var(--text-lg)' }}>Implemented Capabilities</h2>
          </div>
          <ul style={{ margin: 0, paddingLeft: '20px', color: 'var(--text-secondary)', fontSize: 'var(--text-sm)', display: 'flex', flexDirection: 'column', gap: 'var(--space-2)' }}>
            <li>End-to-end textual claim verification pipeline in Python (`MisinformationVerifier`).</li>
            <li>3-class canonical outcomes: <code className="mono">SUPPORTED</code>, <code className="mono">CONTRADICTED</code>, <code className="mono">INSUFFICIENT_EVIDENCE</code>.</li>
            <li>Regenerated Experiments A–D on Authentic FEVER (<span className="mono">N=60</span>) and Controlled (<span className="mono">N=9</span>) suites.</li>
            <li>Existing Streamlit research dashboard (<code className="mono">ui/app.py</code>) remains operational.</li>
          </ul>
        </section>

        <section className="surface-card">
          <div style={{ display: 'flex', alignItems: 'center', gap: 'var(--space-2)', marginBottom: 'var(--space-3)' }}>
            <Clock size={18} strokeWidth={1.75} style={{ color: 'var(--status-insufficient-fg)' }} aria-hidden="true" />
            <h2 style={{ margin: 0, fontSize: 'var(--text-lg)' }}>Planned & Unavailable in Phase 2</h2>
          </div>
          <ul style={{ margin: 0, paddingLeft: '20px', color: 'var(--text-secondary)', fontSize: 'var(--text-sm)', display: 'flex', flexDirection: 'column', gap: 'var(--space-2)' }}>
            <li>Live FastAPI backend connection for React UI (scheduled for Phase 4).</li>
            <li>Article URL & PDF extraction (Phase 6), Image OCR/cross-modal (Phase 7), Video transcription (Phase 8).</li>
            <li>Experiment E (LLM-Assisted) remains <span className="mono">N/A — Not Evaluated</span> without API credentials.</li>
            <li>Persistent verification history (post-Phase 5, pending storage & privacy policy).</li>
          </ul>
        </section>
      </div>

      {/* High-level Workflow */}
      <section className="surface-card" data-reveal>
        <h2 style={{ marginBottom: 'var(--space-2)', fontSize: 'var(--text-lg)' }}>Verification Pipeline Architecture</h2>
        <p style={{ color: 'var(--text-secondary)', fontSize: 'var(--text-sm)', marginBottom: 'var(--space-5)' }}>
          Each claim passes through seven deterministic and neural stages before a final verdict is issued.
        </p>
        <div className="grid-3">
          {PIPELINE_STEPS.map((item) => (
            <div key={item.step} className="surface-subtle" style={{ padding: 'var(--space-4)' }}>
              <div className="mono" style={{ fontSize: 'var(--text-xs)', color: 'var(--accent-primary)', fontWeight: 600 }}>
                Stage {item.step}
              </div>
              <div style={{ fontWeight: 600, fontSize: 'var(--text-sm)', margin: '4px 0' }}>{item.name}</div>
              <p style={{ margin: 0, fontSize: 'var(--text-xs)', color: 'var(--text-secondary)' }}>{item.desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* Honest System Availability Note */}
      <div className="alert" data-reveal>
        <FileWarning size={18} strokeWidth={1.75} style={{ flexShrink: 0, marginTop: '2px', color: 'var(--text-secondary)' }} aria-hidden="true" />
        <div>
          <strong>System Availability Notice</strong>
          <p style={{ margin: '4px 0 0', color: 'var(--text-secondary)' }}>
            This Phase 2 interface serves real experimental benchmark artifacts directly from <code className="mono">results/</code> and <code className="mono">results/controlled/</code>. Live claim submission awaits Phase 4 FastAPI integration.
          </p>
        </div>
      </div>
    </div>
  );
}
