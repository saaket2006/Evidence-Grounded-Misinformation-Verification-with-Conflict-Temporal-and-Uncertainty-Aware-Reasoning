import { useEffect, useState } from 'react';
import { AlertCircle, Loader2, RefreshCw } from 'lucide-react';
import { VerdictBadge } from '../components/StatusBadge';
import { useSectionReveal } from '../hooks/useMotion';
import {
  loadBenchmarkSuite,
  type BenchmarkSuiteBundle,
  type BenchmarkSuiteKey,
} from '../services/benchmarks';

function formatMetric(val: number | 'N/A' | undefined): string {
  if (val === undefined || val === 'N/A') return 'N/A';
  return val.toFixed(4);
}

export function BenchmarksPage() {
  const [suite, setSuite] = useState<BenchmarkSuiteKey>('fever');
  const [selectedExpKey, setSelectedExpKey] = useState<string>('full_system');
  const [claimFilter, setClaimFilter] = useState<'ALL' | 'CORRECT' | 'INCORRECT' | 'ABSTAINED'>('ALL');
  const [bundle, setBundle] = useState<BenchmarkSuiteBundle | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const scopeRef = useSectionReveal([suite, bundle?.suite]);

  async function fetchSuite(target: BenchmarkSuiteKey) {
    setLoading(true);
    setError(null);
    try {
      const data = await loadBenchmarkSuite(target);
      setBundle(data);
    } catch (err) {
      setBundle(null);
      setError(err instanceof Error ? err.message : 'Failed to load benchmark artifacts.');
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    void fetchSuite(suite);
  }, [suite]);

  const activeExp = bundle?.experiments[selectedExpKey];

  const filteredClaims =
    activeExp?.claims_evaluated.filter((c) => {
      if (claimFilter === 'ALL') return true;
      if (claimFilter === 'CORRECT') return c.correct;
      if (claimFilter === 'INCORRECT') return !c.correct;
      return c.pred_label === 'INSUFFICIENT_EVIDENCE';
    }) ?? [];

  return (
    <div ref={scopeRef} style={{ display: 'flex', flexDirection: 'column', gap: 'var(--space-6)' }}>
      <header className="page-header" data-reveal>
        <h1>Benchmarks</h1>
        <p className="page-description">
          Empirical evaluation loaded directly from regenerated Phase 1.5 JSON artifacts. Authentic FEVER and Controlled synthetic benchmarks are strictly separated.
        </p>
      </header>

      {/* Dataset Switcher */}
      <div className="tablist" role="tablist" aria-label="Benchmark dataset suites" data-reveal>
        <button
          type="button"
          role="tab"
          aria-selected={suite === 'fever'}
          className="tab-btn"
          onClick={() => setSuite('fever')}
        >
          Authentic FEVER Benchmark (N = 60)
        </button>
        <button
          type="button"
          role="tab"
          aria-selected={suite === 'controlled'}
          className="tab-btn"
          onClick={() => setSuite('controlled')}
        >
          Controlled Scenarios Benchmark (N = 9)
        </button>
      </div>

      {loading && (
        <div className="surface-card" style={{ display: 'flex', alignItems: 'center', gap: 'var(--space-3)' }}>
          <Loader2 size={18} className="spin" aria-hidden="true" />
          <span>Loading benchmark artifacts...</span>
        </div>
      )}

      {error && (
        <div className="alert alert-error" role="alert">
          <AlertCircle size={18} strokeWidth={1.75} style={{ flexShrink: 0, marginTop: '2px' }} aria-hidden="true" />
          <div style={{ flex: 1 }}>
            <strong>Benchmark Artifacts Unavailable</strong>
            <p style={{ margin: '4px 0 var(--space-3)' }}>{error}</p>
            <button type="button" className="btn btn-secondary" onClick={() => void fetchSuite(suite)}>
              <RefreshCw size={15} aria-hidden="true" />
              <span>Retry</span>
            </button>
          </div>
        </div>
      )}

      {!loading && !error && bundle && (
        <>
          {/* Dataset Overview */}
          <section className="surface-card" data-reveal>
            <h2 style={{ fontSize: 'var(--text-lg)', marginBottom: 'var(--space-2)' }}>{bundle.title}</h2>
            <p style={{ color: 'var(--text-secondary)', fontSize: 'var(--text-sm)', marginBottom: 'var(--space-3)' }}>
              {bundle.corpusInfo}
            </p>
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: 'var(--space-4)', fontSize: 'var(--text-xs)', color: 'var(--text-muted)' }}>
              <span>
                Dataset: <code className="mono">{bundle.datasetPath}</code>
              </span>
              <span>
                Source artifacts: <code className="mono">{suite === 'fever' ? 'results/' : 'results/controlled/'}</code>
              </span>
              <span>ECE binning: 5 equal-width bins</span>
            </div>
          </section>

          {/* Experiments A-E Comparison Table */}
          <section data-reveal>
            <h2 style={{ fontSize: 'var(--text-lg)', marginBottom: 'var(--space-3)' }}>
              Experiment Comparison (A–E)
            </h2>
            <div className="table-wrap">
              <table className="data-table">
                <thead>
                  <tr>
                    <th>Experiment</th>
                    <th className="num">Accuracy</th>
                    <th className="num">Macro-F1</th>
                    <th className="num">Recall@5</th>
                    <th className="num">MRR</th>
                    <th className="num">ECE</th>
                    <th className="num">Brier (MC)</th>
                    <th className="num">Coverage</th>
                    <th className="num">Selective Acc</th>
                  </tr>
                </thead>
                <tbody>
                  {bundle.summary.map((row) => {
                    const isExpE = row.Accuracy === 'N/A';
                    return (
                      <tr key={row.Experiment}>
                        <td style={{ fontWeight: isExpE ? 400 : 500, color: isExpE ? 'var(--text-muted)' : 'var(--text-primary)' }}>
                          {row.Experiment}
                        </td>
                        <td className="num">{formatMetric(row.Accuracy)}</td>
                        <td className="num">{formatMetric(row['Macro-F1'])}</td>
                        <td className="num">{formatMetric(row['Recall@5'])}</td>
                        <td className="num">{formatMetric(row.MRR)}</td>
                        <td className="num">{formatMetric(row.ECE)}</td>
                        <td className="num">{formatMetric(row['Brier (MC)'])}</td>
                        <td className="num">{formatMetric(row.Coverage)}</td>
                        <td className="num">{formatMetric(row['Selective Acc'])}</td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          </section>

          {/* Detailed Experiment Inspector */}
          <section className="surface-card" data-reveal>
            <div style={{ display: 'flex', flexWrap: 'wrap', alignItems: 'center', justifyContent: 'space-between', gap: 'var(--space-3)', marginBottom: 'var(--space-4)' }}>
              <h2 style={{ margin: 0, fontSize: 'var(--text-lg)' }}>Detailed Experiment Diagnostics</h2>
              <div>
                <label htmlFor="exp-select" className="field-label" style={{ display: 'inline', marginRight: 'var(--space-2)' }}>
                  Inspect experiment:
                </label>
                <select
                  id="exp-select"
                  className="select"
                  style={{ width: 'auto', display: 'inline-block' }}
                  value={selectedExpKey}
                  onChange={(e) => setSelectedExpKey(e.target.value)}
                >
                  <option value="baseline">Exp A: Baseline</option>
                  <option value="evidence_aware">Exp B: Evidence-Aware</option>
                  <option value="temporal_conflict">Exp C: Conflict & Temporal</option>
                  <option value="full_system">Exp D: Full Proposed System</option>
                  <option value="llm_assisted">Exp E: LLM-Assisted</option>
                </select>
              </div>
            </div>

            {!activeExp ? (
              <div className="alert">Experiment artifact not available.</div>
            ) : activeExp.llm_status === 'NOT_EVALUATED' ? (
              <div className="alert alert-warning">
                <AlertCircle size={18} strokeWidth={1.75} style={{ flexShrink: 0, marginTop: '2px' }} aria-hidden="true" />
                <div>
                  <strong>N/A — Not Evaluated</strong>
                  <p style={{ margin: '4px 0 0' }}>
                    {activeExp.note ?? 'Experiment E was not evaluated because no live LLM API credentials were configured.'}
                  </p>
                </div>
              </div>
            ) : (
              <div style={{ display: 'flex', flexDirection: 'column', gap: 'var(--space-5)' }}>
                {/* Retrieval, Calibration, Abstention */}
                <div className="grid-3">
                  <div className="surface-subtle" style={{ padding: 'var(--space-4)' }}>
                    <div style={{ fontWeight: 600, fontSize: 'var(--text-sm)', marginBottom: 'var(--space-2)' }}>
                      Evidence Retrieval
                    </div>
                    <div style={{ display: 'flex', flexDirection: 'column', gap: '4px', fontSize: 'var(--text-sm)' }}>
                      <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                        <span>Recall@5</span>
                        <span className="mono">{activeExp.retrieval_metrics?.['recall@5'].toFixed(4)}</span>
                      </div>
                      <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                        <span>Precision@5</span>
                        <span className="mono">{activeExp.retrieval_metrics?.['precision@5'].toFixed(4)}</span>
                      </div>
                      <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                        <span>MRR</span>
                        <span className="mono">{activeExp.retrieval_metrics?.mrr.toFixed(4)}</span>
                      </div>
                    </div>
                  </div>

                  <div className="surface-subtle" style={{ padding: 'var(--space-4)' }}>
                    <div style={{ fontWeight: 600, fontSize: 'var(--text-sm)', marginBottom: 'var(--space-2)' }}>
                      Uncertainty Calibration
                    </div>
                    <div style={{ display: 'flex', flexDirection: 'column', gap: '4px', fontSize: 'var(--text-sm)' }}>
                      <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                        <span>ECE (5 bins)</span>
                        <span className="mono">{activeExp.calibration_metrics?.ece.toFixed(4)}</span>
                      </div>
                      <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                        <span>Multiclass Brier</span>
                        <span className="mono">{activeExp.calibration_metrics?.multiclass_brier.toFixed(4)}</span>
                      </div>
                      <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                        <span>Normalized Brier</span>
                        <span className="mono">{activeExp.calibration_metrics?.normalized_brier.toFixed(4)}</span>
                      </div>
                    </div>
                  </div>

                  <div className="surface-subtle" style={{ padding: 'var(--space-4)' }}>
                    <div style={{ fontWeight: 600, fontSize: 'var(--text-sm)', marginBottom: 'var(--space-2)' }}>
                      Selective Prediction
                    </div>
                    <div style={{ display: 'flex', flexDirection: 'column', gap: '4px', fontSize: 'var(--text-sm)' }}>
                      <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                        <span>Coverage</span>
                        <span className="mono">{activeExp.abstention_metrics?.coverage.toFixed(4)}</span>
                      </div>
                      <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                        <span>Selective Accuracy</span>
                        <span className="mono">{activeExp.abstention_metrics?.selective_accuracy.toFixed(4)}</span>
                      </div>
                      <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                        <span>Selective Risk</span>
                        <span className="mono">{activeExp.abstention_metrics?.selective_risk.toFixed(4)}</span>
                      </div>
                    </div>
                  </div>
                </div>

                {/* Per-Class & Confusion Matrix */}
                {activeExp.verification_metrics && (
                  <div className="grid-2">
                    <div>
                      <h3 style={{ fontSize: 'var(--text-base)', marginBottom: 'var(--space-3)' }}>Per-Class Performance</h3>
                      <div className="table-wrap">
                        <table className="data-table">
                          <thead>
                            <tr>
                              <th>Class</th>
                              <th className="num">Precision</th>
                              <th className="num">Recall</th>
                              <th className="num">F1</th>
                              <th className="num">Support</th>
                            </tr>
                          </thead>
                          <tbody>
                            {activeExp.verification_metrics.labels.map((lbl) => {
                              const m = activeExp.verification_metrics?.per_class[lbl];
                              return (
                                <tr key={lbl}>
                                  <td className="mono" style={{ fontSize: 'var(--text-xs)' }}>{lbl}</td>
                                  <td className="num">{m?.precision.toFixed(4)}</td>
                                  <td className="num">{m?.recall.toFixed(4)}</td>
                                  <td className="num">{m?.f1.toFixed(4)}</td>
                                  <td className="num">{m?.support}</td>
                                </tr>
                              );
                            })}
                          </tbody>
                        </table>
                      </div>
                    </div>

                    <div>
                      <h3 style={{ fontSize: 'var(--text-base)', marginBottom: 'var(--space-3)' }}>Confusion Matrix (True × Pred)</h3>
                      <div className="table-wrap">
                        <table className="data-table">
                          <thead>
                            <tr>
                              <th>True \ Pred</th>
                              {activeExp.verification_metrics.labels.map((l) => (
                                <th key={l} className="num" style={{ fontSize: 'var(--text-xs)' }}>
                                  {l === 'INSUFFICIENT_EVIDENCE' ? 'INSUFF' : l.slice(0, 4)}
                                </th>
                              ))}
                            </tr>
                          </thead>
                          <tbody>
                            {activeExp.verification_metrics.confusion_matrix.map((row, rIdx) => (
                              <tr key={activeExp.verification_metrics!.labels[rIdx]}>
                                <td className="mono" style={{ fontSize: 'var(--text-xs)' }}>
                                  {activeExp.verification_metrics!.labels[rIdx] === 'INSUFFICIENT_EVIDENCE'
                                    ? 'INSUFF'
                                    : activeExp.verification_metrics!.labels[rIdx].slice(0, 4)}
                                </td>
                                {row.map((val, cIdx) => (
                                  <td
                                    key={cIdx}
                                    className="num"
                                    style={{
                                      fontWeight: rIdx === cIdx ? 600 : 400,
                                      backgroundColor: rIdx === cIdx ? 'var(--accent-soft)' : undefined,
                                    }}
                                  >
                                    {val}
                                  </td>
                                ))}
                              </tr>
                            ))}
                          </tbody>
                        </table>
                      </div>
                    </div>
                  </div>
                )}

                {/* Claim-Level Predictions */}
                <div>
                  <div style={{ display: 'flex', flexWrap: 'wrap', alignItems: 'center', justifyContent: 'space-between', gap: 'var(--space-3)', marginBottom: 'var(--space-3)' }}>
                    <h3 style={{ margin: 0, fontSize: 'var(--text-base)' }}>
                      Claim-Level Results ({filteredClaims.length} / {activeExp.claims_evaluated.length})
                    </h3>
                    <div className="tablist" style={{ marginBottom: 0, borderBottom: 'none', paddingBottom: 0 }}>
                      {(['ALL', 'CORRECT', 'INCORRECT', 'ABSTAINED'] as const).map((f) => (
                        <button
                          key={f}
                          type="button"
                          className="tab-btn"
                          aria-selected={claimFilter === f}
                          onClick={() => setClaimFilter(f)}
                        >
                          {f.charAt(0) + f.slice(1).toLowerCase()}
                        </button>
                      ))}
                    </div>
                  </div>

                  <div className="table-wrap" style={{ maxHeight: '420px', overflowY: 'auto' }}>
                    <table className="data-table">
                      <thead>
                        <tr>
                          <th>ID</th>
                          <th>Claim</th>
                          <th>True</th>
                          <th>Predicted</th>
                          <th className="num">Conf</th>
                          <th className="num">Unc</th>
                        </tr>
                      </thead>
                      <tbody>
                        {filteredClaims.map((item) => (
                          <tr key={item.id}>
                            <td className="mono" style={{ fontSize: 'var(--text-xs)', whiteSpace: 'nowrap' }}>{item.id}</td>
                            <td style={{ minWidth: '240px' }}>{item.claim}</td>
                            <td><VerdictBadge verdict={item.true_label} /></td>
                            <td><VerdictBadge verdict={item.pred_label} /></td>
                            <td className="num">{(item.confidence * 100).toFixed(1)}%</td>
                            <td className="num">{(item.uncertainty * 100).toFixed(1)}%</td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </div>
              </div>
            )}
          </section>
        </>
      )}
    </div>
  );
}
