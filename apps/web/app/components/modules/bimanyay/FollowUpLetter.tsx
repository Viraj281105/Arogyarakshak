"use client";

import React, { useState } from "react";
import { Language, translations } from "../../../translations";
import { useT } from "../../../i18n/useT";
import { msg } from "../../../i18n/format";
import { useApi, caseAuthHeaders } from "../../../hooks/useApi";
import { StatePanel } from "../../clinical/StatePanel";
import type { FollowUpResult } from "./types";
import { factValue, followUpBase, followUpGap, type ClaimFact, type FollowUpGap } from "../../../shared/api-client";
import { buildFollowUpBody, initialEdits, type AnalyzedFacts, type FollowUpEdits, type ReplyKind } from "./followUp";

const KINDS: { id: ReplyKind; label: string }[] = [
  { id: "REJECTED_AGAIN", label: msg("The insurer kept its decision") },
  { id: "NEW_REASON", label: msg("The insurer gave a different reason") },
  { id: "PART_PAID", label: msg("The insurer paid part of the claim") },
  { id: "NO_REPLY", label: msg("I have had no reply") },
];

const GAP: Record<FollowUpGap, string> = {
  FIRST_DATE: msg("Your saved details changed after the first time. Enter the date you sent your first appeal, so the letter compares with what you said then."),
  FIRST_FRAUD: msg("Say whether the insurer's first letter alleged fraud too, so the letter does not call it new when it is not."),
};

interface FollowUpProps {
  /** The facts saved with the case, with the values they replaced (ADR-041). */
  saved: ClaimFact[];
  /** The facts checked on this visit, or null when the person came back for the insurer's reply. */
  checkedNow: AnalyzedFacts | null;
  currentLang: Language;
  caseToken?: string;
}

