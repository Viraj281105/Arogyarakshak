"use client";

import React, { useEffect, useRef, useState } from "react";
import { StatusBadge } from "../../ui/Badges";
import { useT } from "../../../i18n/useT";
import { letterNoteKey, type DenialLetterRead } from "../../../lib/denialLetter";
import {
  TYPED,
  actionRows,
  amountWarnings,
  letterCategory,
  letterRows,
  picksAnotherReason,
  chooseCandidate,
  collectFacts,
  collectPatch,
  confirmedCount,
  dateIsOverAYearOld,
  editRow,
  isReady,
  rowProblem,
  rowStatus,
  tickRow,
  type ConfirmedLetter,
  type RowState,
} from "../../../lib/confirmFacts";
import { REJECTION_QUESTION, rejectionAnswerText } from "../../../lib/rejectionWords";
import { acceptedAnswers, answerRows, answersPending, decide, limitInWords, shownAnswers, type AnswerRow, type ClaimFactInput } from "../../../shared/api-client";

/** Today as YYYY-MM-DD in the person's own calendar (not UTC), which is the day on their letter. */
export function localToday(): string {
  const d = new Date();
  const p = (n: number) => String(n).padStart(2, "0");
  return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())}`;
}

interface ConfirmFactsProps {
  result: DenialLetterRead;
  /** Names for the categories the form offers, in the person's language. */
  categoryLabels: Record<string, string>;
  /** Called once with the confirmed values only: for the form, and as facts to keep with the case. */
  onApply: (letter: ConfirmedLetter, facts: ClaimFactInput[]) => void;
  onCancel: () => void;
}

/** The "check what we read" screen (docs/design/denial-letter-confirm.md). Every proposed value sits beside the words
 *  it came from; nothing reaches the form until the person has ticked it, edited it or chosen it. */
export const ConfirmFacts: React.FC<ConfirmFactsProps> = ({ result, categoryLabels, onApply, onCancel }) => {
  const tr = useT();
  const today = localToday();
  const headingRef = useRef<HTMLHeadingElement>(null);
  const [rows, setRows] = useState<RowState[]>(() => letterRows(result));
  const category = letterCategory(result, rows);
  // The category the person agreed to or chose; null until they do. Never applied on its own.
  const [categoryChoice, setCategoryChoice] = useState<string | null>(null);

  useEffect(() => { headingRef.current?.focus(); }, []);

  // "None of these" reveals a text box: move focus into it once it exists, so a keyboard or screen-reader user lands there.
  const focusWhenShown = (id: string) => { setTimeout(() => document.getElementById(id)?.focus(), 0); };

  const update = (next: RowState) => {
    // The type was agreed for the reason picked before: a new reason needs a new answer.
    if (picksAnotherReason(rows, next)) setCategoryChoice(null);
    setRows((all) => all.map((r) => (r.spec.field === next.spec.field ? next : r)));
  };

  // Answers the letter seems to give to the questions of the agreed type (ADR-059): used only once the person says so.
  const [answers, setAnswers] = useState<AnswerRow[]>(() => answerRows(result.answers));
  const shown = shownAnswers(answers, categoryChoice);
  const waiting = answersPending(answers, categoryChoice);
  const ready = isReady(rows, today) && waiting === 0;
  const total = actionRows(rows).length + shown.length;
  const done = confirmedCount(rows, today) + shown.length - waiting;
  const warnings = amountWarnings(rows, today);

  const labels: Record<string, string> = {
    insurer_name: tr("Insurer"),
    policy_number: tr("Policy number"),
    claim_number: tr("Claim number (optional)"),
    letter_date: tr("Date of this letter"),
    claimed_amount: tr("Amount you claimed"),
    paid_amount: tr("Amount the insurer paid"),
    denied_amount: tr("Amount refused"),
    stated_reason: tr("The insurer's reason"),
    clause_cited: tr("Clause the insurer cites"),
  };

  const apply = () => {
    if (!ready) return;
    const { facts, ...accepted } = acceptedAnswers(answers, categoryChoice);
    onApply({ ...collectPatch(rows, today, categoryChoice), ...accepted }, [...collectFacts(rows, today, categoryChoice), ...facts]);
  };

  const renderAnswer = (row: AnswerRow) => {
    const ask = tr(row.question ? REJECTION_QUESTION[row.question].ask : "Does the insurer's letter allege fraud?");
    const said = row.question === "limitValue" ? limitInWords(answers, row.value) : rejectionAnswerText(row.value, tr);
    const choose = (accepted: boolean) => setAnswers((all) => all.map((a) => (a.key === row.key ? decide(a, accepted) : a)));
    return (
      <fieldset key={row.key} className={`bm-fact is-${row.accepted === null ? "needs_action" : "done"}`}>
        <legend>{ask}</legend>
        <div className="bm-fact-head">
          {row.accepted === null ? <StatusBadge tone="warning">{tr("Needs your check")}</StatusBadge> : <StatusBadge tone="success">{tr("Checked")}</StatusBadge>}
        </div>
        <p>{tr("Your letter seems to say:")} <strong>{said}</strong></p>
        <blockquote className="bm-fact-quote"><span className="bm-fact-quote-label">{tr("From your letter:")}</span> {row.quote}</blockquote>
        <div role="radiogroup" aria-label={ask} className="bm-fact-choices">
          {([[true, tr("Yes, that is right")], [false, tr("No, I will answer it myself")]] as const).map(([value, label]) => (
            <label key={label} className="bm-fact-choice">
              <input type="radio" name={`bm-answer-${row.key}`} checked={row.accepted === value} onChange={() => choose(value)} />
              <span>{label}</span>
            </label>
          ))}
        </div>
      </fieldset>
    );
  };

  const renderRow = (row: RowState) => {
    const f = row.spec.field;
    const id = `bm-fact-${f}`;
    const status = rowStatus(row, today);
    const problem = rowProblem(row, today);
    const isDate = row.spec.kind === "date";
    const stateText = row.fact.state === "found" ? tr("Found in your letter") : row.fact.state === "unclear" ? (f !== "stated_reason" ? tr("The letter shows more than one") : status !== "done" ? tr("Pick the reason") : row.choice === TYPED ? tr("Not found") : tr("Found in your letter")) : tr("Not found");
    const input =
      row.spec.kind === "long" ? (
        <textarea id={id} className="textarea-field" rows={3} value={row.value} onChange={(e) => update(editRow(row, e.target.value))} aria-describedby={problem ? `${id}-problem` : undefined} />
      ) : (
        <input
          id={id}
          className="input-field"
          type={isDate ? "date" : "text"}
          inputMode={row.spec.kind === "amount" ? "decimal" : undefined}
          max={isDate ? today : undefined}
          value={row.value}
          onChange={(e) => update(editRow(row, e.target.value))}
          aria-describedby={problem ? `${id}-problem` : undefined}
        />
      );

    return (
      <fieldset key={f} className={`bm-fact is-${status}`}>
        <legend>{labels[f]}</legend>
        <div className="bm-fact-head">
          <StatusBadge tone={row.fact.state === "found" || (f === "stated_reason" && status === "done" && row.fact.state === "unclear" && row.choice !== TYPED) ? "success" : row.fact.state === "unclear" ? "warning" : "neutral"}>{stateText}</StatusBadge>
          {status === "needs_action" && <StatusBadge tone="warning">{tr("Needs your check")}</StatusBadge>}
          {status === "problem" && <StatusBadge tone="danger">{tr("Cannot be used as it is")}</StatusBadge>}
          {status === "done" && row.fact.state !== "not_found" && <StatusBadge tone="success">{tr("Confirmed")}</StatusBadge>}
          {row.fact.source === "model" && <StatusBadge tone="info">{tr("Suggested by an AI model. Check this one carefully.")}</StatusBadge>}
        </div>

        {row.fact.state === "unclear" && (
          <div role="radiogroup" aria-label={labels[f]} className="bm-fact-choices">
            {f === "stated_reason" && <p>{tr("Pick the sentence that says why they refused or cut the claim. If several do, pick the main one.")}</p>}
            {(row.fact.candidates ?? []).map((c) => (
              <label key={c} className="bm-fact-choice">
                <input type="radio" name={id} checked={row.choice === c} onChange={() => update(chooseCandidate(row, c))} />
                <span>{c}</span>
              </label>
            ))}
            <label className="bm-fact-choice">
              <input type="radio" name={id} checked={row.choice === TYPED} onChange={() => { update(chooseCandidate(row, TYPED)); focusWhenShown(id); }} />
              <span>{tr("None of these, I will type it")}</span>
            </label>
            {row.choice === TYPED && (
              <div className="ds-field">
                <label className="input-label" htmlFor={id}>{labels[f]}</label>
                {input}
              </div>
            )}
          </div>
        )}

        {row.fact.state === "not_found" && (
          <div className="ds-field">
            <label className="input-label" htmlFor={id}>
              {tr("We could not find this in your letter.")} {row.spec.optional ? tr("You can leave it empty.") : tr("Type it here or in the form below.")}
            </label>
            {input}
          </div>
        )}

        {row.fact.state === "found" && (
          <>
            <div className="ds-field">
              <label className="input-label" htmlFor={id}>{labels[f]}</label>
              {input}
            </div>
            {row.fact.quote && (
              <blockquote className="bm-fact-quote">
                <span className="bm-fact-quote-label">{tr("From your letter:")}</span> {row.fact.quote}
              </blockquote>
            )}
            <label className="bm-fact-tick">
              <input type="checkbox" checked={row.confirmed} onChange={(e) => update(tickRow(row, e.target.checked))} />
              <span>{isDate ? tr("I checked this date against my letter") : tr("This is correct")}</span>
            </label>
          </>
        )}

        {isDate && row.fact.state !== "not_found" && <p className="bn-fine bm-fact-warn">{tr("This date sets your deadlines. Check it twice.")}</p>}
        {isDate && row.value && !problem && dateIsOverAYearOld(row.value, today) && (
          <p className="bn-fine bm-fact-warn">{tr("This letter is more than a year old. The Ombudsman's one-year limit may have passed.")}</p>
        )}
        {problem && <p id={`${id}-problem`} className="bn-fine bm-fact-problem" role="alert">{tr(problem)}</p>}
      </fieldset>
    );
  };

  const reasonRow = rows.find((r) => r.spec.field === "stated_reason");
  const reasonQuote = reasonRow?.fact.state === "found" ? reasonRow.fact.quote : reasonRow?.choice !== TYPED ? reasonRow?.choice : null;

  return (
    <section className="bm-group bm-confirm" aria-labelledby="bm-confirm-title">
      <h4 id="bm-confirm-title" ref={headingRef} tabIndex={-1} className="bm-letter-title">{tr("Check what we read from your letter")}</h4>
      <p className="bn-fine">
        {tr("We read this from your letter. Check each one against the letter, and correct anything that is wrong. Nothing is used in your appeal until you confirm it.")}
      </p>
      {letterNoteKey(result) && <p className="bn-fine bm-fact-warn">{tr(letterNoteKey(result)!)}</p>}
      <p className="bn-fine" aria-live="polite">{tr("{done} of {total} confirmed", { done, total })}</p>

      {rows.map(renderRow)}

      {warnings.length > 0 && (
        <div className="bm-fact-warn" role="status">
          {warnings.map((w) => <p key={w} className="bn-fine">{tr(w)} {tr("Check them against your letter.")}</p>)}
        </div>
      )}

      <fieldset className="bm-fact">
        <legend>{tr("Type of denial")}</legend>
        {category.kind === "waiting" && <p>{tr("Pick the insurer's reason above first. We will then suggest the type.")}</p>}
        {category.kind === "suggested" && (
          <>
            <p>{tr("We think this is:")} <strong>{categoryLabels[category.category] ?? category.category}</strong></p>
            {reasonQuote && <blockquote className="bm-fact-quote"><span className="bm-fact-quote-label">{tr("Because your letter says:")}</span> {reasonQuote}</blockquote>}
            <label className="bm-fact-tick">
              <input type="checkbox" checked={categoryChoice === category.category} onChange={(e) => setCategoryChoice(e.target.checked ? category.category : null)} />
              <span>{tr("I agree")}</span>
            </label>
          </>
        )}
        {category.kind === "unclear" && category.candidates.length > 0 && (
          <div role="radiogroup" aria-label={tr("Type of denial")} className="bm-fact-choices">
            <p>{tr("The letter points to more than one type. Pick the one that fits, or leave it and choose in the form.")}</p>
            {category.candidates.map((c) => (
              <label key={c} className="bm-fact-choice">
                <input type="radio" name="bm-fact-category" checked={categoryChoice === c} onChange={() => setCategoryChoice(c)} />
                <span>{categoryLabels[c] ?? c}</span>
              </label>
            ))}
          </div>
        )}
        {category.kind === "unavailable" && (
          <p>{tr("Your letter's reason looks like a policy exclusion. Check that against the letter, then choose “Policy exclusion” or “Another reason (not listed)” in the form.")}</p>
        )}
        {(category.kind === "none" || (category.kind === "unclear" && category.candidates.length === 0)) && (
          <p>
            {tr("We could not tell the type of denial from the reason.")}
            {category.kind === "none" && category.unsupported ? ` ${tr("Your insurer's reason is a type these rules do not check yet. Choose “Another reason (not listed)” in the form.")}` : ` ${tr("Choose it in the form.")}`}
          </p>
        )}
      </fieldset>

      {shown.map(renderAnswer)}

      <div className="ds-form-actions">
        <button type="button" className="btn btn-primary" aria-disabled={!ready} aria-describedby={ready ? undefined : "bm-confirm-hint"} onClick={apply}>
          {tr("Use these in my appeal")}
        </button>
        <button type="button" className="btn btn-ghost" onClick={onCancel}>{tr("Not now")}</button>
        {!ready && <span id="bm-confirm-hint" className="ds-hint" aria-live="polite">{tr("Confirm the rows marked “Needs your check” to continue.")}</span>}
      </div>
    </section>
  );
};
