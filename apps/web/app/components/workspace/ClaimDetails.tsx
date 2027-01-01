"use client";

import React, { useEffect, useId, useState } from "react";
import { LOCALE, msg } from "../../i18n/format";
import { useT } from "../../i18n/useT";
import { loadClaimFacts, removeClaimFact, saveClaimFacts } from "../../lib/claimFactsApi";
import { hospitalAnswerText } from "../../lib/hospitalAnswers";
import { rejectionAnswerText, rejectionOptions, rejectionTypeNames } from "../../lib/rejectionWords";
import { rejectionQuestionOf, type ClaimFact, type FactKey, type HospitalForm } from "../../shared/api-client";
import { useLanguage } from "../../shell/ShellProvider";
import { translations } from "../../translations";
import { HospitalOptions } from "../modules/billnyay/HospitalDetails";
import { STATES } from "../modules/schemesetu/states";
import { ConfirmationDialog } from "../ui/Overlays";
import { ErrorState, LoadingState } from "../ui/States";

const LABEL: Record<FactKey, string> = {
  insurer_name: msg("Insurer"),
  policy_number: msg("Policy number"),
  claim_number: msg("Claim number"),
  letter_date: msg("Date of the insurer's rejection letter"),
  claimed_amount: msg("Amount you claimed"),
  paid_amount: msg("Amount the insurer paid"),
  denied_amount: msg("Amount refused"),
  stated_reason: msg("The insurer's reason"),
  clause_cited: msg("Clause the insurer cites"),
  denial_category: msg("Type of denial"),
  diagnosis: msg("Diagnosis"),
  hospital_name: msg("Hospital"),
  sum_insured: msg("Sum insured"),
  policy_age_years: msg("Years the policy has been held"),
  hospital_city: msg("City of the hospital"),
  hospital_accreditation: msg("Type of hospital"),
  ward_type: msg("Ward"),
  waiting_period_kind: msg("Waiting period the letter means"),
  treatment_after_accident: msg("Treatment after an accident"),
  condition_declared: msg("Disease written on the form when the policy was bought"),
  missing_papers_from_hospital: msg("Missing papers are kept by the hospital"),
  policy_limit_kind: msg("Kind of limit in the policy"),
  policy_limit_value: msg("Limit in the policy (rupees for a sub-limit, percent for a co-payment)"),
  limit_is_only_reason: msg("The limit is the only reason for the deduction"),
  repayment_claim_sent: msg("Claim for repayment sent"),
  admission_date: msg("Admitted on"),
  discharge_date: msg("Discharged on"),
  policy_start: msg("Policy starts on"),
  policy_end: msg("Policy ends on"),
  complaint_sent_on: msg("Complaint sent to the insurer on"),
  home_state: msg("State you live in"),
};
const DATES: ReadonlySet<FactKey> = new Set<FactKey>(["letter_date", "admission_date", "discharge_date", "policy_start", "policy_end", "complaint_sent_on"]);
const FROM_PAPER: Record<ClaimFact["source"], string> = {
  typed: msg("Entered by you on {date}"),
  insurer_letter: msg("From the insurer's letter, confirmed by you on {date}"),
  policy_schedule: msg("From your policy schedule, confirmed by you on {date}"),
  discharge_summary: msg("From the discharge summary, confirmed by you on {date}"),
};
const HOSPITAL_FIELD: Partial<Record<FactKey, keyof HospitalForm>> = { hospital_city: "city", hospital_accreditation: "accreditation", ward_type: "ward" };
const AMOUNTS: ReadonlySet<FactKey> = new Set<FactKey>(["claimed_amount", "paid_amount", "denied_amount", "sum_insured"]);

/** The facts the person confirmed for this case (ADR-041): they can see, correct and remove every one. */
export function ClaimDetails({ caseId }: { caseId: string }) {
  const tr = useT();
  const [facts, setFacts] = useState<ClaimFact[] | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [tick, setTick] = useState(0);

  useEffect(() => {
    let cancelled = false;
    loadClaimFacts(caseId)
      .then((list) => {
        if (cancelled) return;
        setFacts(list);
        setError(null);
      })
      .catch((err: unknown) => !cancelled && setError(err instanceof Error ? err.message : String(err)));
    return () => {
      cancelled = true;
    };
  }, [caseId, tick]);

  return (
    <section className="ws-section" aria-labelledby="ws-claim-title">
      <h2 id="ws-claim-title" className="ws-section-title">{tr("Your claim details")}</h2>
      <p className="ws-section-lede">
        {tr("What you confirmed or typed for this claim. It fills in the forms so you do not type it twice. It is deleted with the case: when you delete it, or 90 days after you started it. The patient's name is not in this list.")}
      </p>
      {error ? (
        <ErrorState
          title={tr("Your claim details could not be loaded")}
          action={<button type="button" className="btn btn-secondary btn-compact" onClick={() => setTick((n) => n + 1)}>{tr("Try again")}</button>}
        >
          <p>{error}</p>
        </ErrorState>
      ) : facts === null ? (
        <LoadingState label={tr("Loading your claim details…")} minHeight="4rem" />
      ) : facts.length === 0 ? (
        <p className="ws-muted">{tr("Nothing saved yet. Details are saved when you confirm them from a letter or another paper, check a denial, fill in the pre-authorisation form or answer the questions about the hospital.")}</p>
      ) : (
        <ul className="ws-actions">
          {facts.map((fact) => (
            <FactRow key={fact.key} caseId={caseId} fact={fact} onChanged={setFacts} onRemoved={() => setFacts((all) => all?.filter((f) => f.key !== fact.key) ?? null)} />
          ))}
        </ul>
      )}
    </section>
  );
}

