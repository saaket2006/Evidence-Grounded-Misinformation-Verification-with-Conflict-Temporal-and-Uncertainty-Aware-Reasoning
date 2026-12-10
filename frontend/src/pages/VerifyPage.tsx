import { useCallback, useEffect, useRef, useState, type FormEvent } from 'react';
import {
  AlertCircle,
  AlertTriangle,
  Eye,
  FileText,
  Film,
  Image as ImageIcon,
  Loader2,
  RefreshCw,
  RotateCcw,
  SearchCheck,
  Type,
} from 'lucide-react';
import { VerificationReportView } from '../components/VerificationReportView';
import { useSectionReveal } from '../hooks/useMotion';
import { SAMPLE_CLAIMS, SAMPLE_LAYOUT_FIXTURES } from '../services/sampleFixtures';
import {
  fetchConfigurations,
  fetchHealthStatus,
  MAX_CLAIM_LENGTH,
  submitClaimForVerification,
  type HealthStatus,
  type VerifyErrorCode,
} from '../services/verificationClient';
import type {
  ConfigMode,
  ProfileMetadata,
  UserFacingProfileId,
  VerificationResult,
} from '../types/verification';

type InputCategory = 'text' | 'article' | 'document' | 'image' | 'video';
type RequestLifecycleState = 'idle' | 'submitting' | 'verifying' | 'success' | 'error';

const INPUT_CATEGORIES: Array<{
  id: InputCategory;
  label: string;
  phase: string;
  available: boolean;
  icon: typeof Type;
  description: string;
}> = [
  { id: 'text', label: 'Text Claim', phase: 'Active (FastAPI)', available: true, icon: Type, description: 'Submit a single or compound factual proposition.' },
  { id: 'article', label: 'Article URL', phase: 'Phase 6 (Planned)', available: false, icon: FileText, description: 'Extract and verify factual claims from news article URLs.' },
  { id: 'document', label: 'Document / PDF', phase: 'Phase 6 (Planned)', available: false, icon: FileText, description: 'Parse uploaded PDF or text documents into verifiable claims.' },
  { id: 'image', label: 'Image', phase: 'Phase 7 (Planned)', available: false, icon: ImageIcon, description: 'OCR text extraction and cross-modal consistency checks.' },
  { id: 'video', label: 'Video', phase: 'Phase 8 (Planned)', available: false, icon: Film, description: 'Speech transcription and keyframe multimodal verification.' },
];

const ERROR_TITLES: Record<VerifyErrorCode, string> = {
  VALIDATION_ERROR: 'Claim Validation Error',
  INVALID_CONFIGURATION: 'Invalid Configuration Profile',
  BACKEND_UNAVAILABLE: 'Backend Unavailable',
  BACKEND_NOT_READY: 'Backend Not Ready',
  CAPACITY_EXHAUSTED: 'Verification Capacity Busy',
  SERVICE_UNAVAILABLE: 'Verification Service Unavailable',
  VERIFICATION_TIMEOUT: 'Client Request Timeout',
  INTERNAL_ERROR: 'Unexpected Server Error',
};

