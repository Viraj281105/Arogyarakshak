"use client";

import React from "react";
import { changeAnswer, limitIsUnusable, questionsFor, type RejectionAnswers } from "../../../shared/api-client";
import { useT } from "../../../i18n/useT";
import { LIMIT_EXAMPLE, LIMIT_PROBLEM, REJECTION_QUESTION, rejectionOptions, rejectionTypeNames } from "../../../lib/rejectionWords";
import { useLanguage } from "../../../shell/ShellProvider";
import { translations } from "../../../translations";

/** Every type of rejection as options, for the forms and for correcting a saved one. */
export function RejectionTypeOptions() {
  const tr = useT();
  const [lang] = useLanguage();
  return <>{Object.entries(rejectionTypeNames(translations[lang].modules.bimanyay, tr)).map(([value, name]) => <option key={value} value={value}>{name}</option>)}</>;
}

interface Props {
  idPrefix: string;
  type: string;
  answers: RejectionAnswers;
  onChange: (answers: RejectionAnswers) => void;
}

/** The questions the rules for this type of rejection need. "Not sure" is always an answer; the limit can be left empty. */
export function RejectionQuestions({ idPrefix, type, answers, onChange }: Props) {
  const tr = useT();
  const questions = questionsFor(type, answers);
  if (questions.length === 0) return null;
  return (
    <div className="ds-grid">
      {questions.map((question) => {
        const id = `${idPrefix}-${question}`;
        const change = (value: string) => onChange(changeAnswer(answers, question, value));
        const unusable = question === "limitValue" && limitIsUnusable(answers);
        return (
          <div className="ds-field" key={question}>
            <label className="input-label" htmlFor={id}>{tr(REJECTION_QUESTION[question].ask)}</label>
            {question === "limitValue" ? (
              <input
                id={id}
                className="input-field"
                type="text"
                inputMode="decimal"
                placeholder={tr(LIMIT_EXAMPLE)}
                aria-invalid={unusable || undefined}
                aria-describedby={unusable ? `${id}-hint ${id}-problem` : `${id}-hint`}
                value={answers.limitValue === "unknown" ? "" : answers.limitValue}
                onChange={(e) => change(e.target.value)}
              />
            ) : (
              <select id={id} className="select-field" aria-describedby={`${id}-hint`} value={answers[question]} onChange={(e) => change(e.target.value)}>
                {rejectionOptions(question, tr).map(([value, name]) => <option key={value} value={value}>{name}</option>)}
              </select>
            )}
            {unusable && <p id={`${id}-problem`} className="ws-error" role="alert">{tr(LIMIT_PROBLEM)}</p>}
            <p id={`${id}-hint`} className="bn-fine">{tr(REJECTION_QUESTION[question].hint)}</p>
          </div>
        );
      })}
    </div>
  );
}
