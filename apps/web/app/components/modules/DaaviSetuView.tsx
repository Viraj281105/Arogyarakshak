"use client";

import React, { useEffect, useRef, useState } from "react";
import dynamic from "next/dynamic";
import { Language, translations } from "../../translations";
import { useApi, caseAuthHeaders } from "../../hooks/useApi";
import { PreauthReadinessPanel } from "../clinical/PreauthReadinessPanel";
import { StatePanel } from "../clinical/StatePanel";
import { saveBlob } from "../../lib/download";
import {
  ENCRYPTED_EXTENSION,
  PackageCryptoError,
  decryptPackage,
  encryptPackage,
  passwordProblem,
} from "../../lib/packageCrypto";
import { apiErrorMessage, apiFetch } from "../../lib/apiFetch";
import { saveClaimFacts } from "../../lib/claimFactsApi";
import type { ClaimFactInput, FactKey } from "../../shared/api-client";
import { LazyPanel } from "../LazyPanel";
import { SheetFieldInput } from "./daavisetu/SheetFieldInput";
import { NOTHING_ENTERED, SHEET_FIELDS, claimBody, confirmedBefore, fieldState, withoutOverwriting, type Entered, type FieldProgress, type SheetField } from "./daavisetu/sheetFields";
import { DocumentScanIllustration } from "../illustrations/Illustrations";
import { StatusBadge } from "../ui/Badges";
import { useT } from "../../i18n/useT";

const AfterRequest = dynamic(() => import("./daavisetu/AfterRequest").then((m) => m.AfterRequest), {
  loading: () => <LazyPanel minHeight="12rem" />,
});
const PolicyLimits = dynamic(() => import("./daavisetu/PolicyLimits").then((m) => m.PolicyLimits), {
  loading: () => <LazyPanel minHeight="12rem" />,
});
const StandardForm = dynamic(() => import("./daavisetu/StandardForm").then((m) => m.StandardForm), {
  loading: () => <LazyPanel minHeight="12rem" />,
});

// --- API Response Type (matching backend ClaimPackage schema) ---
interface ClaimFormData {
  policy_number: string;
  patient_name: string;
  hospital_name: string;
  diagnosis: string;
  estimated_cost: number | null;
  treatment_plan: string;
}

interface ClaimPackageResponse {
  claim_id: string;
  form_data: ClaimFormData;
  form_filled_pdf_path: string | null;
  status: string;
}

interface DaaviSetuViewProps {
  currentLang: Language;
  caseId?: string;
  caseToken?: string;
}