export function VerifyPage() {
  const scopeRef = useSectionReveal([]);
  const [activeCategory, setActiveCategory] = useState<InputCategory>('text');
  const [claimText, setClaimText] = useState('');
  const [mode, setMode] = useState<UserFacingProfileId>('default');

  const [profiles, setProfiles] = useState<ProfileMetadata[]>([]);
  const [configLoading, setConfigLoading] = useState(true);
  const [configError, setConfigError] = useState<string | null>(null);
  const [health, setHealth] = useState<HealthStatus | null>(null);

  const [requestState, setRequestState] = useState<RequestLifecycleState>('idle');
  const inFlightRef = useRef(false);
  const [validationError, setValidationError] = useState<string | null>(null);
  const [apiError, setApiError] = useState<{ code: VerifyErrorCode; message: string } | null>(null);

  const [liveReport, setLiveReport] = useState<{
    result: VerificationResult;
    profile: UserFacingProfileId;
    processingTimeMs: number;
  } | null>(null);
  const [layoutPreview, setLayoutPreview] = useState<{
    result: VerificationResult;
    mode: ConfigMode;
  } | null>(null);

  const loadBackendMetadata = useCallback(async () => {
    setConfigLoading(true);
    setConfigError(null);
    const [healthRes, configRes] = await Promise.all([
      fetchHealthStatus(),
      fetchConfigurations(),
    ]);
    setHealth(healthRes);
    if (configRes.ok) {
      setProfiles(configRes.profiles);
      if (configRes.profiles.length > 0) {
        const hasCurrent = configRes.profiles.some((p) => p.id === mode);
        if (!hasCurrent) {
          const def = configRes.profiles.find((p) => p.id === configRes.defaultProfile) ?? configRes.profiles[0];
          setMode(def.id as UserFacingProfileId);
        }
      }
    } else {
      setProfiles([]);
      setConfigError(configRes.errorMessage ?? 'Unable to load backend configuration profiles.');
    }
    setConfigLoading(false);
  }, [mode]);

  useEffect(() => {
    void loadBackendMetadata();
    // Load metadata once on mount
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const selectedCat = INPUT_CATEGORIES.find((c) => c.id === activeCategory)!;
  const selectedProfile = profiles.find((p) => p.id === mode) ?? null;
  const effectiveMaxLength = selectedProfile?.max_claim_length ?? MAX_CLAIM_LENGTH;
  const trimmedLength = claimText.trim().length;
  const isOverLimit = trimmedLength > effectiveMaxLength;
  const isProcessing = requestState === 'submitting' || requestState === 'verifying';

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    if (inFlightRef.current || isProcessing) {
      return;
    }

    setValidationError(null);
    setApiError(null);

    if (trimmedLength === 0) {
      setValidationError('Enter a textual claim before submitting for verification.');
      setRequestState('error');
      return;
    }
    if (isOverLimit) {
      setValidationError(
        `Claim exceeds the ${effectiveMaxLength}-character limit (${trimmedLength} characters entered).`,
      );
      setRequestState('error');
      return;
    }
    if (!selectedProfile) {
      setApiError({
        code: 'BACKEND_UNAVAILABLE',
        message: 'Verification profiles could not be loaded from the backend. Refresh backend status and retry.',
      });
      setRequestState('error');
      return;
    }

    inFlightRef.current = true;
    setLayoutPreview(null);
    setRequestState('submitting');
    const verifyingTimer = setTimeout(() => {
      if (inFlightRef.current) {
        setRequestState('verifying');
      }
    }, 80);

    try {
      const response = await submitClaimForVerification(claimText, mode);
      if (!response.ok || !response.result) {
        const code = response.errorCode ?? 'INTERNAL_ERROR';
        const message = response.errorMessage ?? 'Verification request failed.';
        if (code === 'VALIDATION_ERROR') {
          setValidationError(message);
        } else {
          setApiError({ code, message });
        }
        setRequestState('error');
        return;
      }

      setLiveReport({
        result: response.result,
        profile: response.profile ?? mode,
        processingTimeMs: response.processingTimeMs ?? 0,
      });
      setRequestState('success');
    } finally {
      clearTimeout(verifyingTimer);
      inFlightRef.current = false;
    }
  }

  function handleReset() {
    if (inFlightRef.current) {
      return;
    }
    setClaimText('');
    setValidationError(null);
    setApiError(null);
    setLiveReport(null);
    setLayoutPreview(null);
    setRequestState('idle');
  }

  return (
    <div ref={scopeRef} style={{ display: 'flex', flexDirection: 'column', gap: 'var(--space-6)' }}>
      <header className="page-header" data-reveal>
        <h1>Verify Content</h1>
        <p className="page-description">
          Submit a factual claim for live evidence-grounded verification against the FastAPI backend, or inspect sample layout fixtures.
        </p>
      </header>

      {/* Non-blocking Backend Readiness Banner */}
      {health && !health.ready && (
        <div
          className={health.processAlive ? 'alert alert-warning' : 'alert'}
          role="status"
          data-reveal
          style={{ justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 'var(--space-3)' }}
        >
          <div style={{ display: 'flex', gap: 'var(--space-2)', alignItems: 'flex-start' }}>
            <AlertCircle size={18} strokeWidth={1.75} style={{ flexShrink: 0, marginTop: '2px' }} aria-hidden="true" />
            <div>
              <strong>
                {health.processAlive
                  ? `Backend Alive — Verification Not Ready (${health.defaultVerifierStatus})`
                  : 'Backend Verification Server Unreachable'}
              </strong>
              <p style={{ margin: '4px 0 0', color: 'var(--text-secondary)' }}>
                {health.message ?? 'Live verification is currently unavailable. Static pages and sample previews remain accessible.'}
              </p>
            </div>
          </div>
          <button
            type="button"
            className="btn btn-secondary"
            onClick={() => void loadBackendMetadata()}
            disabled={configLoading}
          >
            <RefreshCw size={14} strokeWidth={1.5} aria-hidden="true" />
            <span>Retry Status</span>
          </button>
        </div>
      )}

      {/* Input Category Selector */}
      <section data-reveal aria-label="Content input categories">
        <div className="tablist" role="tablist" aria-label="Input modalities">
          {INPUT_CATEGORIES.map((cat) => {
            const Icon = cat.icon;
            return (
              <button
                key={cat.id}
                type="button"
                role="tab"
                aria-selected={activeCategory === cat.id}
                className="tab-btn"
                onClick={() => setActiveCategory(cat.id)}
              >
                <Icon size={16} strokeWidth={1.5} aria-hidden="true" />
                <span>{cat.label}</span>
                {!cat.available && (
                  <span className="badge badge-neutral" style={{ padding: '1px 6px', fontSize: '11px' }}>
                    {cat.phase.replace(' (Planned)', '')}
                  </span>
                )}
              </button>
            );
          })}
        </div>
      </section>

      {!selectedCat.available ? (
        <section className="surface-card" data-reveal>
          <div style={{ display: 'flex', alignItems: 'center', gap: 'var(--space-2)', marginBottom: 'var(--space-3)' }}>
            <span className="badge badge-insufficient">{selectedCat.phase}</span>
            <h2 style={{ margin: 0, fontSize: 'var(--text-lg)' }}>{selectedCat.label} Verification</h2>
          </div>
          <p style={{ color: 'var(--text-secondary)', marginBottom: 'var(--space-4)' }}>
            {selectedCat.description}
          </p>
          <div className="alert">
            <AlertCircle size={18} strokeWidth={1.75} style={{ flexShrink: 0, marginTop: '2px' }} aria-hidden="true" />
            <div>
              <strong>Unavailable in Phase 4</strong>
              <p style={{ margin: '4px 0 0', color: 'var(--text-secondary)' }}>
                This input modality is scheduled for <strong>{selectedCat.phase}</strong>. Only textual claim verification is implemented in the current backend.
              </p>
            </div>
          </div>
        </section>
      ) : (
        <div className="grid-asym" data-reveal>
          {/* Text Claim Input Form */}
          <form className="surface-card" onSubmit={handleSubmit} noValidate>
            <div style={{ marginBottom: 'var(--space-4)' }}>
              <label htmlFor="claim-input" className="field-label">
                Textual Claim
              </label>
              <textarea
                id="claim-input"
                className="textarea"
                rows={4}
                placeholder="Enter a factual claim to verify against external evidence..."
                value={claimText}
                onChange={(e) => {
                  setClaimText(e.target.value);
                  if (validationError) setValidationError(null);
                  if (apiError) setApiError(null);
                }}
                aria-invalid={Boolean(validationError) || isOverLimit}
                aria-describedby="claim-hint claim-error"
              />
              <div
                id="claim-hint"
                className="field-hint"
                style={{
                  display: 'flex',
                  justifyContent: 'space-between',
                  marginTop: 'var(--space-2)',
                  color: isOverLimit ? 'var(--status-error-fg)' : 'var(--text-muted)',
                }}
              >
                <span>Supports single propositions or compound statements joined by conjunctions.</span>
                <span className="mono">
                  {trimmedLength} / {effectiveMaxLength}
                </span>
              </div>
              {validationError && (
                <p id="claim-error" role="alert" style={{ color: 'var(--status-error-fg)', fontSize: 'var(--text-sm)', marginTop: 'var(--space-2)', marginBottom: 0 }}>
                  {validationError}
                </p>
              )}
            </div>

            <div style={{ marginBottom: 'var(--space-5)' }}>
              <label htmlFor="config-mode" className="field-label">
                Verification Profile
              </label>
              {configLoading ? (
                <p className="field-hint" style={{ margin: 0 }}>Loading allowlisted verification profiles...</p>
              ) : configError ? (
                <div className="alert alert-warning" role="alert" style={{ marginTop: 'var(--space-2)' }}>
                  <AlertTriangle size={18} strokeWidth={1.75} style={{ flexShrink: 0, marginTop: '2px' }} aria-hidden="true" />
                  <div>
                    <strong>Unable to Load Profiles</strong>
                    <p style={{ margin: '4px 0 0' }}>{configError}</p>
                  </div>
                </div>
              ) : (
                <>
                  <select
                    id="config-mode"
                    className="select"
                    value={mode}
                    onChange={(e) => setMode(e.target.value as UserFacingProfileId)}
                    disabled={isProcessing || profiles.length === 0}
                  >
                    {profiles.map((m) => (
                      <option key={m.id} value={m.id}>
                        {m.label} [{m.category}]{m.latency_note ? ` — ${m.latency_note}` : ''}
                      </option>
                    ))}
                  </select>
                  {selectedProfile && (
                    <p className="field-hint" style={{ marginTop: 'var(--space-2)', marginBottom: 0 }}>
                      {selectedProfile.description}
                    </p>
                  )}
                  {selectedProfile?.warning && (
                    <div className="alert alert-warning" role="note" style={{ marginTop: 'var(--space-3)' }}>
                      <AlertTriangle size={16} strokeWidth={1.75} style={{ flexShrink: 0, marginTop: '2px' }} aria-hidden="true" />
                      <div style={{ fontSize: 'var(--text-xs)' }}>{selectedProfile.warning}</div>
                    </div>
                  )}
                </>
              )}
            </div>

            <div style={{ display: 'flex', flexWrap: 'wrap', gap: 'var(--space-3)' }}>
              <button
                type="submit"
                className="btn btn-primary"
                disabled={isProcessing || configLoading || Boolean(configError) || profiles.length === 0}
              >
                {isProcessing ? (
                  <>
                    <Loader2 size={16} className="spin" aria-hidden="true" />
                    <span>{requestState === 'submitting' ? 'Submitting claim...' : 'Verifying against evidence...'}</span>
                  </>
                ) : (
                  <>
                    <SearchCheck size={16} strokeWidth={1.75} aria-hidden="true" />
                    <span>Verify Claim</span>
                  </>
                )}
              </button>
              <button type="button" className="btn btn-secondary" onClick={handleReset} disabled={isProcessing}>
                <RotateCcw size={15} strokeWidth={1.5} aria-hidden="true" />
                <span>Clear</span>
              </button>
            </div>

            {apiError && (
              <div className="alert alert-warning" role="alert" style={{ marginTop: 'var(--space-5)' }}>
                <AlertCircle size={18} strokeWidth={1.75} style={{ flexShrink: 0, marginTop: '2px' }} aria-hidden="true" />
                <div>
                  <strong>{ERROR_TITLES[apiError.code]}</strong>
                  <p style={{ margin: '4px 0 0' }}>{apiError.message}</p>
                </div>
              </div>
            )}
          </form>

          {/* Right Column: Sample Presets & Layout Preview */}
          <aside style={{ display: 'flex', flexDirection: 'column', gap: 'var(--space-4)' }}>
            <div className="surface-card">
              <h2 style={{ fontSize: 'var(--text-base)', marginBottom: 'var(--space-3)' }}>Benchmark Claim Presets</h2>
              <div style={{ display: 'flex', flexDirection: 'column', gap: 'var(--space-2)' }}>
                {SAMPLE_CLAIMS.map((sample) => (
                  <button
                    key={sample.label}
                    type="button"
                    className="btn btn-secondary"
                    style={{ justifyContent: 'flex-start', textAlign: 'left', height: 'auto', padding: 'var(--space-2) var(--space-3)' }}
                    disabled={isProcessing}
                    onClick={() => {
                      setClaimText(sample.claim);
                      if (profiles.some((p) => p.id === sample.mode)) {
                        setMode(sample.mode);
                      }
                      setValidationError(null);
                      setApiError(null);
                    }}
                  >
                    <div style={{ fontSize: 'var(--text-xs)' }}>
                      <div style={{ fontWeight: 600, color: 'var(--text-primary)' }}>{sample.label}</div>
                      <div style={{ color: 'var(--text-muted)', marginTop: '2px' }}>{sample.claim}</div>
                    </div>
                  </button>
                ))}
              </div>
            </div>

            <div className="surface-subtle">
              <div style={{ display: 'flex', alignItems: 'center', gap: '6px', fontWeight: 600, fontSize: 'var(--text-sm)', marginBottom: 'var(--space-2)' }}>
                <Eye size={16} strokeWidth={1.5} aria-hidden="true" />
                <span>Report Layout Preview (Sample Fixtures)</span>
              </div>
              <p style={{ fontSize: 'var(--text-xs)', color: 'var(--text-secondary)', marginBottom: 'var(--space-3)' }}>
                Inspect the Verification Report UI with explicit non-live sample fixtures:
              </p>
              <div style={{ display: 'flex', flexDirection: 'column', gap: 'var(--space-2)' }}>
                <button
                  type="button"
                  className="btn btn-secondary"
                  disabled={isProcessing}
                  onClick={() => {
                    setLiveReport(null);
                    setLayoutPreview({ result: SAMPLE_LAYOUT_FIXTURES.conflict, mode: 'controlled' });
                  }}
                >
                  Preview: Conflict Abstention
                </button>
                <button
                  type="button"
                  className="btn btn-secondary"
                  disabled={isProcessing}
                  onClick={() => {
                    setLiveReport(null);
                    setLayoutPreview({ result: SAMPLE_LAYOUT_FIXTURES.supported, mode: 'default' });
                  }}
                >
                  Preview: Compound Supported
                </button>
                <button
                  type="button"
                  className="btn btn-secondary"
                  disabled={isProcessing}
                  onClick={() => {
                    setLiveReport(null);
                    setLayoutPreview({ result: SAMPLE_LAYOUT_FIXTURES.contradicted, mode: 'controlled' });
                  }}
                >
                  Preview: Temporal Contradicted
                </button>
              </div>
            </div>
          </aside>
        </div>
      )}

      {/* Report Empty State */}
      {activeCategory === 'text' && !liveReport && !layoutPreview && !apiError && (
        <section className="surface-subtle" data-reveal aria-label="Empty report state">
          <p style={{ margin: 0, fontSize: 'var(--text-sm)', color: 'var(--text-secondary)' }}>
            No verification report active. Submit a claim to run live verification, or select a <strong>Report Layout Preview</strong> fixture on the right.
          </p>
        </section>
      )}

      {/* Live Backend Verification Report */}
      {liveReport && (
        <VerificationReportView
          result={liveReport.result}
          mode={liveReport.profile}
          processingTimeMs={liveReport.processingTimeMs}
          isLayoutPreview={false}
        />
      )}

      {/* Explicit Non-Live Sample Fixture Preview */}
      {!liveReport && layoutPreview && (
        <VerificationReportView
          result={layoutPreview.result}
          mode={layoutPreview.mode}
          isLayoutPreview={true}
        />
      )}
    </div>
  );
}
