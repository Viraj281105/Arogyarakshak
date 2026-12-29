"use client";

import React from "react";
import { useT } from "../../../i18n/useT";
import type { SchemeAnswer } from "./household";
import { SourceLink } from "./SourceLink";
import { BECAUSE, OUTCOME, SCHEME, STEP, WARNING } from "./words";

/** One card for each scheme: the answer, why, and for an open one the single step that can decide it. */
export function SchemeAnswers({ schemes }: { schemes: SchemeAnswer[] }) {
  const tr = useT();
  return (
    <div className="ss-answers">
      {schemes.map((s) => {
        const { label, tone, badge } = OUTCOME[s.outcome];
        return (
          <article key={s.key} className={`case-panel bn-card ss-scheme ${tone}`}>
            <div className="case-panel-head">
              <h4 className="ss-scheme-name">{tr(SCHEME[s.key])}</h4>
              <span className={`badge ${badge}`}>{tr(label)}</span>
            </div>
            <p>{tr(BECAUSE[s.because])}</p>
            {s.warning && <p className="bn-notice is-warning">{tr(WARNING[s.warning])}</p>}
            {s.step && (
              <p className="ss-step">
                <strong>{tr("Do this next:")}</strong> {tr(STEP[s.step])}
                {s.step_link && <> <SourceLink source={s.step_link} /></>}
              </p>
            )}
            <p className="bn-fine">{tr("Source:")} {s.sources.map((source, i) => <React.Fragment key={`${source.url} ${source.pages ?? ""}`}>{i > 0 && ", "}<SourceLink source={source} /></React.Fragment>)}</p>
          </article>
        );
      })}
    </div>
  );
}