/** "The insurer replied": a second letter that says what changed and repeats no claim the new facts do not support (5.5). */
export function FollowUpLetter({ saved, checkedNow, currentLang, caseToken }: FollowUpProps) {
  const tr = useT();
  const t = translations[currentLang].modules.bimanyay;
  const api = useApi<FollowUpResult>();
  const [open, setOpen] = useState(false);
  const [edits, setEdits] = useState<FollowUpEdits | null>(() => {
    const start = followUpBase(saved, checkedNow, "");
    if (!start) return null;
    const newLetterSaved = start.fromSaved && (saved.find((f) => f.key === "letter_date")?.earlier.length ?? 0) > 0;
    return { ...initialEdits(start.current), letterDate: newLetterSaved ? factValue(saved, "letter_date") ?? "" : "" };
  });
  const [fraudFirst, setFraudFirst] = useState("unknown");
  const [gap, setGap] = useState<FollowUpGap | null>(null);
  const [copied, setCopied] = useState<"yes" | "failed" | null>(null);
  const set = <K extends keyof FollowUpEdits>(key: K, value: FollowUpEdits[K]) => setEdits((prev) => prev && { ...prev, [key]: value });
  const base = edits && followUpBase(saved, checkedNow, edits.firstAppealDate);
  if (!edits || !base) return null;
  const noReply = edits.replyKind === "NO_REPLY";
  const askFirstFraud = base.fromSaved && !noReply && edits.fraud === "yes";

  const submit = async () => {
    const missing = followUpGap(base, noReply ? "unknown" : edits.fraud, fraudFirst);
    setGap(missing);
    if (missing) return;
    const earlier = askFirstFraud ? { ...base.earlier, fraud_alleged: fraudFirst === "yes" } : base.earlier;
    setCopied(null);
    await api.execute(`/api/v1/bimanyay/follow-up?language=${currentLang}`, {
      headers: caseAuthHeaders(caseToken),
      body: noReply
        ? buildFollowUpBody(earlier, { ...initialEdits(earlier), replyKind: "NO_REPLY", firstAppealDate: edits.firstAppealDate })
        : buildFollowUpBody(earlier, edits, base.current),
    });
  };

  const copy = async () => {
    if (!api.data) return;
    try {
      await navigator.clipboard.writeText(api.data.letter);
      setCopied("yes");
    } catch {
      setCopied("failed");
    }
  };

  const field = (id: string, label: string, control: React.ReactNode) => (
    <div className="ds-field">
      <label className="input-label" htmlFor={id}>{label}</label>
      {control}
    </div>
  );
  const yesNo = (id: string, label: string, key: "fraud" | "clause") =>
    field(
      id,
      label,
      <select id={id} className="select-field" value={edits[key]} onChange={(e) => set(key, e.target.value)}>
        <option value="unknown">{tr("Not sure")}</option>
        <option value="yes">{tr("Yes")}</option>
        <option value="no">{tr("No")}</option>
      </select>,
    );

  return (
    <section className="case-panel bn-card" aria-labelledby="bm-followup-title">
      <div className="case-panel-head">
        <h3 id="bm-followup-title">{tr("The insurer replied? Write a follow-up")}</h3>
      </div>
      <p className="bn-fine">
        {tr("Starts from what you entered the first time. Change only what the insurer's newest letter says differently. The letter says what changed and does not repeat anything the new facts no longer support.")}
      </p>
      {!open ? (
        <button type="button" className="btn btn-secondary" onClick={() => setOpen(true)} aria-expanded={false} aria-controls="bm-followup-form">
          {tr("Write a follow-up letter")}
        </button>
      ) : (
        <div id="bm-followup-form">
          <div className="ds-grid">
            {field(
              "bm-fu-kind",
              tr("What happened since your first appeal?"),
              <select id="bm-fu-kind" className="select-field" value={edits.replyKind} onChange={(e) => set("replyKind", e.target.value as ReplyKind)}>
                {KINDS.map((k) => (
                  <option key={k.id} value={k.id}>{tr(k.label)}</option>
                ))}
              </select>,
            )}
            {field(
              "bm-fu-first",
              base.needsFirstDate ? tr("Date you sent your first appeal") : tr("Date you sent your first appeal (optional)"),
              <input id="bm-fu-first" type="date" className="input-field" value={edits.firstAppealDate} onChange={(e) => set("firstAppealDate", e.target.value)} />,
            )}
          </div>
          {!noReply && (
            <>
              <div className="ds-grid">
                {field(
                  "bm-fu-date",
                  tr("Date of the insurer's reply (optional)"),
                  <input id="bm-fu-date" type="date" className="input-field" value={edits.replyDate} onChange={(e) => set("replyDate", e.target.value)} />,
                )}
                {field(
                  "bm-fu-letter-date",
                  tr("Date on the insurer's newest letter (optional)"),
                  <input id="bm-fu-letter-date" type="date" className="input-field" value={edits.letterDate} onChange={(e) => set("letterDate", e.target.value)} />,
                )}
              </div>
              <div className="ds-field">
                <label className="input-label" htmlFor="bm-fu-reason">{tr("Reason given in the newest letter")}</label>
                <textarea id="bm-fu-reason" className="input-field" rows={3} value={edits.reason} onChange={(e) => set("reason", e.target.value)} />
              </div>
              <div className="ds-grid">
                {field(
                  "bm-fu-category",
                  t.denialCategory,
                  <select id="bm-fu-category" className="select-field" value={edits.category} onChange={(e) => set("category", e.target.value)}>
                    <option value="PED_NON_DISCLOSURE">{t.denialCategoryPedNonDisclosure}</option>
                    <option value="ROOM_RENT_CAPPING">{t.denialCategoryRoomRentCapping}</option>
                    <option value="INVESTIGATION_ONLY">{t.denialCategoryInvestigationOnly}</option>
                    <option value="DELAYED_INTIMATION">{t.denialCategoryDelayedIntimation}</option>
                    <option value="EXCLUSION_CLAUSE">{tr("Policy exclusion")}</option>
                    <option value="NOT_MEDICALLY_NECESSARY">{tr("Treatment said not to be medically necessary")}</option>
                    <option value="OTHER">{tr("Another reason (not listed)")}</option>
                  </select>,
                )}
                {field(
                  "bm-fu-denied",
                  tr("Amount still refused or deducted (₹)"),
                  <input id="bm-fu-denied" type="number" min="0" className="input-field" value={edits.denied} onChange={(e) => set("denied", e.target.value)} />,
                )}
              </div>
              <div className="ds-grid">
                {yesNo("bm-fu-fraud", tr("Does the newest letter allege fraud?"), "fraud")}
                {yesNo("bm-fu-clause", tr("Does it point to specific policy terms?"), "clause")}
              </div>
              {askFirstFraud &&
                field(
                  "bm-fu-first-fraud",
                  tr("Did the insurer's first letter allege fraud too?"),
                  <select id="bm-fu-first-fraud" className="select-field" value={fraudFirst} onChange={(e) => setFraudFirst(e.target.value)}>
                    <option value="unknown">{tr("Choose an answer")}</option>
                    <option value="yes">{tr("Yes")}</option>
                    <option value="no">{tr("No")}</option>
                  </select>,
                )}
            </>
          )}
          <div className="ds-form-actions">
            <button type="button" className="btn btn-primary" onClick={() => void submit()} disabled={api.loading}>
              {api.loading ? tr("Writing…") : tr("Write the follow-up letter")}
            </button>
          </div>
          {gap && <StatePanel kind="warning">{tr(GAP[gap])}</StatePanel>}
        </div>
      )}
      {api.error && <StatePanel kind="error">{tr("Could not write the follow-up: {error}", { error: api.error })}</StatePanel>}
      {api.data && (
        <div className="bm-draft" aria-live="polite">
          <h4>{tr("What changed since your first appeal")}</h4>
          {api.data.changes.length > 0 ? (
            <ul>{api.data.changes.map((c) => <li key={c}>{c}</li>)}</ul>
          ) : (
            <p className="bn-fine">{tr("Nothing you entered is different from the first time.")}</p>
          )}
          {api.data.no_longer_relied_on.length > 0 && (
            <>
              <h4>{tr("Points from your first appeal that the letter drops")}</h4>
              <p className="bn-fine">{tr("The facts you now have do not support these, so the letter does not repeat them.")}</p>
              <ul>{api.data.no_longer_relied_on.map((c) => <li key={c}>{c}</li>)}</ul>
            </>
          )}
          <article className="bn-letter">
            <pre tabIndex={0}>{api.data.letter}</pre>
          </article>
          <div className="bn-actions-row">
            <button type="button" className="btn btn-secondary" onClick={() => void copy()}>
              {copied === "yes" ? t.copied : t.copyDraft}
            </button>
            {copied === "failed" && <span className="ds-hint">{tr("Could not copy — select the text and copy it instead.")}</span>}
          </div>
          <p className="bn-fine">{tr("Drafted by software from what you entered. Review and edit before sending; this is not legal advice.")}</p>
        </div>
      )}
    </section>
  );
}
