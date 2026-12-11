import type {
  BudgetEvaluationEntry,
  StageTimingMetric,
  SummaryRow,
} from '../types/benchmarks';

function clampPct(val: number): number {
  if (!Number.isFinite(val)) return 0;
  return Math.max(0, Math.min(100, val * 100));
}

function shortExpLabel(name: string): string {
  const match = name.match(/Experiment\s+([A-E])/i);
  const letter = match ? `Exp ${match[1].toUpperCase()}` : name;
  if (/Baseline/i.test(name)) return `${letter} (No Retrieval)`;
  if (/Evidence-Aware/i.test(name)) return `${letter} (Retr + NLI)`;
  if (/Conflict/i.test(name)) return `${letter} (Conflict/Temp)`;
  if (/Full Proposed/i.test(name)) return `${letter} (Full System)`;
  if (/LLM/i.test(name)) return `${letter} (LLM Advisor)`;
  return name;
}

export function SuiteComparisonChart({
  summary,
  title,
}: {
  summary: SummaryRow[];
  title: string;
}) {
  return (
    <div className="surface-card" aria-label={`${title} metric comparison chart`}>
      <div
        style={{
          display: 'flex',
          flexWrap: 'wrap',
          justifyContent: 'space-between',
          alignItems: 'center',
          gap: 'var(--space-3)',
          marginBottom: 'var(--space-4)',
        }}
      >
        <div>
          <h3 style={{ margin: 0, fontSize: 'var(--text-base)' }}>
            Accuracy, Macro-F1 &amp; Selective Accuracy
          </h3>
          <p style={{ margin: '2px 0 0', fontSize: 'var(--text-xs)', color: 'var(--text-muted)' }}>
            Selective accuracy is always paired with prediction coverage. Experiment E is shown as{' '}
            <span className="mono">NOT_EVALUATED</span> (never 0).
          </p>
        </div>
        <div
          style={{
            display: 'flex',
            flexWrap: 'wrap',
            gap: 'var(--space-3)',
            fontSize: 'var(--text-xs)',
            color: 'var(--text-secondary)',
          }}
        >
          <span style={{ display: 'inline-flex', alignItems: 'center', gap: '6px' }}>
            <span
              style={{
                width: 10,
                height: 10,
                borderRadius: 2,
                backgroundColor: 'var(--accent-primary)',
                display: 'inline-block',
              }}
            />
            Accuracy
          </span>
          <span style={{ display: 'inline-flex', alignItems: 'center', gap: '6px' }}>
            <span
              style={{
                width: 10,
                height: 10,
                borderRadius: 2,
                backgroundColor: 'var(--status-supported-fg)',
                display: 'inline-block',
              }}
            />
            Macro-F1
          </span>
          <span style={{ display: 'inline-flex', alignItems: 'center', gap: '6px' }}>
            <span
              style={{
                width: 10,
                height: 10,
                borderRadius: 2,
                backgroundColor: 'var(--status-insufficient-fg)',
                display: 'inline-block',
              }}
            />
            Selective Acc (with Coverage)
          </span>
        </div>
      </div>

      <div style={{ display: 'flex', flexDirection: 'column', gap: 'var(--space-4)' }}>
        {summary.map((row) => {
          const notEvaluated = row.Accuracy === 'N/A';
          const acc = typeof row.Accuracy === 'number' ? row.Accuracy : null;
          const f1 = typeof row['Macro-F1'] === 'number' ? row['Macro-F1'] : null;
          const selAcc = typeof row['Selective Acc'] === 'number' ? row['Selective Acc'] : null;
          const cov = typeof row.Coverage === 'number' ? row.Coverage : null;

          return (
            <div
              key={row.Experiment}
              style={{
                paddingBottom: 'var(--space-3)',
                borderBottom: '1px solid var(--border-subtle)',
              }}
            >
              <div
                style={{
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'baseline',
                  gap: 'var(--space-2)',
                  marginBottom: 'var(--space-2)',
                }}
              >
                <span style={{ fontSize: 'var(--text-sm)', fontWeight: 500 }}>
                  {shortExpLabel(row.Experiment)}
                </span>
                {notEvaluated ? (
                  <span className="badge badge-insufficient mono">NOT_EVALUATED (N/A)</span>
                ) : (
                  <span className="mono" style={{ fontSize: 'var(--text-xs)', color: 'var(--text-muted)' }}>
                    Coverage: {cov !== null ? `${(cov * 100).toFixed(1)}%` : 'N/A'}
                  </span>
                )}
              </div>

              {notEvaluated ? (
                <div
                  style={{
                    fontSize: 'var(--text-xs)',
                    color: 'var(--text-muted)',
                    fontStyle: 'italic',
                  }}
                >
                  Not plotted: no live LLM API credentials configured for Experiment E.
                </div>
              ) : (
                <div style={{ display: 'flex', flexDirection: 'column', gap: '6px' }}>
                  <BarRow label="Accuracy" value={acc} color="var(--accent-primary)" />
                  <BarRow label="Macro-F1" value={f1} color="var(--status-supported-fg)" />
                  <BarRow
                    label={`Sel. Acc (Cov ${cov !== null ? `${(cov * 100).toFixed(0)}%` : 'N/A'})`}
                    value={selAcc}
                    color="var(--status-insufficient-fg)"
                  />
                </div>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
}

function BarRow({
  label,
  value,
  color,
}: {
  label: string;
  value: number | null;
  color: string;
}) {
  const pct = value !== null ? clampPct(value) : 0;
  return (
    <div
      style={{
        display: 'grid',
        gridTemplateColumns: '150px minmax(0, 1fr) 64px',
        alignItems: 'center',
        gap: 'var(--space-3)',
        fontSize: 'var(--text-xs)',
      }}
    >
      <span style={{ color: 'var(--text-secondary)', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
        {label}
      </span>
      <div className="meter-track" aria-hidden="true">
        <div
          className="meter-fill"
          style={{
            width: `${pct.toFixed(1)}%`,
            backgroundColor: color,
          }}
        />
      </div>
      <span className="mono" style={{ textAlign: 'right', color: 'var(--text-primary)' }}>
        {value !== null ? value.toFixed(4) : 'N/A'}
      </span>
    </div>
  );
}

export function BudgetTradeoffChart({
  budgets,
  splitName,
}: {
  budgets: BudgetEvaluationEntry[];
  splitName: string;
}) {
  const rows = budgets
    .map((b) => ({
      key: b.budget_key,
      label: b.budget === null ? 'Unbudgeted (null)' : `Budget ${b.budget}`,
      report: b.splits[splitName],
    }))
    .filter((item) => Boolean(item.report));

  if (rows.length === 0) return null;

  const maxLatency = Math.max(...rows.map((r) => r.report.e2e_per_claim_ms), 1);

  return (
    <div className="surface-card">
      <h4 style={{ margin: '0 0 4px', fontSize: 'var(--text-base)' }}>
        Passage Budget vs. Latency &amp; Accuracy ({splitName} split)
      </h4>
      <p style={{ margin: '0 0 var(--space-4)', fontSize: 'var(--text-xs)', color: 'var(--text-muted)' }}>
        Exploratory tradeoff across reranker passage caps. Lower E2E ms/claim with preserved accuracy indicates tighter compute efficiency.
      </p>

      <div style={{ display: 'flex', flexDirection: 'column', gap: 'var(--space-3)' }}>
        {rows.map(({ key, label, report }) => {
          const latencyPct = Math.max(2, Math.min(100, (report.e2e_per_claim_ms / maxLatency) * 100));
          const accPct = clampPct(report.all_claims.accuracy);
          return (
            <div
              key={key}
              style={{
                paddingBottom: 'var(--space-2)',
                borderBottom: '1px solid var(--border-subtle)',
              }}
            >
              <div
                style={{
                  display: 'flex',
                  justifyContent: 'space-between',
                  fontSize: 'var(--text-xs)',
                  marginBottom: '4px',
                }}
              >
                <span style={{ fontWeight: 600 }}>{label}</span>
                <span className="mono" style={{ color: 'var(--text-muted)' }}>
                  avg {report.avg_passages_rerank.toFixed(1)} passages reranked
                </span>
              </div>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '5px' }}>
                <div
                  style={{
                    display: 'grid',
                    gridTemplateColumns: '120px minmax(0, 1fr) 90px',
                    alignItems: 'center',
                    gap: 'var(--space-2)',
                    fontSize: 'var(--text-xs)',
                  }}
                >
                  <span style={{ color: 'var(--text-secondary)' }}>E2E Latency</span>
                  <div className="meter-track" aria-hidden="true">
                    <div
                      className="meter-fill"
                      style={{
                        width: `${latencyPct.toFixed(1)}%`,
                        backgroundColor: 'var(--status-insufficient-fg)',
                      }}
                    />
                  </div>
                  <span className="mono" style={{ textAlign: 'right' }}>
                    {report.e2e_per_claim_ms.toFixed(1)} ms
                  </span>
                </div>
                <div
                  style={{
                    display: 'grid',
                    gridTemplateColumns: '120px minmax(0, 1fr) 90px',
                    alignItems: 'center',
                    gap: 'var(--space-2)',
                    fontSize: 'var(--text-xs)',
                  }}
                >
                  <span style={{ color: 'var(--text-secondary)' }}>All-Claims Acc</span>
                  <div className="meter-track" aria-hidden="true">
                    <div
                      className="meter-fill"
                      style={{
                        width: `${accPct.toFixed(1)}%`,
                        backgroundColor: 'var(--accent-primary)',
                      }}
                    />
                  </div>
                  <span className="mono" style={{ textAlign: 'right' }}>
                    {report.all_claims.accuracy.toFixed(4)}
                  </span>
                </div>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}

export function StageProfilingChart({
  stages,
  profileLabel,
  splitName,
}: {
  stages: Record<string, StageTimingMetric>;
  profileLabel: string;
  splitName: string;
}) {
  const sorted = Object.entries(stages).sort((a, b) => b[1].pct_e2e - a[1].pct_e2e);
  if (sorted.length === 0) return null;

  return (
    <div className="surface-card">
      <h4 style={{ margin: '0 0 4px', fontSize: 'var(--text-base)' }}>
        Stage Latency Breakdown — {profileLabel} ({splitName})
      </h4>
      <p style={{ margin: '0 0 var(--space-4)', fontSize: 'var(--text-xs)', color: 'var(--text-muted)' }}>
        Hardware-dependent diagnostic share of end-to-end wall time (% E2E and ms/claim).
      </p>
      <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
        {sorted.map(([stage, metric]) => (
          <div
            key={stage}
            style={{
              display: 'grid',
              gridTemplateColumns: '130px minmax(0, 1fr) 130px',
              alignItems: 'center',
              gap: 'var(--space-3)',
              fontSize: 'var(--text-xs)',
            }}
          >
            <span className="mono" style={{ color: 'var(--text-primary)' }}>
              {stage}
            </span>
            <div className="meter-track" aria-hidden="true">
              <div
                className="meter-fill"
                style={{
                  width: `${Math.max(0, Math.min(100, metric.pct_e2e)).toFixed(1)}%`,
                  backgroundColor: 'var(--accent-primary)',
                }}
              />
            </div>
            <span className="mono" style={{ textAlign: 'right', color: 'var(--text-secondary)' }}>
              {metric.per_claim_ms.toFixed(1)} ms ({metric.pct_e2e.toFixed(1)}%)
            </span>
          </div>
        ))}
      </div>
    </div>
  );
}
