import { useEffect, useState } from 'react';
import {
  AlertCircle,
  AlertTriangle,
  CheckCircle2,
  FlaskConical,
  Loader2,
  RefreshCw,
  ShieldCheck,
} from 'lucide-react';
import {
  BudgetTradeoffChart,
  StageProfilingChart,
  SuiteComparisonChart,
} from '../components/BenchmarkCharts';
import { VerdictBadge } from '../components/StatusBadge';
import { useSectionReveal } from '../hooks/useMotion';
import {
  loadBenchmarkSuiteBundle,
  loadResearchBundle,
  type BenchmarkSuiteBundle,
  type ResearchBundle,
} from '../services/benchmarks';
import type {
  ArtifactIntegrity,
  BenchmarkSuiteKey,
  BenchmarkTabKey,
  ExperimentIndexItem,
  ExperimentKey,
  HistoricalProvenance,
} from '../types/benchmarks';

function formatMetric(val: number | 'N/A' | null | undefined, digits = 4): string {
  if (val === undefined || val === null || val === 'N/A') return 'N/A';
  return val.toFixed(digits);
}

function shortHash(hash: string | null | undefined): string {
  if (!hash) return 'unrecorded';
  return `${hash.slice(0, 12)}…`;
}

function IntegrityBadge({ integrity }: { integrity: ArtifactIntegrity }) {
  if (integrity.status === 'valid') {
    return (
      <span className="badge badge-supported mono" title={integrity.actual_sha256 ?? undefined}>
        <ShieldCheck size={13} aria-hidden="true" />
        <span>SHA-256 verified ({shortHash(integrity.actual_sha256)})</span>
      </span>
    );
  }
  if (integrity.status === 'unverified_hash') {
    return (
      <span className="badge badge-neutral mono" title={integrity.actual_sha256 ?? undefined}>
        <ShieldCheck size={13} aria-hidden="true" />
        <span>SHA-256 computed ({shortHash(integrity.actual_sha256)}) · no sidecar hash</span>
      </span>
    );
  }
  return (
    <span className="badge badge-contradicted mono">
      <AlertTriangle size={13} aria-hidden="true" />
      <span>{integrity.status.toUpperCase()}</span>
    </span>
  );
}

function ExperimentStatusBadge({ item }: { item: ExperimentIndexItem }) {
  if (item.status === 'available') {
    return (
      <span className="badge badge-supported">
        <CheckCircle2 size={13} aria-hidden="true" />
        <span>Available</span>
      </span>
    );
  }
  if (item.status === 'not_evaluated') {
    return (
      <span className="badge badge-insufficient">
        <AlertTriangle size={13} aria-hidden="true" />
        <span className="mono">NOT_EVALUATED</span>
      </span>
    );
  }
  return (
    <span className="badge badge-contradicted">
      <AlertCircle size={13} aria-hidden="true" />
      <span className="mono">{item.status.toUpperCase()}</span>
    </span>
  );
}

function ProvenancePanel({
  integrity,
  provenance,
  title = 'Artifact Integrity & Historical Provenance',
}: {
  integrity: ArtifactIntegrity;
  provenance: HistoricalProvenance;
  title?: string;
}) {
  return (
    <div className="surface-subtle" style={{ padding: 'var(--space-4)' }}>
      <div
        style={{
          display: 'flex',
          flexWrap: 'wrap',
          justifyContent: 'space-between',
          alignItems: 'center',
          gap: 'var(--space-2)',
          marginBottom: 'var(--space-3)',
        }}
      >
        <span style={{ fontWeight: 600, fontSize: 'var(--text-sm)' }}>{title}</span>
        <IntegrityBadge integrity={integrity} />
      </div>
      <div
        style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))',
          gap: 'var(--space-2) var(--space-4)',
          fontSize: 'var(--text-xs)',
          color: 'var(--text-secondary)',
        }}
      >
        <div>
          Path: <code className="mono">{integrity.relative_path}</code>
        </div>
        <div>
          Size:{' '}
          <span className="mono">
            {integrity.byte_size !== null ? `${integrity.byte_size.toLocaleString()} B` : 'N/A'}
          </span>
        </div>
        <div>
          Profile: <code className="mono">{provenance.config_profile ?? 'unrecorded'}</code>
        </div>
        <div>
          Split: <code className="mono">{provenance.dataset_split ?? 'unrecorded'}</code>
        </div>
        <div>
          Script: <code className="mono">{provenance.generating_script ?? 'unrecorded'}</code>
        </div>
        <div>
          Sidecar recorded:{' '}
          <span className="mono">{provenance.recorded_in_sidecar ? 'yes' : 'no'}</span>
        </div>
      </div>
      {provenance.missing_provenance_fields.length > 0 && (
        <p style={{ margin: 'var(--space-2) 0 0', fontSize: 'var(--text-xs)', color: 'var(--text-muted)' }}>
          Unrecorded historical fields (kept <code className="mono">null</code>):{' '}
          <span className="mono">{provenance.missing_provenance_fields.join(', ')}</span>
        </p>
      )}
    </div>
  );
}

