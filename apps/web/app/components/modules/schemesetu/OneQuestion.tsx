"use client";

import React, { useState } from "react";
import { useT } from "../../../i18n/useT";
import type { QuestionKey } from "./household";
import { STATES } from "./states";
import { QUESTIONS } from "./words";

interface Props {
  question: QuestionKey;
  knownState: string;
  busy: boolean;
  onAnswer: (value: string) => void;
  onSkip: () => void;
}

/** One question with "I don't know" always beside the answers. Give it `key={question}`, so a chosen state does not stay. */
export function OneQuestion({ question, knownState, busy, onAnswer, onSkip }: Props) {
  const tr = useT();
  const [chosen, setState] = useState("");
  const state = chosen || knownState;
  const { ask, hint } = QUESTIONS[question];

  return (
    <div className="ds-field">
      <p className="input-label ss-question" id="ss-question">{tr(ask)}{question === "location_state" && knownState && state === knownState && <span className="ds-optional">{tr("from your case")}</span>}</p>
      <p className="bn-fine" id="ss-question-hint">{tr(hint)}</p>
      <div className="ds-form-actions" role="group" aria-labelledby="ss-question" aria-describedby="ss-question-hint">
        {question === "location_state" ? (
          <>
            <select className="select-field ss-question-state" aria-labelledby="ss-question" value={state} onChange={(e) => setState(e.target.value)}>
              <option value="" disabled>{tr("Choose your state or union territory")}</option>
              {STATES.map((s) => <option key={s} value={s}>{tr(s)}</option>)}
            </select>
            <button type="button" className="btn btn-primary" disabled={busy || !state} onClick={() => onAnswer(state)}>{tr("Next")}</button>
          </>
        ) : (
          <>
            <button type="button" className="btn btn-secondary" disabled={busy} onClick={() => onAnswer("yes")}>{tr("Yes")}</button>
            <button type="button" className="btn btn-secondary" disabled={busy} onClick={() => onAnswer("no")}>{tr("No")}</button>
          </>
        )}
        <button type="button" className="btn btn-secondary" disabled={busy} onClick={onSkip}>{tr("I don't know")}</button>
      </div>
    </div>
  );
}
