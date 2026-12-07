import { ArrowRight } from 'lucide-react';
import { useSectionReveal } from '../hooks/useMotion';

const METHODOLOGY_STAGES = [
  {
    id: '01',
    title: 'Claim Extraction & Decomposition',
    module: 'src/claim_processing/decomposer.py',
    summary:
      'RuleBasedClaimDecomposer splits compound claims on semicolons and coordinating conjunctions (and, but, while) when token length meets min_tokens_for_split, carrying forward detected subjects across coordinated predicates.',
  },
  {
    id: '02',
    title: 'Hybrid Lexical & Dense Retrieval',
    module: 'src/retrieval/hybrid.py',
    summary:
      'Combines Okapi BM25 (rational saturation normalization s / (s + 10.0)) with sentence-transformers/all-MiniLM-L6-v2 cosine similarity rescaled to [0, 1], fused via weighted linear combination or Reciprocal Rank Fusion.',
  },
  {
    id: '03',
    title: 'Evidence Granularity Segmentation',
    module: 'src/retrieval/segmenter.py',
    summary:
      'Segments retrieved documents into bounded sentence units ({doc_id}#s{idx}) while protecting common abbreviations and preserving parent doc_id provenance for document-aware pooling and retrieval evaluation.',
  },
  {
    id: '04',
    title: 'Cross-Encoder Reranking',
    module: 'src/reranking/cross_encoder.py',
    summary:
      'Scores (claim, passage) pairs jointly with cross-encoder/ms-marco-MiniLM-L-6-v2, mapping logits through sigmoid to [0, 1] and selecting top-k passages.',
  },
  {
    id: '05',
    title: 'Transformer NLI Classification',
    module: 'src/nli/classifier.py',
    summary:
      'DistilBERT MNLI (models/distilbert-base-uncased-mnli) classifies each passage (Premise / Sequence A) against the claim (Hypothesis / Sequence B) into SUPPORT, CONTRADICT, and NEUTRAL probabilities.',
  },
  {
    id: '06',
    title: 'Temporal & Conflict Analysis',
    module: 'src/temporal/analyzer.py · src/conflict/detector.py',
    summary:
      'TemporalAnalyzer checks explicit 4-digit years and present-oriented markers against publication dates. ConflictDetector deduplicates identical passage text and computes harmonic balance between supporting and contradicting mass.',
  },
  {
    id: '07',
    title: 'Document-Aware Aggregation',
    module: 'src/aggregation/aggregator.py',
    summary:
      'Pools passages by parent doc_id (max-pooling decisive NLI signals per document weighted by peak relevance × temporal validity) to prevent neutral background dilution and duplicate inflation.',
  },
  {
    id: '08',
    title: 'Uncertainty, Abstention & Decision',
    module: 'src/uncertainty/estimator.py · src/decision/decider.py',
    summary:
      'Combines normalized Shannon entropy, conflict intensity, retrieval deficit, and temporal penalty into total uncertainty. VerificationDecider emits SUPPORTED, CONTRADICTED, or abstains as INSUFFICIENT_EVIDENCE.',
  },
];

export function MethodologyPage() {
  const scopeRef = useSectionReveal([]);

  return (
    <div ref={scopeRef} style={{ display: 'flex', flexDirection: 'column', gap: 'var(--space-6)' }}>
      <header className="page-header" data-reveal>
        <h1>Methodology</h1>
        <p className="page-description">
          Technical architecture of the implemented evidence-grounded verification pipeline. Every stage documented here corresponds directly to verified modules in <code className="mono">src/</code>.
        </p>
      </header>

      {/* Visual Flow */}
      <section className="surface-card" data-reveal aria-label="Pipeline flow diagram">
        <h2 style={{ fontSize: 'var(--text-lg)', marginBottom: 'var(--space-4)' }}>Execution Data Flow</h2>
        <div
          style={{
            display: 'flex',
            flexWrap: 'wrap',
            alignItems: 'center',
            gap: 'var(--space-2)',
            fontSize: 'var(--text-xs)',
          }}
        >
          {[
            'Text Claim',
            'Decomposition',
            'BM25 + Dense',
            'Segmentation',
            'Cross-Encoder',
            'DistilBERT NLI',
            'Temporal & Conflict',
            'Aggregation',
            'Uncertainty',
            'Verdict / Abstain',
          ].map((node, idx, arr) => (
            <div key={node} style={{ display: 'inline-flex', alignItems: 'center', gap: 'var(--space-2)' }}>
              <span className="badge badge-neutral" style={{ fontWeight: 500, color: 'var(--text-primary)' }}>
                {node}
              </span>
              {idx < arr.length - 1 && <ArrowRight size={14} strokeWidth={1.5} style={{ color: 'var(--text-muted)' }} aria-hidden="true" />}
            </div>
          ))}
        </div>
      </section>

      {/* Stage Details */}
      <div className="grid-2" data-reveal>
        {METHODOLOGY_STAGES.map((stage) => (
          <article key={stage.id} className="surface-card">
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'baseline', gap: 'var(--space-2)', marginBottom: 'var(--space-2)' }}>
              <h2 style={{ fontSize: 'var(--text-base)', margin: 0 }}>
                <span className="mono" style={{ color: 'var(--accent-primary)', marginRight: '8px' }}>
                  {stage.id}
                </span>
                {stage.title}
              </h2>
            </div>
            <div className="mono" style={{ fontSize: 'var(--text-xs)', color: 'var(--text-muted)', marginBottom: 'var(--space-3)' }}>
              {stage.module}
            </div>
            <p style={{ margin: 0, fontSize: 'var(--text-sm)', color: 'var(--text-secondary)' }}>
              {stage.summary}
            </p>
          </article>
        ))}
      </div>

      {/* Optional Advisory LLM Boundary */}
      <section className="surface-subtle" data-reveal>
        <h2 style={{ fontSize: 'var(--text-base)', marginBottom: 'var(--space-2)' }}>
          Advisory-Only LLM Reasoning Boundary
        </h2>
        <p style={{ margin: 0, fontSize: 'var(--text-sm)', color: 'var(--text-secondary)' }}>
          <code className="mono">LLMReasoningAdvisor</code> (<code className="mono">src/reasoning/engine.py</code>) is strictly advisory and isolated behind <code className="mono">BaseReasoningEngine</code>. It cannot override <code className="mono">VerificationDecider</code> verdicts or abstention decisions, and Experiment E remains <code className="mono">NOT_EVALUATED</code> until live API credentials are provisioned.
        </p>
      </section>
    </div>
  );
}
