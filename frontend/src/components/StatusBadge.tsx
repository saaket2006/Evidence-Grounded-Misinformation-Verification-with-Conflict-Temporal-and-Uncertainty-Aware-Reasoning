import { AlertTriangle, CheckCircle2, HelpCircle, MinusCircle, XCircle } from 'lucide-react';
import type { NLILabel, Verdict } from '../types/verification';

export function VerdictBadge({ verdict }: { verdict: Verdict }) {
  if (verdict === 'SUPPORTED') {
    return (
      <span className="badge badge-supported" role="status">
        <CheckCircle2 size={16} strokeWidth={1.75} aria-hidden="true" />
        <span className="mono">SUPPORTED</span>
      </span>
    );
  }
  if (verdict === 'CONTRADICTED') {
    return (
      <span className="badge badge-contradicted" role="status">
        <XCircle size={16} strokeWidth={1.75} aria-hidden="true" />
        <span className="mono">CONTRADICTED</span>
      </span>
    );
  }
  return (
    <span className="badge badge-insufficient" role="status">
      <HelpCircle size={16} strokeWidth={1.75} aria-hidden="true" />
      <span className="mono">INSUFFICIENT_EVIDENCE</span>
    </span>
  );
}

export function NLIStanceBadge({ label }: { label?: NLILabel | null }) {
  if (label === 'SUPPORT') {
    return (
      <span className="badge badge-supported">
        <CheckCircle2 size={14} strokeWidth={1.75} aria-hidden="true" />
        <span className="mono">SUPPORT</span>
      </span>
    );
  }
  if (label === 'CONTRADICT') {
    return (
      <span className="badge badge-contradicted">
        <XCircle size={14} strokeWidth={1.75} aria-hidden="true" />
        <span className="mono">CONTRADICT</span>
      </span>
    );
  }
  return (
    <span className="badge badge-neutral">
      <MinusCircle size={14} strokeWidth={1.75} aria-hidden="true" />
      <span className="mono">{label ?? 'NEUTRAL'}</span>
    </span>
  );
}

export function ConflictBadge({ detected }: { detected: boolean }) {
  if (detected) {
    return (
      <span className="badge badge-insufficient">
        <AlertTriangle size={14} strokeWidth={1.75} aria-hidden="true" />
        <span>Conflict detected</span>
      </span>
    );
  }
  return (
    <span className="badge badge-neutral">
      <CheckCircle2 size={14} strokeWidth={1.75} aria-hidden="true" />
      <span>No conflict</span>
    </span>
  );
}