export function BenchmarksPage() {
  const [activeTab, setActiveTab] = useState<BenchmarkTabKey>('fever');
  const [selectedExpKey, setSelectedExpKey] = useState<ExperimentKey>('full_system');
  const [claimFilter, setClaimFilter] = useState<'ALL' | 'CORRECT' | 'INCORRECT' | 'ABSTAINED'>('ALL');

  const [bundle, setBundle] = useState<BenchmarkSuiteBundle | null>(null);
  const [suiteLoading, setSuiteLoading] = useState(true);
  const [suiteError, setSuiteError] = useState<string | null>(null);

  const [research, setResearch] = useState<ResearchBundle | null>(null);
  const [researchLoading, setResearchLoading] = useState(false);
  const [budgetSplit, setBudgetSplit] = useState<string>('test');
  const [profileKey, setProfileKey] = useState<string>('controlled');
  const [profileSplit, setProfileSplit] = useState<string>('controlled_test');

  const scopeRef = useSectionReveal([activeTab, bundle?.suite.suite_id, research?.expandedBudgets?.title]);

  async function fetchSuite(target: BenchmarkSuiteKey) {
    setSuiteLoading(true);
    setSuiteError(null);
    try {
      const data = await loadBenchmarkSuiteBundle(target);
      setBundle(data);
    } catch (err) {
      setBundle(null);
      setSuiteError(err instanceof Error ? err.message : 'Failed to load benchmark suite.');
    } finally {
      setSuiteLoading(false);
    }
  }

  async function fetchResearch() {
    setResearchLoading(true);
    try {
      const data = await loadResearchBundle();
      setResearch(data);
      const firstBudgetSplits = data.expandedBudgets?.budgets[0]?.splits;
      if (firstBudgetSplits) {
        const splitKeys = Object.keys(firstBudgetSplits);
        if (splitKeys.length > 0 && !splitKeys.includes(budgetSplit)) {
          setBudgetSplit(splitKeys.includes('test') ? 'test' : splitKeys[0]);
        }
      }
      const firstProfile = data.profiling?.profiles[0];
      if (firstProfile) {
        setProfileKey(firstProfile.profile_key);
        const pSplits = Object.keys(firstProfile.splits);
        if (pSplits.length > 0) {
          setProfileSplit(pSplits[0]);
        }
      }
    } finally {
      setResearchLoading(false);
    }
  }

  useEffect(() => {
    if (activeTab === 'research') {
      if (!research && !researchLoading) {
        void fetchResearch();
      }
      return;
    }
    void fetchSuite(activeTab);
  }, [activeTab]);

  const activeExp = bundle?.experiments[selectedExpKey];
  const activeExpIndex = bundle?.suite.experiments.find((e) => e.experiment_key === selectedExpKey);
  const activeExpError = bundle?.experimentErrors[selectedExpKey];
  const unavailableEntries = bundle
    ? bundle.suite.experiments.filter(
        (e) => e.status === 'unavailable' || e.status === 'invalid' || bundle.experimentErrors[e.experiment_key],
      )
    : [];

  const filteredClaims =
    activeExp?.claims_evaluated.filter((c) => {
      if (claimFilter === 'ALL') return true;
      if (claimFilter === 'CORRECT') return c.correct;
      if (claimFilter === 'INCORRECT') return !c.correct;
      return c.pred_label === 'INSUFFICIENT_EVIDENCE';
    }) ?? [];

  const selectedProfile = research?.profiling?.profiles.find((p) => p.profile_key === profileKey);
  const selectedProfileSplit = selectedProfile?.splits[profileSplit];

  return (
    <div ref={scopeRef} style={{ display: 'flex', flexDirection: 'column', gap: 'var(--space-6)' }}>
      <header className="page-header" data-reveal>
        <h1>Benchmarks &amp; Research Artifacts</h1>
        <p className="page-description">
          Empirical evaluation served from verified backend artifacts via <code className="mono">/api/benchmarks</code>.
          Authentic FEVER benchmarks, curated synthetic scenarios, and exploratory research evaluations are strictly separated.
        </p>
      </header>

      {/* Three Scientifically Distinct Tabs */}
      <div className="tablist" role="tablist" aria-label="Benchmark and research sections" data-reveal>
        <button
          type="button"
          role="tab"
          aria-selected={activeTab === 'fever'}
          className="tab-btn"
          onClick={() => setActiveTab('fever')}
        >
          Authentic FEVER Benchmark (N = 60)
        </button>
        <button
          type="button"
          role="tab"
          aria-selected={activeTab === 'controlled'}
          className="tab-btn"
          onClick={() => setActiveTab('controlled')}
        >
          Controlled Scenarios Benchmark (N = 9)
        </button>
        <button
          type="button"
          role="tab"
          aria-selected={activeTab === 'research'}
          className="tab-btn"
          onClick={() => setActiveTab('research')}
        >
          Expanded Research &amp; Profiling (Exploratory)
        </button>
      </div>

      {/* Primary Suites: FEVER & Controlled */}
      {activeTab !== 'research' && (
        <>
          {suiteLoading && (
            <div className="surface-card" style={{ display: 'flex', alignItems: 'center', gap: 'var(--space-3)' }}>
              <Loader2 size={18} className="spin" aria-hidden="true" />
              <span>Loading benchmark suite artifacts...</span>
            </div>
          )}

          {suiteError && (
            <div className="alert alert-error" role="alert">
              <AlertCircle size={18} strokeWidth={1.75} style={{ flexShrink: 0, marginTop: '2px' }} aria-hidden="true" />
              <div style={{ flex: 1 }}>
                <strong>Benchmark Suite Unavailable</strong>
                <p style={{ margin: '4px 0 var(--space-3)' }}>{suiteError}</p>
                <button type="button" className="btn btn-secondary" onClick={() => void fetchSuite(activeTab)}>
                  <RefreshCw size={15} aria-hidden="true" />
                  <span>Retry</span>
                </button>
              </div>
            </div>
          )}

          {!suiteLoading && !suiteError && bundle && (
            <>
              {/* Suite Scope & Limitations Card */}
              <section className="surface-card" data-reveal>
                <div
                  style={{
                    display: 'flex',
                    flexWrap: 'wrap',
                    justifyContent: 'space-between',
                    alignItems: 'flex-start',
                    gap: 'var(--space-3)',
                    marginBottom: 'var(--space-3)',
                  }}
                >
                  <div>
                    <div style={{ display: 'flex', flexWrap: 'wrap', alignItems: 'center', gap: 'var(--space-2)', marginBottom: '6px' }}>
                      <span className="badge badge-accent">
                        {bundle.suite.is_synthetic ? 'Curated Synthetic Suite' : 'Primary Authentic Benchmark'}
                      </span>
                      <span className="badge badge-neutral mono">N = {bundle.suite.num_claims}</span>
                      <span className="badge badge-neutral mono">
                        {bundle.suite.ece_bins} ECE bins
                      </span>
                    </div>
                    <h2 style={{ fontSize: 'var(--text-lg)', margin: 0 }}>{bundle.suite.title}</h2>
                  </div>
                  <IntegrityBadge integrity={bundle.suite.summary_integrity} />
                </div>

                <p style={{ color: 'var(--text-secondary)', fontSize: 'var(--text-sm)', marginBottom: 'var(--space-3)' }}>
                  {bundle.suite.corpus_info}
                </p>

                {bundle.suite.suite_id === 'fever' ? (
                  <div className="alert alert-warning" style={{ marginBottom: 'var(--space-3)' }}>
                    <AlertTriangle size={16} style={{ flexShrink: 0, marginTop: '2px' }} aria-hidden="true" />
                    <div>
                      <strong>Corpus Coverage Limitation (22.5%):</strong> Only 22.5% of the 40 verifiable FEVER claims have
                      gold evidence present in the 100-abstract Wikipedia corpus (zero synthetic passages). Absent-evidence
                      claims evaluate abstention and retrieval boundaries rather than passage-reading accuracy.
                    </div>
                  </div>
                ) : (
                  <div className="alert" style={{ marginBottom: 'var(--space-3)' }}>
                    <FlaskConical size={16} style={{ flexShrink: 0, marginTop: '2px' }} aria-hidden="true" />
                    <div>
                      <strong>Curated Synthetic Evaluation (N = 9):</strong> Evaluates 9 controlled scenarios over 20
                      synthetic passages targeting conflicting financial audits, temporal superseding, and ungrounded
                      claims. Do not extrapolate synthetic scores to open-domain accuracy.
                    </div>
                  </div>
                )}

                <div
                  style={{
                    display: 'flex',
                    flexWrap: 'wrap',
                    gap: 'var(--space-4)',
                    fontSize: 'var(--text-xs)',
                    color: 'var(--text-muted)',
                  }}
                >
                  <span>
                    Dataset: <code className="mono">{bundle.suite.dataset_path}</code>
                  </span>
                  <span>
                    Summary artifact: <code className="mono">{bundle.suite.summary_integrity.relative_path}</code>
                  </span>
                  <span>
                    Experiment A: <strong style={{ color: 'var(--text-secondary)' }}>Retrieval-disabled baseline</strong>{' '}
                    (Recall@5 = 0.0000 by design)
                  </span>
                </div>
              </section>

              {/* Partial / Unavailable Artifact Disclosure */}
              {unavailableEntries.length > 0 && (
                <div className="alert alert-warning" role="status">
                  <AlertTriangle size={18} style={{ flexShrink: 0, marginTop: '2px' }} aria-hidden="true" />
                  <div>
                    <strong>Partial Experiment Availability</strong>
                    <p style={{ margin: '4px 0 0' }}>
                      Some experiment artifacts could not be loaded:{' '}
                      <span className="mono">
                        {unavailableEntries.map((e) => `${e.experiment_key} (${e.status})`).join(', ')}
                      </span>
                      . Available experiments remain inspectable below.
                    </p>
                  </div>
                </div>
              )}

              {/* Summary Table */}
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
                      {bundle.suite.summary.map((row) => {
                        const isExpE = row.Accuracy === 'N/A';
                        const isExpA = /Experiment A|Baseline/i.test(row.Experiment);
                        return (
                          <tr key={row.Experiment}>
                            <td
                              style={{
                                fontWeight: isExpE ? 400 : 500,
                                color: isExpE ? 'var(--text-muted)' : 'var(--text-primary)',
                              }}
                            >
                              <div>{row.Experiment}</div>
                              {isExpA && (
                                <div style={{ fontSize: 'var(--text-xs)', color: 'var(--text-muted)' }}>
                                  Retrieval disabled (direct claim classification)
                                </div>
                              )}
                              {isExpE && (
                                <div style={{ fontSize: 'var(--text-xs)', color: 'var(--status-insufficient-fg)' }}>
                                  NOT_EVALUATED — never treated as 0
                                </div>
                              )}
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

              {/* Lightweight Pure SVG/CSS Comparison Chart */}
              <section data-reveal>
                <SuiteComparisonChart summary={bundle.suite.summary} title={bundle.suite.title} />
              </section>

              {/* Detailed Experiment Inspector */}
              <section className="surface-card" data-reveal>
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
                  <div style={{ display: 'flex', flexWrap: 'wrap', alignItems: 'center', gap: 'var(--space-2)' }}>
                    <h2 style={{ margin: 0, fontSize: 'var(--text-lg)' }}>Detailed Experiment Diagnostics</h2>
                    {activeExpIndex && <ExperimentStatusBadge item={activeExpIndex} />}
                  </div>
                  <div>
                    <label
                      htmlFor="exp-select"
                      className="field-label"
                      style={{ display: 'inline', marginRight: 'var(--space-2)' }}
                    >
                      Inspect experiment:
                    </label>
                    <select
                      id="exp-select"
                      className="select"
                      style={{ width: 'auto', display: 'inline-block' }}
                      value={selectedExpKey}
                      onChange={(e) => setSelectedExpKey(e.target.value as ExperimentKey)}
                    >
                      <option value="baseline">Exp A: Baseline (Retrieval Disabled)</option>
                      <option value="evidence_aware">Exp B: Evidence-Aware</option>
                      <option value="temporal_conflict">Exp C: Conflict &amp; Temporal</option>
                      <option value="full_system">Exp D: Full Proposed System</option>
                      <option value="llm_assisted">Exp E: LLM-Assisted (NOT_EVALUATED)</option>
                    </select>
                  </div>
                </div>

                {activeExpError && !activeExp ? (
                  <div className="alert alert-error" role="alert">
                    <AlertCircle size={18} style={{ flexShrink: 0, marginTop: '2px' }} aria-hidden="true" />
                    <div>
                      <strong>Experiment Artifact Unavailable</strong>
                      <p style={{ margin: '4px 0 0' }}>{activeExpError}</p>
                    </div>
                  </div>
                ) : !activeExp ? (
                  <div className="alert">Experiment artifact not available.</div>
                ) : activeExp.llm_status === 'NOT_EVALUATED' ? (
                  <div style={{ display: 'flex', flexDirection: 'column', gap: 'var(--space-4)' }}>
                    <div className="alert alert-warning">
                      <AlertTriangle size={18} strokeWidth={1.75} style={{ flexShrink: 0, marginTop: '2px' }} aria-hidden="true" />
                      <div>
                        <strong>NOT_EVALUATED — Experiment E Not Run</strong>
                        <p style={{ margin: '4px 0 0' }}>
                          {activeExp.note ??
                            'Experiment E was not evaluated because no live LLM API credentials were configured. Metric fields are null (never zero).'}
                        </p>
                      </div>
                    </div>
                    <ProvenancePanel
                      integrity={activeExp.integrity}
                      provenance={activeExp.historical_provenance}
                    />
                  </div>
                ) : (
                  <div style={{ display: 'flex', flexDirection: 'column', gap: 'var(--space-5)' }}>
                    {selectedExpKey === 'baseline' && (
                      <div className="alert">
                        <AlertCircle size={16} style={{ flexShrink: 0, marginTop: '2px' }} aria-hidden="true" />
                        <div>
                          <strong>Retrieval Disabled (Experiment A):</strong> Direct claim-only baseline with no
                          evidence retrieval. Retrieval metrics (<span className="mono">Recall@5</span>,{' '}
                          <span className="mono">Precision@5</span>, <span className="mono">MRR</span>) are{' '}
                          <span className="mono">0.0000</span> because retrieval is disabled.
                        </div>
                      </div>
                    )}

                    {/* Retrieval, Calibration, Abstention */}
                    <div className="grid-3">
                      <div className="surface-subtle" style={{ padding: 'var(--space-4)' }}>
                        <div style={{ fontWeight: 600, fontSize: 'var(--text-sm)', marginBottom: 'var(--space-2)' }}>
                          Evidence Retrieval
                        </div>
                        <div style={{ display: 'flex', flexDirection: 'column', gap: '4px', fontSize: 'var(--text-sm)' }}>
                          <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                            <span>Recall@5</span>
                            <span className="mono">{formatMetric(activeExp.retrieval_metrics?.['recall@5'])}</span>
                          </div>
                          <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                            <span>Precision@5</span>
                            <span className="mono">{formatMetric(activeExp.retrieval_metrics?.['precision@5'])}</span>
                          </div>
                          <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                            <span>MRR</span>
                            <span className="mono">{formatMetric(activeExp.retrieval_metrics?.mrr)}</span>
                          </div>
                        </div>
                      </div>

                      <div className="surface-subtle" style={{ padding: 'var(--space-4)' }}>
                        <div style={{ fontWeight: 600, fontSize: 'var(--text-sm)', marginBottom: 'var(--space-2)' }}>
                          Uncertainty Calibration
                        </div>
                        <div style={{ display: 'flex', flexDirection: 'column', gap: '4px', fontSize: 'var(--text-sm)' }}>
                          <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                            <span>ECE ({bundle.suite.ece_bins} bins)</span>
                            <span className="mono">{formatMetric(activeExp.calibration_metrics?.ece)}</span>
                          </div>
                          <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                            <span>Multiclass Brier</span>
                            <span className="mono">{formatMetric(activeExp.calibration_metrics?.multiclass_brier)}</span>
                          </div>
                          <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                            <span>Normalized Brier</span>
                            <span className="mono">{formatMetric(activeExp.calibration_metrics?.normalized_brier)}</span>
                          </div>
                        </div>
                      </div>

                      <div className="surface-subtle" style={{ padding: 'var(--space-4)' }}>
                        <div style={{ fontWeight: 600, fontSize: 'var(--text-sm)', marginBottom: 'var(--space-2)' }}>
                          Selective Prediction
                        </div>
                        <div style={{ display: 'flex', flexDirection: 'column', gap: '4px', fontSize: 'var(--text-sm)' }}>
                          <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                            <span>Coverage ({activeExp.abstention_metrics?.covered_count ?? 0}/{activeExp.abstention_metrics?.total_count ?? activeExp.num_claims})</span>
                            <span className="mono">{formatMetric(activeExp.abstention_metrics?.coverage)}</span>
                          </div>
                          <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                            <span>Selective Accuracy</span>
                            <span className="mono">{formatMetric(activeExp.abstention_metrics?.selective_accuracy)}</span>
                          </div>
                          <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                            <span>Selective Risk</span>
                            <span className="mono">{formatMetric(activeExp.abstention_metrics?.selective_risk)}</span>
                          </div>
                        </div>
                      </div>
                    </div>

                    <ProvenancePanel
                      integrity={activeExp.integrity}
                      provenance={activeExp.historical_provenance}
                    />

                    {/* Per-Class & Confusion Matrix */}
                    {activeExp.verification_metrics && (
                      <div className="grid-2">
                        <div>
                          <h3 style={{ fontSize: 'var(--text-base)', marginBottom: 'var(--space-3)' }}>
                            Per-Class Performance
                          </h3>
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
                                      <td className="num">{formatMetric(m?.precision)}</td>
                                      <td className="num">{formatMetric(m?.recall)}</td>
                                      <td className="num">{formatMetric(m?.f1)}</td>
                                      <td className="num">{m?.support}</td>
                                    </tr>
                                  );
                                })}
                              </tbody>
                            </table>
                          </div>
                        </div>

                        <div>
                          <h3 style={{ fontSize: 'var(--text-base)', marginBottom: 'var(--space-3)' }}>
                            Confusion Matrix (True × Pred)
                          </h3>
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
                                <td className="mono" style={{ fontSize: 'var(--text-xs)', whiteSpace: 'nowrap' }}>
                                  {item.id}
                                </td>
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
        </>
      )}

      {/* Exploratory Research & Diagnostic Profiling Tab */}
      {activeTab === 'research' && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: 'var(--space-6)' }}>
          <div className="alert alert-warning" data-reveal>
            <FlaskConical size={18} style={{ flexShrink: 0, marginTop: '2px' }} aria-hidden="true" />
            <div>
              <strong>Exploratory Research &amp; Hardware-Dependent Diagnostics</strong>
              <p style={{ margin: '4px 0 0' }}>
                These results are strictly separated from the primary FEVER (N = 60) and Controlled (N = 9) benchmark
                suites. Passage-budget sweeps are exploratory, and profiling timings are hardware-dependent diagnostics.
              </p>
            </div>
          </div>

          {researchLoading && (
            <div className="surface-card" style={{ display: 'flex', alignItems: 'center', gap: 'var(--space-3)' }}>
              <Loader2 size={18} className="spin" aria-hidden="true" />
              <span>Loading exploratory research and profiling artifacts...</span>
            </div>
          )}

          {!researchLoading && research && (
            <>
              {/* Section 1: Expanded Passage-Budget Evaluation */}
              <section className="surface-card" data-reveal>
                <div
                  style={{
                    display: 'flex',
                    flexWrap: 'wrap',
                    justifyContent: 'space-between',
                    alignItems: 'flex-start',
                    gap: 'var(--space-3)',
                    marginBottom: 'var(--space-3)',
                  }}
                >
                  <div>
                    <div style={{ display: 'flex', flexWrap: 'wrap', gap: 'var(--space-2)', marginBottom: '6px' }}>
                      <span className="badge badge-insufficient">Exploratory Research Evaluation</span>
                      {research.expandedBudgets && (
                        <span className="badge badge-neutral mono">
                          profile: {research.expandedBudgets.config_profile}
                        </span>
                      )}
                    </div>
                    <h2 style={{ margin: 0, fontSize: 'var(--text-lg)' }}>
                      {research.expandedBudgets?.title ?? 'Expanded Passage-Budget Evaluation'}
                    </h2>
                  </div>
                  {research.expandedBudgets && <IntegrityBadge integrity={research.expandedBudgets.integrity} />}
                </div>

                {research.expandedBudgetsError && (
                  <div className="alert alert-error" role="alert">
                    <AlertCircle size={18} style={{ flexShrink: 0, marginTop: '2px' }} aria-hidden="true" />
                    <div style={{ flex: 1 }}>
                      <strong>Expanded Budget Artifact Unavailable</strong>
                      <p style={{ margin: '4px 0 var(--space-3)' }}>{research.expandedBudgetsError}</p>
                      <button type="button" className="btn btn-secondary" onClick={() => void fetchResearch()}>
                        <RefreshCw size={15} aria-hidden="true" />
                        <span>Retry</span>
                      </button>
                    </div>
                  </div>
                )}

                {research.expandedBudgets && (
                  <div style={{ display: 'flex', flexDirection: 'column', gap: 'var(--space-4)' }}>
                    <p style={{ margin: 0, color: 'var(--text-secondary)', fontSize: 'var(--text-sm)' }}>
                      {research.expandedBudgets.description}
                    </p>

                    {research.expandedBudgets.caveats.length > 0 && (
                      <ul style={{ margin: 0, paddingLeft: '1.25rem', fontSize: 'var(--text-xs)', color: 'var(--text-secondary)' }}>
                        {research.expandedBudgets.caveats.map((caveat, idx) => (
                          <li key={idx}>{caveat}</li>
                        ))}
                      </ul>
                    )}

                    <div style={{ display: 'flex', flexWrap: 'wrap', alignItems: 'center', justifyContent: 'space-between', gap: 'var(--space-3)' }}>
                      <div style={{ fontSize: 'var(--text-xs)', color: 'var(--text-muted)' }}>
                        Splits: <span className="mono">{research.expandedBudgets.dataset_and_splits.join(' | ')}</span>
                      </div>
                      <div style={{ display: 'flex', alignItems: 'center', gap: 'var(--space-2)' }}>
                        <label htmlFor="budget-split-select" className="field-label" style={{ margin: 0 }}>
                          Split:
                        </label>
                        <select
                          id="budget-split-select"
                          className="select"
                          style={{ width: 'auto' }}
                          value={budgetSplit}
                          onChange={(e) => setBudgetSplit(e.target.value)}
                        >
                          {Object.keys(research.expandedBudgets.budgets[0]?.splits ?? {}).map((s) => (
                            <option key={s} value={s}>
                              {s}
                            </option>
                          ))}
                        </select>
                      </div>
                    </div>

                    <div className="table-wrap">
                      <table className="data-table">
                        <thead>
                          <tr>
                            <th>Budget</th>
                            <th className="num">N</th>
                            <th className="num">Avg Reranked</th>
                            <th className="num">E2E ms/claim</th>
                            <th className="num">All-Claims Acc</th>
                            <th className="num">Macro-F1</th>
                            <th className="num">In-Corpus Acc</th>
                            <th className="num">In-Corpus Recall@5</th>
                            <th className="num">Verdict Δ vs Null</th>
                          </tr>
                        </thead>
                        <tbody>
                          {research.expandedBudgets.budgets.map((entry) => {
                            const split = entry.splits[budgetSplit];
                            if (!split) return null;
                            return (
                              <tr key={entry.budget_key}>
                                <td className="mono" style={{ fontWeight: 500 }}>
                                  {entry.budget === null ? 'null (unbudgeted)' : entry.budget}
                                </td>
                                <td className="num">{split.num_claims}</td>
                                <td className="num">{split.avg_passages_rerank.toFixed(1)}</td>
                                <td className="num">{split.e2e_per_claim_ms.toFixed(1)}</td>
                                <td className="num">{split.all_claims.accuracy.toFixed(4)}</td>
                                <td className="num">{split.all_claims.macro_f1.toFixed(4)}</td>
                                <td className="num">{split.in_corpus_verifiable.accuracy.toFixed(4)}</td>
                                <td className="num">{formatMetric(split.in_corpus_verifiable['recall@5'])}</td>
                                <td className="num">{split.verdict_changes_vs_null.length}</td>
                              </tr>
                            );
                          })}
                        </tbody>
                      </table>
                    </div>

                    <BudgetTradeoffChart budgets={research.expandedBudgets.budgets} splitName={budgetSplit} />

                    <div
                      className="surface-subtle"
                      style={{
                        padding: 'var(--space-3) var(--space-4)',
                        fontSize: 'var(--text-xs)',
                        color: 'var(--text-secondary)',
                        display: 'flex',
                        flexWrap: 'wrap',
                        gap: 'var(--space-4)',
                      }}
                    >
                      <span>
                        Artifact: <code className="mono">{research.expandedBudgets.integrity.relative_path}</code>
                      </span>
                      <span>
                        Manifest: <code className="mono">{research.expandedBudgets.manifest_integrity.relative_path}</code>{' '}
                        ({research.expandedBudgets.manifest_integrity.status})
                      </span>
                      <span>
                        Corpus SHA-256: <code className="mono">{shortHash(research.expandedBudgets.corpus_sha256)}</code>
                      </span>
                    </div>
                  </div>
                )}
              </section>

              {/* Section 2: Hardware-Dependent Diagnostic Profiling */}
              <section className="surface-card" data-reveal>
                <div
                  style={{
                    display: 'flex',
                    flexWrap: 'wrap',
                    justifyContent: 'space-between',
                    alignItems: 'flex-start',
                    gap: 'var(--space-3)',
                    marginBottom: 'var(--space-3)',
                  }}
                >
                  <div>
                    <div style={{ display: 'flex', flexWrap: 'wrap', gap: 'var(--space-2)', marginBottom: '6px' }}>
                      <span className="badge badge-neutral">Hardware-Dependent Diagnostic Profile</span>
                      <span className="badge badge-neutral">Not Primary Benchmark</span>
                    </div>
                    <h2 style={{ margin: 0, fontSize: 'var(--text-lg)' }}>
                      {research.profiling?.title ?? 'Diagnostic Pipeline Profiling'}
                    </h2>
                  </div>
                  {research.profiling && <IntegrityBadge integrity={research.profiling.integrity} />}
                </div>

                {research.profilingError && (
                  <div className="alert alert-error" role="alert">
                    <AlertCircle size={18} style={{ flexShrink: 0, marginTop: '2px' }} aria-hidden="true" />
                    <div style={{ flex: 1 }}>
                      <strong>Profiling Artifact Unavailable</strong>
                      <p style={{ margin: '4px 0 var(--space-3)' }}>{research.profilingError}</p>
                      <button type="button" className="btn btn-secondary" onClick={() => void fetchResearch()}>
                        <RefreshCw size={15} aria-hidden="true" />
                        <span>Retry</span>
                      </button>
                    </div>
                  </div>
                )}

                {research.profiling && (
                  <div style={{ display: 'flex', flexDirection: 'column', gap: 'var(--space-4)' }}>
                    <p style={{ margin: 0, color: 'var(--text-secondary)', fontSize: 'var(--text-sm)' }}>
                      {research.profiling.description}
                    </p>

                    <div style={{ display: 'flex', flexWrap: 'wrap', gap: 'var(--space-4)', alignItems: 'center' }}>
                      <div>
                        <label htmlFor="profile-select" className="field-label" style={{ display: 'inline', marginRight: 'var(--space-2)' }}>
                          Profile:
                        </label>
                        <select
                          id="profile-select"
                          className="select"
                          style={{ width: 'auto', display: 'inline-block' }}
                          value={profileKey}
                          onChange={(e) => {
                            const nextKey = e.target.value;
                            setProfileKey(nextKey);
                            const nextProfile = research.profiling?.profiles.find((p) => p.profile_key === nextKey);
                            const nextSplits = Object.keys(nextProfile?.splits ?? {});
                            if (nextSplits.length > 0) setProfileSplit(nextSplits[0]);
                          }}
                        >
                          {research.profiling.profiles.map((p) => (
                            <option key={p.profile_key} value={p.profile_key}>
                              {p.profile_key} ({p.corpus_docs} docs)
                            </option>
                          ))}
                        </select>
                      </div>

                      {selectedProfile && (
                        <div>
                          <label htmlFor="profile-split-select" className="field-label" style={{ display: 'inline', marginRight: 'var(--space-2)' }}>
                            Split:
                          </label>
                          <select
                            id="profile-split-select"
                            className="select"
                            style={{ width: 'auto', display: 'inline-block' }}
                            value={profileSplit}
                            onChange={(e) => setProfileSplit(e.target.value)}
                          >
                            {Object.keys(selectedProfile.splits).map((s) => (
                              <option key={s} value={s}>
                                {s}
                              </option>
                            ))}
                          </select>
                        </div>
                      )}
                    </div>

                    {selectedProfile && selectedProfileSplit && (
                      <>
                        <div className="grid-4">
                          <div className="surface-subtle" style={{ padding: 'var(--space-3)' }}>
                            <div style={{ fontSize: 'var(--text-xs)', color: 'var(--text-muted)' }}>Claims Profiled</div>
                            <div className="mono" style={{ fontSize: 'var(--text-lg)', fontWeight: 600 }}>
                              {selectedProfileSplit.num_claims}
                            </div>
                          </div>
                          <div className="surface-subtle" style={{ padding: 'var(--space-3)' }}>
                            <div style={{ fontSize: 'var(--text-xs)', color: 'var(--text-muted)' }}>E2E Latency / Claim</div>
                            <div className="mono" style={{ fontSize: 'var(--text-lg)', fontWeight: 600 }}>
                              {selectedProfileSplit.e2e_per_claim_ms.toFixed(1)} ms
                            </div>
                          </div>
                          <div className="surface-subtle" style={{ padding: 'var(--space-3)' }}>
                            <div style={{ fontSize: 'var(--text-xs)', color: 'var(--text-muted)' }}>Peak RSS Memory</div>
                            <div className="mono" style={{ fontSize: 'var(--text-lg)', fontWeight: 600 }}>
                              {selectedProfileSplit.peak_rss_mb.toFixed(1)} MB
                            </div>
                          </div>
                          <div className="surface-subtle" style={{ padding: 'var(--space-3)' }}>
                            <div style={{ fontSize: 'var(--text-xs)', color: 'var(--text-muted)' }}>Cold Init / Warmup</div>
                            <div className="mono" style={{ fontSize: 'var(--text-lg)', fontWeight: 600 }}>
                              {selectedProfile.cold_init_s.toFixed(2)}s / {selectedProfile.warmup_s.toFixed(2)}s
                            </div>
                          </div>
                        </div>

                        <StageProfilingChart
                          stages={selectedProfileSplit.stages}
                          profileLabel={selectedProfile.profile_key}
                          splitName={profileSplit}
                        />
                      </>
                    )}

                    <div
                      className="surface-subtle"
                      style={{
                        padding: 'var(--space-3) var(--space-4)',
                        fontSize: 'var(--text-xs)',
                        color: 'var(--text-secondary)',
                        display: 'flex',
                        flexWrap: 'wrap',
                        gap: 'var(--space-4)',
                      }}
                    >
                      <span>
                        Artifact: <code className="mono">{research.profiling.integrity.relative_path}</code>
                      </span>
                      <span>
                        Manifest: <code className="mono">{research.profiling.manifest_integrity.relative_path}</code>{' '}
                        ({research.profiling.manifest_integrity.status})
                      </span>
                      <span>
                        Environment:{' '}
                        <code className="mono">
                          {String(research.profiling.environment.os ?? 'unknown')} · Python{' '}
                          {String(research.profiling.environment.python ?? '?')} · CUDA{' '}
                          {String(research.profiling.environment.cuda_available ?? '?')}
                        </code>
                      </span>
                    </div>
                  </div>
                )}
              </section>
            </>
          )}
        </div>
      )}
    </div>
  );
}
