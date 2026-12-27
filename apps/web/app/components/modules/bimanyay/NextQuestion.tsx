"use client";

import React, { useEffect, useRef, useState } from "react";
import { useT } from "../../../i18n/useT";
import { answerChoices, ANSWER_PROBLEM, LIMIT_EXAMPLE, questionWords } from "../../../lib/rejectionWords";
import {
  answerProblem, askSkippedAgain, currentQuestion, questionInput, stillUnsure,
  type AnswerProblem, type Asked, type AskedFacts, type OpenQuestion, type QuestionKey,
} from "../../../shared/api-client";
import { StatePanel } from "../../clinical/StatePanel";
import type { DisputeAuditResult } from "./types";

interface Props {
  result: DisputeAuditResult;
  form: AskedFacts;
  asked: Asked;
  busy: boolean;
  /** Why checking again failed, or null. */
  error: string | null;
  /** False while a required field of the form is empty: the check cannot run again. */
  canCheck: boolean;
  categoryLabels: Record<string, string>;
  /** The person's own day, YYYY-MM-DD. */
  today: string;
  onAnswer: (key: QuestionKey, value: string) => void;
  onSkip: (key: QuestionKey) => void;
  onAsked: (asked: Asked) => void;
  onRetry: () => void;
}

/** Asks for one missing fact at a time, only while an answer can still change the result (ADR-060). It never says which
 *  answer would help: the answers go into a letter, so they must be true, not useful. */
export function NextQuestion({ result, form, asked, busy, error, canCheck, categoryLabels, today, onAnswer, onSkip, onAsked, onRetry }: Props) {
  const tr = useT();
  const heading = useRef<HTMLHeadingElement>(null);
  // After a failed check the questions belong to an older result: the one thing to do is to try again.
  const question = error ? null : currentQuestion(result.open_questions, asked);
  const unsure = stillUnsure(result.open_questions, asked);
  const steps = asked.answered.length + asked.skipped.length;

  // After an answer or a skip the next question replaces this one: take the keyboard and the screen reader along.
  useEffect(() => {
    if (steps > 0 && !busy) heading.current?.focus();
  }, [steps, busy, question?.key]);

  if (!question && result.outcome !== "NEEDS_MORE_INFORMATION" && steps === 0) return null;

  return (
    <section className="case-panel bn-card" aria-labelledby="bm-next-question" aria-busy={busy}>
      <div className="case-panel-head">
        <h3 id="bm-next-question" ref={heading} tabIndex={-1}>
          {question || error || unsure ? tr("One fact at a time") : tr("Nothing more to answer here")}
        </h3>
      </div>
      {error && <StatePanel kind="error" onRetry={onRetry}>{tr("Could not check again. Your answer is kept in the form. {error}", { error })}</StatePanel>}
      {busy && <p className="bn-fine" role="status">{tr("Checking again…")}</p>}
      {!busy && !error && asked.answered.length > 0 && <p className="bn-fine" role="status">{tr("Checked again with your answer.")}</p>}

      {question && (
        <Question key={question.key} {...{ question, form, today, categoryLabels, onAnswer, onSkip }} disabled={busy || !canCheck} />
      )}
      {!question && !error && (
        <>
          <p>{unsure ? tr("The facts you were not sure about could still change this result. Try to find them out, then answer them.") : tr("No other answer here can change this result.")}</p>
          {result.outcome === "NEEDS_MORE_INFORMATION" && result.information_needed.length > 0 && (
            <>
              <h4 className="bm-subhead">{tr("Find this out next")}</h4>
              <p>{result.information_needed[0]}</p>
            </>
          )}
        </>
      )}
      {!canCheck && <p className="bn-fine bm-fact-warn">{tr("A required field of the form is empty. Fill it in to check again.")}</p>}
      {!question && !error && unsure && (
        <button type="button" className="btn btn-secondary btn-compact" disabled={busy} onClick={() => onAsked(askSkippedAgain(asked))}>
          {tr("Ask me again what I was not sure about")}
        </button>
      )}
    </section>
  );
}

function Question({ question, form, today, categoryLabels, disabled, onAnswer, onSkip }: Pick<Props, "form" | "today" | "categoryLabels" | "onAnswer" | "onSkip"> & { question: OpenQuestion; disabled: boolean }) {
  const tr = useT();
  const [value, setValue] = useState("");
  const [problem, setProblem] = useState<AnswerProblem | null>(null);
  const { ask, hint } = questionWords(question.key);
  const input = questionInput(question.key);

  const use = () => {
    const wrong = answerProblem(form, question.key, value, today);
    setProblem(wrong);
    if (!wrong) onAnswer(question.key, value);
  };

  return (
    <div className="ds-field">
      <p className="input-label" id="bm-question">{tr(ask)}</p>
      <p className="bn-fine" id="bm-question-hint">{tr(hint)}</p>
      <div className="ds-form-actions" role="group" aria-labelledby="bm-question" aria-describedby="bm-question-hint">
        {input === "choice" ? (
          answerChoices(question, categoryLabels, tr).map(([choice, name]) => (
            <button key={choice} type="button" className="btn btn-secondary" disabled={disabled} onClick={() => onAnswer(question.key, choice)}>{name}</button>
          ))
        ) : (
          <>
            <input
              className="input-field"
              type={input === "date" ? "date" : "text"}
              inputMode={input === "number" ? "decimal" : undefined}
              max={input === "date" ? today : undefined}
              placeholder={question.key === "policy_limit_value" ? tr(LIMIT_EXAMPLE) : undefined}
              aria-labelledby="bm-question"
              aria-describedby={problem ? "bm-question-hint bm-question-problem" : "bm-question-hint"}
              aria-invalid={problem !== null || undefined}
              value={value}
              onChange={(e) => setValue(e.target.value)}
            />
            <button type="button" className="btn btn-primary" disabled={disabled} onClick={use}>{tr("Use this answer")}</button>
          </>
        )}
        <button type="button" className="btn btn-secondary" disabled={disabled} onClick={() => onSkip(question.key)}>{tr("I am not sure")}</button>
      </div>
      {problem && <p id="bm-question-problem" className="ws-error" role="alert">{tr(ANSWER_PROBLEM[problem])}</p>}
      <p className="bn-fine">{tr("Your answer is added to the form above and the check runs again. It may be used in your letters, so answer only what you know.")}</p>
    </div>
  );
}