export const DaaviSetuView: React.FC<DaaviSetuViewProps> = ({ currentLang, caseId, caseToken }) => {
  const tr = useT();
  const t = translations[currentLang].modules.daavisetu;
  const api = useApi<ClaimPackageResponse>();

  // Deliberately empty. Pre-filling produced a persisted pre-authorization form for a
  // fabricated patient and policy whenever the user submitted without editing.
  const [entered, setEntered] = useState<Entered>(NOTHING_ENTERED);
  const [left, setLeft] = useState<SheetField[]>([]);
  const { patient_name: patientName, policy_number: policyId, hospital_name: hospital, diagnosis } = entered;
  const [copied, setCopied] = useState(false);
  const [downloadError, setDownloadError] = useState<string | null>(null);
  // #101 — optional client-side password protection. The password never leaves the browser.
  const [protect, setProtect] = useState(false);
  const [protectPassword, setProtectPassword] = useState("");
  const [protectConfirm, setProtectConfirm] = useState("");
  const [busy, setBusy] = useState(false);
  const [unlockPassword, setUnlockPassword] = useState("");
  const [unlockMessage, setUnlockMessage] = useState<string | null>(null);

  const saveBytes = (bytes: BlobPart, filename: string, type: string) => saveBlob(new Blob([bytes], { type }), filename);

  const protectionProblem = protect
    ? passwordProblem(protectPassword) ?? (protectPassword !== protectConfirm ? tr("The two passwords do not match.") : null)
    : null;

  const handleUnlock = async (file: File | undefined) => {
    setUnlockMessage(null);
    if (!file) return;
    if (!unlockPassword) {
      setUnlockMessage(tr("Enter the password first, then choose the file."));
      return;
    }
    try {
      const plain = await decryptPackage(await file.arrayBuffer(), unlockPassword);
      const original = file.name.endsWith(ENCRYPTED_EXTENSION) ? file.name.slice(0, -ENCRYPTED_EXTENSION.length) : `${file.name}.decrypted`;
      saveBytes(plain as BlobPart, original, "application/octet-stream");
      setUnlockMessage(tr("Unlocked on this device. Nothing was sent anywhere."));
    } catch (e) {
      setUnlockMessage(e instanceof PackageCryptoError ? tr(e.message) : tr("Could not unlock the file."));
    }
  };

  // What the case can propose (ADR-069). A proposal is shown beside its box; only a yes puts it in.
  const [progress, setProgress] = useState<FieldProgress[]>([]);
  const [progressFailed, setProgressFailed] = useState(false);
  const [saveFailed, setSaveFailed] = useState(false);
  const [showAfter, setShowAfter] = useState(false);
  const [showForm, setShowForm] = useState(false);
  const [showLimits, setShowLimits] = useState(false);
  const lastCase = useRef<string | null>(null);

  useEffect(() => {
    if (!caseId) return;
    const otherCase = lastCase.current !== null && lastCase.current !== caseId;
    lastCase.current = caseId;
    let cancelled = false;
    const load = async () => {
      if (otherCase) {
        setEntered(NOTHING_ENTERED);
        setLeft([]);
        setProgress([]);
      }
      try {
        const res = await apiFetch(`/api/v1/daavisetu/cases/${caseId}/claim/progress`, { headers: caseAuthHeaders(caseToken) });
        if (!res.ok) throw new Error(await apiErrorMessage(res));
        const { fields } = (await res.json()) as { fields: FieldProgress[] };
        if (cancelled) return;
        const before = confirmedBefore(fields);
        setProgress(fields);
        setProgressFailed(false);
        setEntered((typed) => withoutOverwriting(typed, before.entered));
        setLeft((now) => (now.length > 0 ? now : before.left));
      } catch {
        if (!cancelled) setProgressFailed(true);
      }
    };
    void load();
    return () => {
      cancelled = true;
    };
  }, [caseId, caseToken]);

  const proposalsFor = (name: SheetField) => progress.find((f) => f.field === name)?.proposals ?? [];
  const states = SHEET_FIELDS.map((name) => fieldState(name, entered, left, proposalsFor(name)));
  const count = (state: string) => states.filter((s) => s === state).length;
  const allDone = count("waiting") + count("missing") === 0;

  const keepTyped = async () => {
    if (!caseId) return;
    const typed: [FactKey, string][] = [["policy_number", policyId], ["hospital_name", hospital], ["diagnosis", diagnosis]];
    const facts = typed.filter(([, v]) => v.trim()).map(([key, v]): ClaimFactInput => ({ key, value: v.trim(), source: "typed" }));
    try {
      await saveClaimFacts(caseId, facts);
      if (lastCase.current === caseId) setSaveFailed(false);
    } catch {
      if (lastCase.current === caseId) setSaveFailed(true);
    }
  };

  const handleGenerate = async () => {
    if (!caseId) return;
    if (!patientName.trim() || !policyId.trim()) return;
    void keepTyped();
    await api.execute(`/api/v1/daavisetu/cases/${caseId}/claim`, {
      headers: caseAuthHeaders(caseToken),
      body: claimBody(entered, left),
    });
  };

  /** Saves a file, encrypted when the person asked for a password. */
  const saveFile = async (blob: Blob, filename: string) => {
    if (!protect) return saveBytes(blob, filename, blob.type);
    if (protectionProblem) throw new Error(tr(protectionProblem));
    const sealed = await encryptPackage(await blob.arrayBuffer(), protectPassword);
    saveBytes(sealed as BlobPart, `${filename}${ENCRYPTED_EXTENSION}`, "application/octet-stream");
  };

  const downloadBlob = async (path: string, filename: string, notFoundLabel: string) => {
    if (!caseId) return;
    setDownloadError(null);
    if (protect && protectionProblem) {
      setDownloadError(tr(protectionProblem));
      return;
    }
    try {
      // A plain <a href> cannot carry the X-Case-Access-Token header (ADR-009), so the
      // file is fetched here and handed to the browser as a blob download instead.
      const res = await apiFetch(path, {
        headers: caseAuthHeaders(caseToken),
      });
      if (!res.ok) {
        setDownloadError(tr("Could not download the {notFoundLabel}: {reason}", { notFoundLabel: notFoundLabel, reason: await apiErrorMessage(res) }));
        return;
      }
      const blob = await res.blob();
      setBusy(protect);
      await saveFile(blob, filename);
    } catch {
      setDownloadError(tr("Could not download the {notFoundLabel}. Is the backend reachable?", { notFoundLabel: notFoundLabel }));
    } finally {
      setBusy(false);
    }
  };

  const handleDownloadPdf = () =>
    downloadBlob(`/api/v1/daavisetu/cases/${caseId}/claim/pdf`, `preauth_${caseId}.pdf`, "PDF");

  // #81 — ZIP package: the pre-auth PDF, a redacted case-summary excerpt (when Kadi
  // extracted one), and a manifest disclosing exactly what is and is not included.
  const handleDownloadPackage = () =>
    downloadBlob(`/api/v1/daavisetu/cases/${caseId}/claim/package`, `claim_package_${caseId}.zip`, "claim package");

  const result = api.data;
  const costText = (cost: number | null) => (cost === null ? tr("Left for the hospital") : `₹${cost.toLocaleString("en-IN")}`);

  const copySummary = async () => {
    if (!result) return;
    const packageSummary = [
      `Pre-Authorization Package: ${result.claim_id}`,
      `Patient: ${result.form_data.patient_name}`,
      `Policy: ${result.form_data.policy_number}`,
      `Hospital: ${result.form_data.hospital_name}`,
      `Diagnosis: ${result.form_data.diagnosis || "to be filled in by the hospital"}`,
      `Treatment: ${result.form_data.treatment_plan || "to be filled in by the hospital"}`,
      `Estimated Cost: ${result.form_data.estimated_cost === null ? "to be filled in by the hospital" : `₹${result.form_data.estimated_cost.toLocaleString("en-IN")}`}`,
    ].join("\n");
    try {
      await navigator.clipboard.writeText(packageSummary);
      setCopied(true);
      setTimeout(() => setCopied(false), 1800);
    } catch {
      setDownloadError(tr("Could not copy to the clipboard."));
    }
  };

  const box = (id: string, name: SheetField, label: string, placeholder?: string) => (
    <SheetFieldInput
      id={id}
      field={name}
      label={label}
      placeholder={placeholder}
      value={entered[name]}
      state={fieldState(name, entered, left, proposalsFor(name))}
      proposals={proposalsFor(name)}
      onChange={(value) => setEntered((now) => ({ ...now, [name]: value }))}
      onLeave={(leave) => setLeft((now) => [...now.filter((f) => f !== name), ...(leave ? [name] : [])])}
    />
  );

  return (
    <div className="module-panel">
      <header className="ws-mod-hero ws-mod-daavisetu">
        <div className="ws-mod-hero-copy">
          <p className="lp-kicker">{tr("DaaviSetu · cashless pre-authorisation")}</p>
          <h2>{t.title}</h2>
          <p>{t.desc}</p>
          <div className="ws-kadi-badges">
            <StatusBadge tone="neutral">{tr("Readiness checklist from your documents")}</StatusBadge>
            <StatusBadge tone="neutral">{tr("Ends at Package ready: you submit it yourself")}</StatusBadge>
          </div>
        </div>
        <div className="ws-mod-hero-art" aria-hidden="true">
          <DocumentScanIllustration size={100} />
        </div>
      </header>

      {!caseId && (
        <div className="module-empty">
          <span className="module-empty-icon" aria-hidden="true">
            <DocumentScanIllustration size={84} />
          </span>
          <div>
            <strong>{tr("No document checked yet")}</strong>
            <p>{tr("Upload a hospital document first to create a case. DaaviSetu then checks which commonly requested documents it can find, and shows what it can put on the pre-authorisation form. Nothing goes on the form until you say yes.")}</p>
            <a href="/app#intake-dropzone" className="btn btn-secondary btn-compact">{tr("Add a document")}</a>
          </div>
        </div>
      )}

      <ol className="ds-steps">
        {/* ADR-011: documentation completeness + clinician fact confirmation (no approval claims) */}
        {caseId && (
          <li className="ds-step">
            <span className="ds-step-num" aria-hidden="true">1</span>
            <div className="ds-step-body">
              <PreauthReadinessPanel caseId={caseId} caseToken={caseToken} lang={currentLang} />
            </div>
          </li>
        )}

        <li className={`ds-step ${caseId ? "" : "is-disabled"}`}>
          <span className="ds-step-num" aria-hidden="true">{caseId ? 2 : 1}</span>
          <div className="ds-step-body">
            <section className="case-panel bn-card" aria-labelledby="ds-form-title">
              <h3 id="ds-form-title">{tr("Fill the pre-authorisation form")}</h3>
              <p className="bn-fine">{tr("Type each value, or say yes to what we found in your case. Nothing goes on the form without your yes. The hospital can fill in the diagnosis, the treatment and the cost.")}</p>
              <div className="ds-grid">
                {box("ds-patient", "patient_name", t.patientName, t.patientNamePlaceholder)}
                {box("ds-policy", "policy_number", t.policyId, t.policyIdPlaceholder)}
                {box("ds-hospital", "hospital_name", t.hospital)}
                {box("ds-treatment", "treatment_plan", t.treatment)}
                {box("ds-diagnosis", "diagnosis", t.diagnosis)}
                {box("ds-cost", "estimated_cost", tr("Estimated cost (₹)"))}
              </div>
              {caseId && (
                <p className="ds-hint" role="status">
                  {tr("{filled} filled · {waiting} waiting for your yes · {missing} missing · {hospital} left for the hospital", {
                    filled: count("filled"), waiting: count("waiting"), missing: count("missing"), hospital: count("left_for_hospital"),
                  })}
                </p>
              )}
              {progressFailed && <p className="bn-fine" role="status">{tr("Could not load what your case already says. You can type every value.")}</p>}
              <div className="ds-form-actions">
                <button type="button" className="btn btn-primary" onClick={handleGenerate} disabled={api.loading || !caseId || !allDone}>
                  {api.loading ? (
                    <>
                      <span className="spinner" aria-hidden="true" />{tr("Filling the form…")}</>
                  ) : (
                    t.generateBtn
                  )}
                </button>
                <span className="ds-hint">
                  {!caseId
                    ? tr("Available once a document has been read.")
                    : !allDone
                      ? tr("Say yes, type a value, or leave it for the hospital. Then the form can be made.")
                      : null}
                </span>
              </div>
              {saveFailed && (
                <p className="bn-fine" role="status">{tr("These details could not be saved with your case. You may have to type them again next time.")}</p>
              )}
              {api.error && (
                <StatePanel kind="error" onRetry={handleGenerate}>{tr("Could not fill the form: {error}", { error: api.error })}</StatePanel>
              )}
            </section>
          </div>
        </li>

        {result && (
          <li className="ds-step">
            <span className="ds-step-num is-done" aria-hidden="true">
              <svg width="14" height="14" viewBox="0 0 24 24" className="lp-icon">
                <path d="M5 12.5l4.2 4.2L19 7" />
              </svg>
            </span>
            <div className="ds-step-body">
              <section className="case-panel bn-card ds-result" aria-labelledby="ds-result-title">
                <div className="case-panel-head">
                  <h3 id="ds-result-title">{t.preAuthSummary}</h3>
                  <span className="bn-badges">
                    <span className="badge badge-info" title={tr("A summary for the hospital's insurance desk. It is not an IRDAI or insurer form.")}>{tr("Information sheet")}</span>
                    <span className="badge badge-demo code-tabular">{result.claim_id}</span>
                  </span>
                </div>

                <dl className="ds-summary">
                  <div>
                    <dt>{tr("Patient")}</dt>
                    <dd>{result.form_data.patient_name}</dd>
                  </div>
                  <div>
                    <dt>{tr("Policy number")}</dt>
                    <dd className="code-tabular">{result.form_data.policy_number}</dd>
                  </div>
                  <div>
                    <dt>{tr("Hospital")}</dt>
                    <dd>{result.form_data.hospital_name}</dd>
                  </div>
                  <div>
                    <dt>{tr("Treatment plan")}</dt>
                    <dd>{result.form_data.treatment_plan || tr("Left for the hospital")}</dd>
                  </div>
                  <div>
                    <dt>{tr("Diagnosis")}</dt>
                    <dd>{result.form_data.diagnosis || tr("Left for the hospital")}</dd>
                  </div>
                  <div>
                    <dt>{tr("Estimated cost")}</dt>
                    <dd className="code-tabular">{costText(result.form_data.estimated_cost)}</dd>
                  </div>
                </dl>

                <p className={`ds-status ${result.status === "ready_for_review" ? "is-ready" : ""}`}>
                  {result.status === "ready_for_review"
                    ? tr("Ready for you to review — check every field before the hospital desk sends it to the insurer.")
                    : tr("Status: {status}", { status: result.status })}
                </p>

                <div className="bn-actions-row">
                  <button type="button" onClick={handleDownloadPdf} className="btn btn-primary" disabled={busy}>
                    <svg width="16" height="16" viewBox="0 0 24 24" aria-hidden="true" className="lp-icon">
                      <path d="M12 4v11M7 10l5 5 5-5M5 20h14" />
                    </svg>{tr("Download pre-authorisation PDF")}</button>
                  <button type="button" onClick={handleDownloadPackage} className="btn btn-secondary" disabled={busy}>
                    <svg width="16" height="16" viewBox="0 0 24 24" aria-hidden="true" className="lp-icon">
                      <path d="M4 7h16v13H4zM9 7V4h6v3M4 12h16" />
                    </svg>{tr("Download claim package (ZIP)")}</button>
                  <button type="button" className="btn btn-ghost" onClick={() => void copySummary()}>
                    {copied ? tr("Copied") : tr("Copy summary")}
                  </button>
                </div>

                <label className="consent-wrapper ds-protect">
                  <input type="checkbox" className="consent-checkbox" checked={protect} onChange={(e) => setProtect(e.target.checked)} />
                  <span>{tr("Protect downloads with a password (encrypted on this device)")}</span>
                </label>
                {protect && (
                  <div className="claim-pack-password">
                    <div className="grid-2">
                      <input type="password" className="input-field" autoComplete="new-password" placeholder={tr("Password (8+ characters)")} aria-label={tr("Download password")} value={protectPassword} onChange={(e) => setProtectPassword(e.target.value)} />
                      <input type="password" className="input-field" autoComplete="new-password" placeholder={tr("Repeat password")} aria-label={tr("Repeat download password")} value={protectConfirm} onChange={(e) => setProtectConfirm(e.target.value)} />
                    </div>
                    <p className="claim-pack-note">{tr("The password is never sent to our servers and cannot be recovered. If you forget it, the file cannot be opened. The downloaded file ends in {extension}; open it with “Unlock a protected file” below.", { extension: ENCRYPTED_EXTENSION })}{busy ? tr(" Encrypting…") : ""}
                    </p>
                  </div>
                )}
                <details className="ds-unlock">
                  <summary>{tr("Unlock a protected file")}</summary>
                  <div className="grid-2">
                    <input type="password" className="input-field" autoComplete="off" placeholder={tr("Password")} aria-label={tr("Unlock password")} value={unlockPassword} onChange={(e) => setUnlockPassword(e.target.value)} />
                    <input type="file" className="input-field" accept={ENCRYPTED_EXTENSION} aria-label={tr("Protected file")} onChange={(e) => { void handleUnlock(e.target.files?.[0]); e.target.value = ""; }} />
                  </div>
                  {unlockMessage && <p className="claim-pack-note">{unlockMessage}</p>}
                </details>
                {downloadError && <StatePanel kind="error">{downloadError}</StatePanel>}
              </section>
            </div>
          </li>
        )}

        {caseId && (
          <li className="ds-step">
            <span className="ds-step-num" aria-hidden="true">{result ? 4 : 3}</span>
            <div className="ds-step-body">
              <section className="case-panel bn-card" aria-labelledby="ds-limits-title">
                <h3 id="ds-limits-title">{tr("Limits in your policy")}</h3>
                <p className="bn-fine">{tr("Before you are admitted: compare the sum insured, room limit, co-payment and waiting periods of your policy with your plan. Each warning shows the words of your policy.")}</p>
                {showLimits ? (
                  <PolicyLimits key={caseId} caseId={caseId} cost={entered.estimated_cost} />
                ) : (
                  <button type="button" className="btn btn-secondary" onClick={() => setShowLimits(true)}>{tr("Check my policy")}</button>
                )}
              </section>
            </div>
          </li>
        )}

        {caseId && (
          <li className="ds-step">
            <span className="ds-step-num" aria-hidden="true">{result ? 5 : 4}</span>
            <div className="ds-step-body">
              <section className="case-panel bn-card" aria-labelledby="ds-full-title">
                <h3 id="ds-full-title">{tr("The full standard form")}</h3>
                <p className="bn-fine">{tr("The request form for cashless treatment has 92 boxes. You fill in your part. The doctor and the hospital fill in the rest.")}</p>
                {showForm ? (
                  <StandardForm key={caseId} caseId={caseId} caseToken={caseToken} sheet={result} onFile={saveFile} />
                ) : (
                  <button type="button" className="btn btn-secondary" onClick={() => setShowForm(true)}>{tr("Open the full form")}</button>
                )}
              </section>
            </div>
          </li>
        )}

        {caseId && (
          <li className="ds-step">
            <span className="ds-step-num" aria-hidden="true">{result ? 6 : 5}</span>
            <div className="ds-step-body">
              <section className="case-panel bn-card" aria-labelledby="ds-after-title">
                <h3 id="ds-after-title">{tr("After the request was sent")}</h3>
                <p className="bn-fine">{tr("The insurer or TPA may ask a question or refuse. Get a draft reply, or take the refusal to BimaNyay.")}</p>
                {showAfter ? (
                  <AfterRequest caseId={caseId} caseToken={caseToken} />
                ) : (
                  <button type="button" className="btn btn-secondary" onClick={() => setShowAfter(true)}>{tr("They answered the request")}</button>
                )}
              </section>
            </div>
          </li>
        )}
      </ol>
    </div>
  );
};