function FactRow({ caseId, fact, onChanged, onRemoved }: { caseId: string; fact: ClaimFact; onChanged: (facts: ClaimFact[]) => void; onRemoved: () => void }) {
  const tr = useT();
  const [lang] = useLanguage();
  const id = useId();
  const [draft, setDraft] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [confirm, setConfirm] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const t = translations[lang].modules.bimanyay;
  const types: Record<string, string> = rejectionTypeNames(t, tr);
  const question = rejectionQuestionOf(fact.key);
  const hospitalField = HOSPITAL_FIELD[fact.key];
  const day = (iso: string) => new Date(iso).toLocaleDateString(LOCALE[lang], { day: "numeric", month: "short", year: "numeric" });
  const shown = (value: string) => {
    if (fact.key === "denial_category") return types[value] ?? value;
    if (hospitalField) return hospitalAnswerText(value, tr);
    if (question) return rejectionAnswerText(value, tr);
    if (fact.key === "home_state") return tr(value);
    if (AMOUNTS.has(fact.key)) return `₹${Number(value).toLocaleString("en-IN")}`;
    // A date on a paper is a calendar day: midday keeps it the same day in every time zone.
    return DATES.has(fact.key) ? day(`${value}T12:00:00`) : value;
  };
  const label = tr(LABEL[fact.key]);

  const run = async (work: () => Promise<void>) => {
    setBusy(true);
    setError(null);
    try {
      await work();
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    } finally {
      setBusy(false);
    }
  };
  const save = (e: React.FormEvent) => {
    e.preventDefault();
    const value = draft?.trim();
    if (!value) return;
    void run(async () => {
      onChanged(await saveClaimFacts(caseId, [{ key: fact.key, value, source: "typed" }]));
      setDraft(null);
    });
  };
  const remove = () => {
    setConfirm(false);
    void run(async () => {
      await removeClaimFact(caseId, fact.key);
      onRemoved();
    });
  };

  const control = { id, value: draft ?? "", autoFocus: true };
  return (
    <li className="ws-action">
      <div className="ws-action-main">
        {draft === null ? (
          <>
            <p className="ws-muted">{label}</p>
            <p className="ws-action-title">{shown(fact.value)}</p>
            <p className="ws-muted">
              {tr(FROM_PAPER[fact.source], { date: day(fact.confirmed_at) })}
            </p>
            {fact.quote && <blockquote className="bm-fact-quote">{fact.quote}</blockquote>}
            {fact.earlier.length > 0 && (
              <details>
                <summary>{tr("Earlier values ({count})", { count: fact.earlier.length })}</summary>
                <ul>
                  {fact.earlier.map((e) => (
                    <li key={e.replaced_at}>{tr("{value}, until {date}", { value: shown(e.value), date: day(e.replaced_at) })}</li>
                  ))}
                </ul>
              </details>
            )}
          </>
        ) : (
          <form onSubmit={save}>
            <label className="input-label" htmlFor={id}>{label}</label>
            {fact.key === "denial_category" ? (
              <select {...control} className="select-field" onChange={(e) => setDraft(e.target.value)}>
                {Object.entries(types).map(([value, name]) => <option key={value} value={value}>{name}</option>)}
              </select>
            ) : question && question !== "limitValue" ? (
              <select {...control} className="select-field" onChange={(e) => setDraft(e.target.value)}>
                {rejectionOptions(question, tr).slice(1).map(([value, name]) => <option key={value} value={value.toUpperCase()}>{name}</option>)}
              </select>
            ) : hospitalField ? (
              <select {...control} className="select-field" onChange={(e) => setDraft(e.target.value)}>
                <HospitalOptions field={hospitalField} />
              </select>
            ) : fact.key === "home_state" ? (
              <select {...control} className="select-field" onChange={(e) => setDraft(e.target.value)}>
                {STATES.map((state) => <option key={state} value={state}>{tr(state)}</option>)}
              </select>
            ) : fact.key === "stated_reason" ? (
              <textarea {...control} className="textarea-field" rows={3} onChange={(e) => setDraft(e.target.value)} />
            ) : (
              <input
                {...control}
                className="input-field"
                type={DATES.has(fact.key) ? "date" : "text"}
                inputMode={AMOUNTS.has(fact.key) || fact.key === "policy_age_years" || question ? "decimal" : undefined}
                onChange={(e) => setDraft(e.target.value)}
              />
            )}
            <div className="ds-form-actions">
              <button type="submit" className="btn btn-primary btn-compact" disabled={busy || !draft.trim()}>{busy ? tr("Saving…") : tr("Save")}</button>
              <button type="button" className="btn btn-ghost btn-compact" onClick={() => { setDraft(null); setError(null); }}>{tr("Cancel")}</button>
            </div>
          </form>
        )}
        {error && <p className="ws-error" role="alert">{error}</p>}
      </div>
      {draft === null && (
        <>
          <button type="button" className="btn btn-secondary btn-compact" disabled={busy} aria-label={tr("Change: {name}", { name: label })} onClick={() => setDraft(fact.value)}>{tr("Change")}</button>
          <button type="button" className="btn btn-ghost btn-compact" disabled={busy} aria-label={tr("Remove: {name}", { name: label })} onClick={() => setConfirm(true)}>{tr("Remove")}</button>
        </>
      )}
      <ConfirmationDialog
        open={confirm}
        onCancel={() => setConfirm(false)}
        onConfirm={remove}
        title={tr("Remove this detail?")}
        consequence={tr("“{name}” and its earlier values are erased from this case. This cannot be undone. Letters you already drafted do not change.", { name: label })}
        confirmLabel={tr("Remove")}
        cancelLabel={tr("Cancel")}
        destructive
      />
    </li>
  );
}
