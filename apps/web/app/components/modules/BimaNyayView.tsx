"use client";

import React, { useEffect, useRef, useState } from "react";
import dynamic from "next/dynamic";
import { Language, translations } from "../../translations";
import { useApi, caseAuthHeaders } from "../../hooks/useApi";
import { StatePanel } from "../clinical/StatePanel";
import { LazyPanel } from "../LazyPanel";
import { LazyModulePlan } from "../actions/LazyModulePlan";
import { AppealDrafts } from "./bimanyay/AppealDrafts";
import { ClinicalSection } from "./bimanyay/ClinicalSection";
import { DisputeSummary } from "./bimanyay/DisputeSummary";
import { ConfirmFacts, localToday } from "./bimanyay/ConfirmFacts";
import { DeductionMatch } from "./bimanyay/DeductionMatch";
import { LetterUpload } from "./bimanyay/LetterUpload";
import { RejectionQuestions, RejectionTypeOptions } from "./bimanyay/RejectionQuestions";
import { SlaTimeline } from "./bimanyay/SlaTimeline";
import { NextStep } from "./bimanyay/NextStep";
import { NextQuestion } from "./bimanyay/NextQuestion";
import type { DisputeAuditResult, GrievanceTrackerResponse } from "./bimanyay/types";
import { InsuranceShieldIllustration } from "../illustrations/Illustrations";
import { StatusBadge } from "../ui/Badges";
import { useT } from "../../i18n/useT";
import type { DenialLetterRead } from "../../lib/denialLetter";
import { confirmedTotal, type ConfirmedLetter } from "../../lib/confirmFacts";
import { loadClaimFacts, removeClaimFact, saveClaimFacts } from "../../lib/claimFactsApi";
import {
  afterAnswer, afterSkip, answerChanges, answerForm, answersFromFacts, appealFacts, clearedFacts, factsFromForm, fillAnswers, formFromFacts, HIDDEN_MARK, isFromCase, letterFacts, NO_ANSWERS, NOTHING_ASKED, outdatedByLetter, outdatedFacts, policyFromAnswers, rejectionFields, sentDay,
  type AppealFacts, type Asked, type AskedFacts, type ClaimFact, type ClaimFactInput, type FactKey, type QuestionKey, type RejectionAnswers,
} from "../../shared/api-client";
import { rejectionTypeNames } from "../../lib/rejectionWords";

// Only for a letter that names a clause, so it is not part of the first load.
const PolicyClauseCheck = dynamic(() => import("./bimanyay/PolicyClauseCheck").then((m) => m.PolicyClauseCheck), {
  loading: () => <LazyPanel minHeight="12rem" />,
});

// Used once the first complaint is out, which is usually another visit.
const DisputePath = dynamic(() => import("./bimanyay/DisputePath").then((m) => m.DisputePath), {
  loading: () => <LazyPanel minHeight="12rem" />,
});

interface BimaNyayViewProps {
  currentLang: Language;
  caseId?: string;
  caseToken?: string;
}

const inr = (n: number) => `₹${n.toLocaleString("en-IN")}`;

/** BimaNyay: audit a claim denial against IRDAI rules, draft the three-tier appeals and
 *  track the statutory deadlines. The dossier form lives here; results are composed. */
