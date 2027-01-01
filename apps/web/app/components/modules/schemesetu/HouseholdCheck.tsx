"use client";

import React, { useEffect, useRef, useState } from "react";
import { createPortal } from "react-dom";
import { useApi } from "../../../hooks/useApi";
import { LOCALE } from "../../../i18n/format";
import { useT } from "../../../i18n/useT";
import type { Language } from "../../../translations";
import { StatePanel } from "../../clinical/StatePanel";
import { DeskSheet } from "./DeskSheet";
import { DeskVisit } from "./DeskVisit";
import { answerWords, checkBody, isKnown, nextQuestion, QUESTION_ORDER, sameAnswers, unknownOf, withAnswer, type Household, type HouseholdCheckResult, type QuestionKey } from "./household";
import { OneQuestion } from "./OneQuestion";
import { SchemeAnswers } from "./SchemeAnswers";
import { QUESTIONS } from "./words";
import "./schemesetu.css";

interface Props {
  currentLang: Language;
  household: Household;
  onAnswer: (key: QuestionKey, value: string) => void;
  /** The state saved with the case. It is chosen for the person, who still says yes to it. */
  knownState: string;
  /** Called when the first check runs. */
  onStart: () => void;
}

/** A few questions, one at a time, and one clear answer for each scheme (ADR-068). The server says which questions can still
 *  change a result. Only the state is kept, with the case (ADR-084). */
export function HouseholdCheck({ currentLang, household, onAnswer, knownState, onStart }: Props) {
  const tr = useT();
  const api = useApi<HouseholdCheckResult>();
  // Kept beside the request state, so the last answer stays on screen while the next one is worked out.
  const [checked, setChecked] = useState<{ household: Household; result: HouseholdCheckResult; on: Date } | null>(null);
  const [skipped, setSkipped] = useState<readonly QuestionKey[]>([]);
  // An answer the person wants to change is asked again first, and kept until there is a new one.
  const [changing, setChanging] = useState<QuestionKey | null>(null);
  const [steps, setSteps] = useState(0);
  const heading = useRef<HTMLHeadingElement>(null);
  const day = (date: Date) => new Intl.DateTimeFormat(LOCALE[currentLang], { day: "numeric", month: "long", year: "numeric" }).format(date);

  const run = async (next: Household) => {
    onStart();
    const result = await api.execute("/api/v1/schemesetu/household-check", { body: checkBody(next) });
    if (result) setChecked({ household: next, result, on: new Date() });
  };

  const answer = (key: QuestionKey, value: string) => {
    onAnswer(key, value);
    setChanging(null);
    setSkipped(value === unknownOf(key) ? [...skipped, key] : skipped.filter((k) => k !== key));
    setSteps(steps + 1);
    void run(withAnswer(household, key, value));
  };

  // After an answer the next question replaces this one: take the keyboard and the screen reader along.
  useEffect(() => {
    if (steps > 0 && !api.loading) heading.current?.focus();
  }, [steps, api.loading]);

  // The form below shares these answers. A result for other answers is not shown as if it were current.
  const current = checked && sameAnswers(checked.household, household) ? checked : null;
  const outdated = checked !== null && current === null && !api.loading && !api.error;
  const next = nextQuestion((current ?? checked)?.result.open_questions, household, skipped);
  const question = outdated || api.error ? null : changing ?? next;
  const unsure = current?.result.open_questions.some((key) => skipped.includes(key)) ?? false;
  const given = QUESTION_ORDER.filter((key) => isKnown(household, key));

  return (
    <section className="ss-household" aria-labelledby="ss-household-title" aria-busy={api.loading}>
      <div className="case-panel bn-card">
        <h3 id="ss-household-title" ref={heading} tabIndex={-1}>
          {question || !current ? tr("Do we qualify? A few questions") : unsure ? tr("Some facts are still open") : tr("No other answer here can change the result")}
        </h3>
        {steps === 0 && <p className="bn-fine">{tr("At most six questions. “I don't know” is always fine and never counts against you. This check asks for no name and no card number. If a case is open, your state is kept with it; nothing else is stored.")}</p>}
        {question && <OneQuestion key={question} question={question} knownState={knownState} busy={api.loading} onAnswer={(value) => answer(question, value)} onSkip={() => answer(question, unknownOf(question))} />}
        {api.loading && <p className="bn-fine" role="status">{tr("Checking your answer…")}</p>}
        {api.error && <StatePanel kind="error" onRetry={() => void run(household)}>{tr("Could not check. Your answers are kept. {error}", { error: api.error })}</StatePanel>}
        {outdated && (
          <div className="ds-form-actions">
            <p>{tr("You changed an answer in the form below.")}</p>
            <button type="button" className="btn btn-primary" onClick={() => void run(household)}>{tr("Check again")}</button>
          </div>
        )}
        {!question && unsure && (
          <button type="button" className="btn btn-secondary btn-compact" onClick={() => { setSkipped([]); setSteps(steps + 1); }}>{tr("Ask me again what I did not know")}</button>
        )}
        {given.length > 0 && (
          <ul className="ss-given" aria-label={tr("Your answers so far")}>
            {given.map((key) => (
              <li key={key}>
                <span>{tr(QUESTIONS[key].short)}: <strong>{answerWords(household, key, tr)}</strong></span>
                <button type="button" className="btn btn-secondary btn-compact" disabled={api.loading} aria-label={tr("Change the answer: {question}", { question: tr(QUESTIONS[key].short) })} onClick={() => { setChanging(key); setSteps(steps + 1); }}>{tr("Change")}</button>
              </li>
            ))}
          </ul>
        )}
      </div>

      {current && (
        <>
          <h3 className="bn-lines-head">{next ? tr("The answer so far") : tr("The answer")}</h3>
          <SchemeAnswers schemes={current.result.schemes} />
          <p className="bn-notice is-warning">{tr("This rests on what you told us and on official sources, the oldest of them read on {date}. Only the scheme's own desk can confirm it.", { date: day(new Date(`${current.result.rules_read_on}T00:00`)) })}</p>
          <DeskVisit check={current.result} />
          <div className="ds-form-actions">
            <button type="button" className="btn btn-primary" onClick={() => window.print()}>{tr("Print a page for the help desk")}</button>
            <span className="ds-hint">{tr("Large letters, no names and no card numbers.")}</span>
          </div>
          {createPortal(
            <div className="ss-print-only" lang={currentLang}>
              <DeskSheet household={current.household} check={current.result} date={day(current.on)} rulesReadOn={day(new Date(`${current.result.rules_read_on}T00:00`))} tr={tr} />
            </div>,
            document.body,
          )}
        </>
      )}
    </section>
  );
}
