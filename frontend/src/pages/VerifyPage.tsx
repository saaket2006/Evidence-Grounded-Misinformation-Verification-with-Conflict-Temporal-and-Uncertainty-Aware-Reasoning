import { useState, type FormEvent } from 'react';
import { AlertCircle, Eye, FileText, Film, Image as ImageIcon, Loader2, RotateCcw, SearchCheck, Type } from 'lucide-react';
import { VerificationReportView } from '../components/VerificationReportView';
import { useSectionReveal } from '../hooks/useMotion';
import {
  ALLOWED_CONFIG_MODES,
  SAMPLE_CLAIMS,
  SAMPLE_LAYOUT_FIXTURES,
  submitClaimForVerification,
} from '../services/verificationClient';
import type { ConfigMode, VerificationResult } from '../types/verification';

type InputCategory = 'text' | 'article' | 'document' | 'image' | 'video';

const INPUT_CATEGORIES: Array<{
  id: InputCategory;
  label: string;
  phase: string;
  available: boolean;
  icon: typeof Type;
  description: string;
}> = [
  { id: 'text', label: 'Text Claim', phase: 'Active (Backend Ready)', available: true, icon: Type, description: 'Submit a single or compound factual proposition.' },
  { id: 'article', label: 'Article URL', phase: 'Phase 6 (Planned)', available: false, icon: FileText, description: 'Extract and verify factual claims from news article URLs.' },
  { id: 'document', label: 'Document / PDF', phase: 'Phase 6 (Planned)', available: false, icon: FileText, description: 'Parse uploaded PDF or text documents into verifiable claims.' },
  { id: 'image', label: 'Image', phase: 'Phase 7 (Planned)', available: false, icon: ImageIcon, description: 'OCR text extraction and cross-modal consistency checks.' },
  { id: 'video', label: 'Video', phase: 'Phase 8 (Planned)', available: false, icon: Film, description: 'Speech transcription and keyframe multimodal verification.' },
];

const MAX_CLAIM_LENGTH = 2000;

export function VerifyPage() {
  const scopeRef = useSectionReveal([]);
  const [activeCategory, setActiveCategory] = useState<InputCategory>('text');
  const [claimText, setClaimText] = useState('');
  const [mode, setMode] = useState<ConfigMode>('default');
  const [isProcessing, setIsProcessing] = useState(false);
  const [validationError, setValidationError] = useState<string | null>(null);
  const [backendError, setBackendError] = useState<string | null>(null);
  const [previewResult, setPreviewResult] = useState<VerificationResult | null>(null);

  const selectedCat = INPUT_CATEGORIES.find((c) => c.id === activeCategory)!;
  const trimmedLength = claimText.trim().length;
  const isOverLimit = trimmedLength > MAX_CLAIM_LENGTH;

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    setValidationError(null);
    setBackendError(null);

    if (trimmedLength === 0) {
      setValidationError('Enter a textual claim before submitting for verification.');
      return;
    }
    if (isOverLimit) {
      setValidationError(`Claim exceeds the ${MAX_CLAIM_LENGTH}-character limit (${trimmedLength} characters entered).`);
      return;
    }

    setIsProcessing(true);
    const response = await submitClaimForVerification(claimText, mode);
    setIsProcessing(false);

    if (!response.ok) {
      if (response.errorCode === 'VALIDATION_ERROR') {
        setValidationError(response.errorMessage ?? 'Invalid input.');
      } else {
        setBackendError(response.errorMessage ?? 'Verification service unavailable.');
      }
      return;
    }

    if (response.result) {
      setPreviewResult(response.result);
    }
  }

  function handleReset() {
    setClaimText('');
    setValidationError(null);
    setBackendError(null);
    setPreviewResult(null);
  }

  return (
    <div ref={scopeRef} style={{ display: 'flex', flexDirection: 'column', gap: 'var(--space-6)' }}>
      <header className="page-header" data-reveal>
        <h1>Verify Content</h1>
        <p className="page-description">
          Submit a factual claim for evidence-grounded verification, or preview the Verification Report structure using sample fixtures.
        </p>
      </header>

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
              <strong>Unavailable in Phase 2</strong>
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
                  {trimmedLength} / {MAX_CLAIM_LENGTH}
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
                Allowlisted Pipeline Configuration
              </label>
              <select
                id="config-mode"
                className="select"
                value={mode}
                onChange={(e) => setMode(e.target.value as ConfigMode)}
              >
                {ALLOWED_CONFIG_MODES.map((m) => (
                  <option key={m.id} value={m.id}>
                    {m.label}
                  </option>
                ))}
              </select>
              <p className="field-hint" style={{ marginTop: 'var(--space-2)', marginBottom: 0 }}>
                {ALLOWED_CONFIG_MODES.find((m) => m.id === mode)?.description}
              </p>
            </div>

            <div style={{ display: 'flex', flexWrap: 'wrap', gap: 'var(--space-3)' }}>
              <button type="submit" className="btn btn-primary" disabled={isProcessing}>
                {isProcessing ? (
                  <>
                    <Loader2 size={16} className="spin" aria-hidden="true" />
                    <span>Checking backend...</span>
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

            {backendError && (
              <div className="alert alert-warning" role="status" style={{ marginTop: 'var(--space-5)' }}>
                <AlertCircle size={18} strokeWidth={1.75} style={{ flexShrink: 0, marginTop: '2px' }} aria-hidden="true" />
                <div>
                  <strong>Backend API Not Connected (Phase 2 Boundary)</strong>
                  <p style={{ margin: '4px 0 0' }}>{backendError}</p>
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
                    onClick={() => {
                      setClaimText(sample.claim);
                      setMode(sample.mode);
                      setValidationError(null);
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
                Inspect the Phase 2 Verification Report UI with explicit sample fixtures (clearly marked as non-live data):
              </p>
              <div style={{ display: 'flex', flexDirection: 'column', gap: 'var(--space-2)' }}>
                <button
                  type="button"
                  className="btn btn-secondary"
                  onClick={() => {
                    setPreviewResult(SAMPLE_LAYOUT_FIXTURES.conflict);
                    setMode('controlled');
                  }}
                >
                  Preview: Conflict Abstention
                </button>
                <button
                  type="button"
                  className="btn btn-secondary"
                  onClick={() => {
                    setPreviewResult(SAMPLE_LAYOUT_FIXTURES.supported);
                    setMode('default');
                  }}
                >
                  Preview: Compound Supported
                </button>
                <button
                  type="button"
                  className="btn btn-secondary"
                  onClick={() => {
                    setPreviewResult(SAMPLE_LAYOUT_FIXTURES.contradicted);
                    setMode('controlled');
                  }}
                >
                  Preview: Temporal Contradicted
                </button>
              </div>
            </div>
          </aside>
        </div>
      )}

      {/* Report Empty State or Layout Preview */}
      {activeCategory === 'text' && !previewResult && !backendError && (
        <section className="surface-subtle" data-reveal aria-label="Empty report state">
          <p style={{ margin: 0, fontSize: 'var(--text-sm)', color: 'var(--text-secondary)' }}>
            No verification report active. Submit a claim to test validation and backend status, or select a <strong>Report Layout Preview</strong> fixture on the right.
          </p>
        </section>
      )}

      {previewResult && (
        <VerificationReportView result={previewResult} mode={mode} isLayoutPreview />
      )}
    </div>
  );
}