export const BimaNyayView: React.FC<BimaNyayViewProps> = ({ currentLang, caseId, caseToken }) => {
  const tr = useT();
  const t = translations[currentLang].modules.bimanyay;
  const analyzeApi = useApi<DisputeAuditResult>();
  const timelineApi = useApi<GrievanceTrackerResponse>();

  // SEC-04: when a case is active, the dispute record is linked to it (and becomes
  // evidence a clinical reviewer can see, labelled PATIENT_PROVIDED).
  const caseQuery = caseId ? `&case_id=${encodeURIComponent(caseId)}` : "";

  // Form State
  // Empty by default: pre-filled values were submitted verbatim by users who did not
  // edit them, producing determinations about a fabricated person.
  const [policyNumber, setPolicyNumber] = useState("");
  const [insurerName, setInsurerName] = useState("");
  const [policyAgeYears, setPolicyAgeYears] = useState("");
  const [claimedAmount, setClaimedAmount] = useState("");
  const [deniedAmount, setDeniedAmount] = useState("");
  const [denialCategory, setDenialCategory] = useState("");
  const [denialReason, setDenialReason] = useState("");
  const [diagnosis, setDiagnosis] = useState("");
  // "unknown" is sent as null: the rules then ask for the fact instead of assuming it.
  const [fraudAlleged, setFraudAlleged] = useState("unknown");
  const [clauseCited, setClauseCited] = useState("unknown");
  // What the insurer paid and the clause it names, as the letter says them (ADR-059). Both optional.
  const [paidAmount, setPaidAmount] = useState("");
  const [clauseText, setClauseText] = useState("");
  // The answers only some types of rejection need (ADR-045); those of another type are not sent.
  const [rejection, setRejection] = useState<RejectionAnswers>(NO_ANSWERS);
  // Date on the insurer's rejection letter (optional): the Ombudsman's one year runs from it.
  const [replyDate, setReplyDate] = useState("");
  // The insurer's claim number, which is not the policy number. Optional; never filled in for the person.
  const [claimNumber, setClaimNumber] = useState("");
  // The day the person sent (or will send) the step-1 complaint: the deadlines are counted from it.
  // Asked, never assumed: with no date the deadlines are not calculated.
  const [startDate, setStartDate] = useState("");
  // The date the deadlines were actually counted from (the timeline request's date_initiated).
  const [countedFrom, setCountedFrom] = useState<string | null>(null);
  // What the reader proposed from an uploaded rejection letter. Proposals only: a value reaches the form only
  // through applyLetterValues, which the check screen (ConfirmFacts) calls with the rows the person confirmed.
  const [letterRead, setLetterRead] = useState<DenialLetterRead | null>(null);
  // How many confirmed values were added to the form (null until the person has used them), and a key that
  // restarts the upload step when the person walks away from the check screen.
  const [lettersApplied, setLettersApplied] = useState<number | null>(null);
  const [uploadKey, setUploadKey] = useState(0);
  // Exactly what the first analysis was sent with: what follows the first complaint is compared with it.
  const [analyzedFacts, setAnalyzedFacts] = useState<AppealFacts | null>(null);
  // One question at a time after a check (ADR-060): what was asked since the last full check, the result those questions
  // came from (it stays on screen while the check runs again), and which question started the check that is running.
  const [asked, setAsked] = useState<Asked>(NOTHING_ASKED);
  const [askedFrom, setAskedFrom] = useState<DisputeAuditResult | null>(null);
  const [lastAnswer, setLastAnswer] = useState<QuestionKey | null>(null);

  // What the person confirmed for this case before (ADR-041). Their own values, so they may fill the form;
  // each stays marked "from your case" until it is changed.
  const [saved, setSaved] = useState<ClaimFact[]>([]);
  const [filledFromCase, setFilledFromCase] = useState(false);
  const [saveState, setSaveState] = useState<"saved" | "failed" | null>(null);
  const lastCase = useRef<string | null>(null);

  useEffect(() => {
    if (!caseId) return;
    // Another case was open here: none of its values may stay. Otherwise what the person typed first wins.
    const replace = lastCase.current !== null && lastCase.current !== caseId;
    lastCase.current = caseId;
    let cancelled = false;
    const fill = (facts: ClaimFact[]) => {
      const form = formFromFacts(facts);
      const put = (set: React.Dispatch<React.SetStateAction<string>>, value: string | undefined, empty = "") =>
        set((typed) => (replace || typed === empty ? value ?? empty : typed));
      put(setPolicyNumber, form.policyNumber);
      put(setInsurerName, form.insurerName);
      put(setPolicyAgeYears, form.policyAgeYears);
      put(setClaimedAmount, form.claimedAmount);
      put(setDeniedAmount, form.deniedAmount);
      put(setDenialCategory, form.denialCategory);
      put(setDenialReason, form.denialReason);
      put(setDiagnosis, form.diagnosis);
      put(setClaimNumber, form.claimNumber);
      put(setReplyDate, form.replyDate);
      put(setPaidAmount, form.paidAmount);
      put(setClauseText, form.clauseText);
      put(setStartDate, form.complaintDate);
      put(setClauseCited, form.clauseCited, "unknown");
      setRejection((now) => (replace || Object.values(now).every((v) => v === "unknown") ? answersFromFacts(facts) : now));
      setSaved(facts);
      setFilledFromCase(Object.keys(form).length > 0);
      setSaveState(null);
      if (replace) {
        setFraudAlleged("unknown");
        setAnalyzedFacts(null);
        setAsked(NOTHING_ASKED);
        setAskedFrom(null);
      }
    };
    loadClaimFacts(caseId).then(
      (facts) => !cancelled && fill(facts),
      // The form still works by hand, so a failed load is not an error the person must deal with.
      () => !cancelled && replace && fill([]),
    );
    return () => {
      cancelled = true;
    };
  }, [caseId]);

  /** Keeps confirmed facts with the case. A failure never stops the check itself. */
  const keep = async (facts: ClaimFactInput[], cleared: FactKey[] = []) => {
    if (!caseId || facts.length === 0) return;
    try {
      for (const key of cleared) await removeClaimFact(caseId, key);
      const now = await saveClaimFacts(caseId, facts);
      if (lastCase.current !== caseId) return;
      setSaved(now);
      setSaveState("saved");
    } catch {
      if (lastCase.current === caseId) setSaveState("failed");
    }
  };

  /** What the next step after a complaint was told goes into the form above too, so the next check does not take it back. */
  const keepFromDispute = (facts: ClaimFactInput[]) => {
    void keep(facts);
    for (const { key, value } of facts) {
      if (key === "complaint_sent_on") setStartDate(value);
      if (key === "repayment_claim_sent") setRejection((now) => ({ ...now, repaymentSent: value.toLowerCase() }));
    }
  };

  // Every field feeds a legal appeal letter, so none may be blank or invented.
  const bimaNyayFormComplete =
    policyNumber.trim() !== "" &&
    insurerName.trim() !== "" &&
    policyAgeYears.trim() !== "" &&
    claimedAmount.trim() !== "" &&
    deniedAmount.trim() !== "" &&
    denialReason.trim() !== "" &&
    diagnosis.trim() !== "" &&
    denialCategory !== "";
  const missingCount = [policyNumber, insurerName, policyAgeYears, claimedAmount, deniedAmount, denialReason, diagnosis, denialCategory].filter(
    (v) => v.trim() === ""
  ).length;

  // The ONLY place a value read from the letter enters the form. `patch` holds confirmed rows only (confirmFacts.ts).
  const applyLetterValues = (patch: ConfirmedLetter, facts: ClaimFactInput[]) => {
    const outdated = outdatedByLetter({ denialReason, deniedAmount }, patch);
    void keep(facts, outdatedFacts(saved, outdated));
    if (outdated.paid) setPaidAmount("");
    if (outdated.clause) {
      setClauseText("");
      setClauseCited("unknown");
    }
    if (patch.policyNumber !== undefined) setPolicyNumber(patch.policyNumber);
    if (patch.insurerName !== undefined) setInsurerName(patch.insurerName);
    if (patch.claimNumber !== undefined) setClaimNumber(patch.claimNumber);
    if (patch.replyDate !== undefined) setReplyDate(patch.replyDate);
    if (patch.claimedAmount !== undefined) setClaimedAmount(patch.claimedAmount);
    if (patch.deniedAmount !== undefined) setDeniedAmount(patch.deniedAmount);
    if (patch.paidAmount !== undefined) setPaidAmount(patch.paidAmount);
    if (patch.denialReason !== undefined) setDenialReason(patch.denialReason);
    if (patch.clauseCited !== undefined) setClauseCited(patch.clauseCited);
    if (patch.clauseText !== undefined) setClauseText(patch.clauseText);
    if (patch.denialCategory !== undefined) setDenialCategory(patch.denialCategory);
    if (patch.fraudAlleged !== undefined) setFraudAlleged(patch.fraudAlleged);
    setRejection((now) => fillAnswers(now, patch.answers));
    setLettersApplied(confirmedTotal(patch));
    setLetterRead(null);
  };

  const answer = (value: string) => (value === "yes" ? true : value === "no" ? false : null);

  const typedNow: AskedFacts = { denialCategory, replyDate, policyAgeYears, fraudAlleged, clauseCited, rejection };

  /** `now` is the form with an answer just given, which React has not put into the fields yet. */
  const runCheck = async (now: AskedFacts, answered: QuestionKey | null) => {
    if (!bimaNyayFormComplete) return;
    const { denialCategory, replyDate, policyAgeYears, fraudAlleged, clauseCited, rejection } = now;
    setLastAnswer(answered);
    const facts: AppealFacts = {
      policy_number: policyNumber,
      insurer_name: insurerName,
      policy_age_years: parseFloat(policyAgeYears) || 0,
      claimed_amount: parseFloat(claimedAmount) || 0,
      denied_or_deducted_amount: parseFloat(deniedAmount) || 0,
      denial_category: denialCategory,
      denial_reason_raw: denialReason,
      diagnosis,
      fraud_alleged: answer(fraudAlleged),
      ...letterFacts({ paidAmount, clauseText, clauseCited }),
      claim_number: claimNumber.trim() || null,
      insurer_letter_date: replyDate || null,
      ...rejectionFields(denialCategory, rejection),
    };
    setAnalyzedFacts(facts);
    const answers = answerChanges(saved, denialCategory, rejection);
    const complaintDate = sentDay(startDate, localToday());
    void keep(
      [...factsFromForm({ policyNumber, insurerName, policyAgeYears, claimedAmount, deniedAmount, denialCategory, denialReason, diagnosis, claimNumber, replyDate, paidAmount, clauseText, clauseCited, complaintDate }), ...answers.save],
      [...clearedFacts(saved, { claimNumber, replyDate, paidAmount, clauseText, clauseCited, complaintDate }), ...answers.remove],
    );
    await analyzeApi.execute(`/api/v1/bimanyay/analyze?language=${currentLang}${caseQuery}`, {
      headers: caseAuthHeaders(caseToken),
      body: facts,
    });

    // Of the answers to a question, only the letter's date moves a deadline.
    if (answered && answered !== "insurer_letter_date") return;
    // Also fetch the timeline, but only from a date the person gave: counting from today
    // when they complained last month would show deadlines that are too late.
    if (!startDate) {
      setCountedFrom(null);
      return;
    }
    setCountedFrom(startDate);
    // Linked to the open case, so its deadlines reach the claim pack and are deleted with the case.
    await timelineApi.execute(`/api/v1/bimanyay/timeline${caseId ? `?case_id=${encodeURIComponent(caseId)}` : ""}`, {
      headers: caseAuthHeaders(caseToken),
      body: {
        insurer_name: insurerName,
        date_initiated: startDate,
        claim_number: claimNumber.trim() || null,
        current_tier: "LEVEL_1_GRO",
        insurer_reply_date: replyDate || null,
        language: currentLang,
      },
    });
  };

  /** The check button: starts the questions afresh. */
  const handleAnalyze = () => {
    setAsked(NOTHING_ASKED);
    setAskedFrom(null);
    void runCheck(typedNow, null);
  };

  /** An answer goes into the form, where it can be seen and changed, and the check runs again with it. */
  const answerQuestion = (key: QuestionKey, value: string) => {
    const now = answerForm(typedNow, key, value);
    setDenialCategory(now.denialCategory);
    setReplyDate(now.replyDate);
    setPolicyAgeYears(now.policyAgeYears);
    setFraudAlleged(now.fraudAlleged);
    setClauseCited(now.clauseCited);
    setRejection(now.rejection);
    setAsked(afterAnswer(asked, typedNow, key, value));
    setAskedFrom(analyzeApi.data ?? askedFrom);
    void runCheck(now, key);
  };

  const result = analyzeApi.data ?? (analyzeApi.loading ? askedFrom : null);
  const questionsFrom = result ?? askedFrom;
  const isLoading = analyzeApi.loading || timelineApi.loading;
  const claimed = parseFloat(claimedAmount);
  const denied = parseFloat(deniedAmount);
  const deniedShare = claimed > 0 && denied >= 0 ? Math.min(1, denied / claimed) : null;

  const fromCase = (key: FactKey, value: string) => isFromCase(saved, key, value) && <span className="ds-optional">{tr("from your case")}</span>;

  const text = (id: string, label: string, key: FactKey, value: string, set: (v: string) => void, number = false, step?: string) => (
    <div className="ds-field">
      <label className="input-label" htmlFor={id}>
        {label}
        <span className="ds-required">{tr("required")}</span>
        {fromCase(key, value)}
      </label>
      <input
        id={id}
        type={number ? "number" : "text"}
        inputMode={number ? "decimal" : undefined}
        min={number ? 0 : undefined}
        step={step}
        className="input-field"
        value={value}
        onChange={(e) => set(e.target.value)}
      />
    </div>
  );

  const question = (id: string, label: string, value: string, set: (v: string) => void) => (
    <div className="ds-field">
      <label className="input-label" htmlFor={id}>
        {label}
      </label>
      <select id={id} className="select-field" value={value} onChange={(e) => set(e.target.value)}>
        <option value="unknown">{tr("Not sure")}</option>
        <option value="yes">{tr("Yes")}</option>
        <option value="no">{tr("No")}</option>
      </select>
    </div>
  );

  return (
    <div className="module-panel">
      <header className="ws-mod-hero ws-mod-bimanyay">
        <div className="ws-mod-hero-copy">
          <p className="lp-kicker">{tr("BimaNyay · after an insurance denial")}</p>
          <h2>{t.title}</h2>
          <p>{t.desc}</p>
          <div className="ws-kadi-badges">
            <StatusBadge tone="neutral">{tr("Rules from IRDAI circulars and regulations")}</StatusBadge>
            <StatusBadge tone="neutral">{tr("Drafts only: nothing is sent to your insurer")}</StatusBadge>
          </div>
        </div>
        <div className="ws-mod-hero-art" aria-hidden="true">
          <InsuranceShieldIllustration size={104} />
        </div>
      </header>

      <section className="case-panel bn-card" aria-labelledby="bm-form-title">
        <div className="case-panel-head">
          <h3 id="bm-form-title">{t.formTitle}</h3>
          <span className="timeline-count">
            {caseId ? tr("Linked to your case") : tr("Not linked to a case — works from what you type")}
          </span>
        </div>
        <p className="bn-fine">{tr("Copy these from the insurer's denial letter. Every field goes into the appeal drafts, so nothing is guessed or filled in for you.")}</p>

        <LetterUpload
          key={uploadKey}
          onRead={(read) => {
            setLetterRead(read);
            setLettersApplied(null);
          }}
        />
        {letterRead && letterRead.status !== "unreadable" && (
          <ConfirmFacts
            result={letterRead}
            categoryLabels={rejectionTypeNames(t, tr)}
            onApply={applyLetterValues}
            onCancel={() => {
              setLetterRead(null);
              setUploadKey((k) => k + 1);
            }}
          />
        )}
        {lettersApplied !== null && (
          <StatePanel kind="success">
            {lettersApplied === 1
              ? tr("1 value from your letter was added to the form below.")
              : tr("{count} values from your letter were added to the form below.", { count: lettersApplied })}{" "}
            {tr("Check the form, fill in anything still empty, then press the check button.")}
          </StatePanel>
        )}

        {filledFromCase && (
          <StatePanel kind="info">
            {tr("We filled in the details you confirmed for this case before. Check them, and change anything that is different now.")}
            {denialReason.includes(HIDDEN_MARK) && ` ${tr("Where you see [REDACTED], a name was hidden when the reason was saved. Type it again if your letter needs it.")}`}
          </StatePanel>
        )}

        <fieldset className="bm-group">
          <legend>{tr("The policy")}</legend>
          <div className="bm-grid-3">
            {text("bm-policy", t.policyNumber, "policy_number", policyNumber, setPolicyNumber)}
            {text("bm-insurer", t.insurerName, "insurer_name", insurerName, setInsurerName)}
            {text("bm-tenure", t.policyAgeYears, "policy_age_years", policyAgeYears, setPolicyAgeYears, true, "0.5")}
          </div>
        </fieldset>

        <fieldset className="bm-group">
          <legend>{tr("The money")}</legend>
          <div className="ds-grid">
            {text("bm-claimed", t.claimedAmount, "claimed_amount", claimedAmount, setClaimedAmount, true)}
            {text("bm-denied", t.deniedAmount, "denied_amount", deniedAmount, setDeniedAmount, true)}
            <div className="ds-field">
              <label className="input-label" htmlFor="bm-paid">
                {tr("What the insurer paid (₹, optional)")}
                {fromCase("paid_amount", paidAmount)}
              </label>
              <input id="bm-paid" type="number" inputMode="decimal" min={0} className="input-field" value={paidAmount} onChange={(e) => setPaidAmount(e.target.value)} aria-describedby="bm-paid-hint" />
              <p id="bm-paid-hint" className="bn-fine">{tr("Enter 0 if nothing was paid. Leave it empty if you do not know.")}</p>
            </div>
          </div>
          {deniedShare !== null && (
            <div className="bm-share" aria-live="polite">
              <div className="bm-share-bar" aria-hidden="true">
                <span style={{ width: `${(deniedShare * 100).toFixed(1)}%` }} />
              </div>
              <span>
                {tr("{denied} of {claimed} denied — {percent}% of the claim", { denied: inr(denied), claimed: inr(claimed), percent: (deniedShare * 100).toFixed(0) })}{denied > claimed && tr(" (the denied amount is larger than the claim — check the figures)")}
              </span>
            </div>
          )}
        </fieldset>

        <fieldset className="bm-group">
          <legend>{tr("The denial")}</legend>
          <div className="ds-grid">
            <div className="ds-field">
              <label className="input-label" htmlFor="bm-category">
                {t.denialCategory}
                <span className="ds-required">{tr("required")}</span>
                {fromCase("denial_category", denialCategory)}
              </label>
              <select id="bm-category" className="select-field" value={denialCategory} onChange={(e) => setDenialCategory(e.target.value)}>
                <option value="" disabled>{tr("Choose the type of rejection")}</option>
                <RejectionTypeOptions />
              </select>
            </div>
            {text("bm-diagnosis", t.diagnosis, "diagnosis", diagnosis, setDiagnosis)}
          </div>
          {denialCategory === "WAITING_PERIOD" && <p className="bn-fine">{tr("For a waiting period, count the years up to the day of admission, and only years renewed without a break.")}</p>}
          <RejectionQuestions idPrefix="bm-type" type={denialCategory} answers={rejection} onChange={setRejection} />
          <div className="ds-grid">
            {question("bm-fraud", tr("Does the insurer's letter allege fraud?"), fraudAlleged, setFraudAlleged)}
            {question("bm-terms", tr("Does the letter point to specific policy terms?"), clauseCited, setClauseCited)}
            {clauseCited !== "no" && (
              <div className="ds-field">
                <label className="input-label" htmlFor="bm-clause">
                  {tr("Clause the letter names (optional)")}
                  {fromCase("clause_cited", clauseText)}
                </label>
                <input id="bm-clause" type="text" maxLength={300} className="input-field" value={clauseText} onChange={(e) => setClauseText(e.target.value)} aria-describedby="bm-clause-hint" />
                <p id="bm-clause-hint" className="bn-fine">{tr("Copy it as the letter writes it, for example Clause 4.2 or Code Excl02. It is printed in the letter to the insurer.")}</p>
              </div>
            )}
          </div>
          <div className="ds-grid">
            <div className="ds-field">
              <label className="input-label" htmlFor="bm-claim-number">
                {tr("Claim number (not the policy number)")}
                {fromCase("claim_number", claimNumber)}
              </label>
              <input id="bm-claim-number" type="text" className="input-field" value={claimNumber} onChange={(e) => setClaimNumber(e.target.value)} />
            </div>
            <div className="ds-field">
              <label className="input-label" htmlFor="bm-start-date">
                {tr("Date you sent (or will send) the first complaint")}
                {fromCase("complaint_sent_on", startDate)}
              </label>
              <input
                id="bm-start-date"
                type="date"
                className="input-field"
                value={startDate}
                onChange={(e) => setStartDate(e.target.value)}
                aria-describedby="bm-start-date-hint"
              />
              <p id="bm-start-date-hint" className="bn-fine">
                {tr("Your deadlines are counted from this date. Leave it empty and no deadlines are calculated.")}
              </p>
            </div>
          </div>
          <div className="ds-field">
            <label className="input-label" htmlFor="bm-reply-date">
              {tr("Date of the insurer's rejection letter")}
              {fromCase("letter_date", replyDate)}
            </label>
            <input
              id="bm-reply-date"
              type="date"
              className="input-field"
              value={replyDate}
              max={new Date().toISOString().split("T")[0]}
              onChange={(e) => setReplyDate(e.target.value)}
              aria-describedby="bm-reply-date-hint"
            />
            <p id="bm-reply-date-hint" className="bn-fine">
              {tr("The one-year limit for the Insurance Ombudsman counts from this date. If you leave it empty, the deadline shown may be later than your real one. Some rules also apply only from a certain date, so without it we may not be able to say whether you have a ground.")}
            </p>
          </div>
          <div className="ds-field">
            <label className="input-label" htmlFor="bm-reason">
              {t.denialReason}
              <span className="ds-required">{tr("required")}</span>
              {fromCase("stated_reason", denialReason)}
            </label>
            <textarea id="bm-reason" className="textarea-field" rows={3} value={denialReason} onChange={(e) => setDenialReason(e.target.value)} />
          </div>
        </fieldset>

        {!letterRead && clauseCited !== "no" && clauseText.trim() !== "" && (
          <PolicyClauseCheck key={caseId ?? ""} clause={clauseText} reason={denialReason} savedWithCase={Boolean(caseId)} onUse={setClauseText} />
        )}

        <div className="ds-form-actions">
          <button
            type="button"
            className="btn btn-primary"
            onClick={handleAnalyze}
            disabled={isLoading || !bimaNyayFormComplete}
          >
            {isLoading ? (
              <>
                <span className="spinner" aria-hidden="true" />
                {t.analyzing}
              </>
            ) : (
              t.analyzeBtn
            )}
          </button>
          {!bimaNyayFormComplete && (
            <span className="ds-hint">
              {missingCount === 1 ? tr("1 field still empty.") : tr("{count} fields still empty.", { count: missingCount })}</span>
          )}
        </div>
        {saveState === "saved" && (
          <p className="bn-fine" role="status">{tr("These details are saved with your case. You can see, change or remove them on the case page.")}</p>
        )}
        {saveState === "failed" && (
          <p className="bn-fine bm-fact-warn" role="status">{tr("These details could not be saved with your case. You may have to type them again next time.")}</p>
        )}
        {analyzeApi.error && !askedFrom && (
          <StatePanel kind="error" onRetry={handleAnalyze}>{tr("Could not check the denial: {error}", { error: analyzeApi.error })}</StatePanel>
        )}
      </section>

      {/* Also without a check on this visit: the insurer's reply usually comes days later. */}
      {((result && analyzedFacts) || appealFacts(saved)) && (
        <DisputePath
          key={`${caseId ?? ""}:${result ? JSON.stringify(analyzedFacts) : ""}`}
          saved={saved}
          checkedNow={result ? analyzedFacts : null}
          sentOn={startDate}
          onKeep={keepFromDispute}
          currentLang={currentLang}
          caseToken={caseToken}
        />
      )}

      <DeductionMatch caseId={caseId} caseToken={caseToken} deniedAmount={deniedAmount} knownPolicy={policyFromAnswers(rejectionFields(denialCategory, rejection))} />

      {questionsFrom && (
        <NextQuestion
          result={questionsFrom}
          form={typedNow}
          asked={asked}
          busy={analyzeApi.loading}
          error={result ? null : analyzeApi.error}
          canCheck={bimaNyayFormComplete}
          categoryLabels={rejectionTypeNames(t, tr)}
          today={localToday()}
          onAnswer={answerQuestion}
          onSkip={(key) => setAsked(afterSkip(asked, key))}
          onAsked={setAsked}
          onRetry={() => void runCheck(typedNow, lastAnswer)}
        />
      )}

      {/* Real Audit Results */}
      {result && (
        <div className="bm-results" aria-busy={analyzeApi.loading}>
          <NextStep timeline={timelineApi.data} currentLang={currentLang} />
          <DisputeSummary result={result} currentLang={currentLang} />
          <LazyModulePlan module="bimanyay" result={result} timeline={timelineApi.data?.timeline_events ?? []} caseId={caseId} />
          <ClinicalSection result={result} caseId={caseId} caseToken={caseToken} insurerName={insurerName} />
          <AppealDrafts result={result} currentLang={currentLang} />
          {/* Real Statutory SLA Tracker */}
          <SlaTimeline
            timeline={timelineApi.data}
            loading={timelineApi.loading}
            error={timelineApi.error}
            countedFrom={countedFrom}
            insurerName={insurerName}
            currentLang={currentLang}
          />
        </div>
      )}
    </div>
  );
};
