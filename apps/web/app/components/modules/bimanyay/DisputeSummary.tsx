"use client";

import React from "react";
import { Language, translations } from "../../../translations";
import { ListenSummary } from "../../ListenSummary";
import { buildAppealSummary } from "../../../lib/listenSummaries";
import type { DisputeAuditResult, DisputeOutcome } from "./types";
import { useT } from "../../../i18n/useT";
import { msg } from "../../../i18n/format";

const OUTCOME: Record<DisputeOutcome, { label: string; badge: string }> = {
  GROUNDS_FOUND: { label: msg("Grounds to contest found"), badge: "badge-success" },
  NEEDS_MORE_INFORMATION: { label: msg("More information needed"), badge: "badge-warning" },
  NO_GROUNDS_FOUND: { label: msg("No ground found by these rules"), badge: "badge-warning" },
};

/** The outcome of the rule check, what would change it, what to ask the insurer, the provisions a
 *  ground rests on, and the read-aloud summary. No rating: there is no outcome data. */
export function DisputeSummary({ result, currentLang }: { result: DisputeAuditResult; currentLang: Language }) {
  const tr = useT();
  const t = translations[currentLang].modules.bimanyay;
  const outcome = OUTCOME[result.outcome];

  const list = (title: string, items: string[]) =>
    items.length > 0 && (
      <>
        <h4 className="bm-subhead">{title}</h4>
        <ul className="bm-violations">
          {items.map((item) => (
            <li key={item} className="bm-violation">
              <p>{item}</p>
            </li>
          ))}
        </ul>
      </>
    );

  return (
    <section className="case-panel bn-card" aria-labelledby="bm-grounds-title">
      <div className="case-panel-head">
        <h3 id="bm-grounds-title">{tr("What the denial check found")}</h3>
        <span className={`badge ${outcome.badge}`}>{tr(outcome.label)}</span>
      </div>

      <p className="bn-summary">{result.primary_dispute_grounds}</p>
      <p className="bn-fine">{tr("These rules cover only a few situations and have not been reviewed by an insurance lawyer.")}</p>

      {list(tr("What would change the answer"), result.information_needed)}

      {result.regulatory_violations.length > 0 && (
        <>
          <h4 className="bm-subhead">{t.violationsTitle}</h4>
          <ul className="bm-violations">
            {result.regulatory_violations.map((v, idx) => (
              <li key={idx} className="bm-violation">
                <span className="bm-violation-source">
                  {v.statute_or_circular}
                  {v.clause_reference && <span className="code-tabular"> · {v.clause_reference}</span>}
                </span>
                <p>{v.violation_summary}</p>
                {v.legal_remedy && (
                  <p className="bm-remedy">
                    <strong>{tr("Suggested remedy:")}</strong> {v.legal_remedy}
                  </p>
                )}
              </li>
            ))}
          </ul>
        </>
      )}

      {list(tr("Ask the insurer in writing"), result.questions_for_insurer)}

      {(result.evidence_checklist ?? []).length > 0 && (
        <>
          <h4 className="bm-subhead">{tr("Documents that may help your appeal")}</h4>
          <p className="bn-fine">{tr("These are suggestions, not legal requirements. A doctor's note has to be written and signed by the doctor, in their own words.")}</p>
          <ul className="bm-violations">
            {(result.evidence_checklist ?? []).map((item) => (
              <li key={item.what} className="bm-violation">
                <p>{item.what}</p>
                <p className="bn-fine">{tr("Who can give you this: {who}", { who: item.from_whom })}</p>
              </li>
            ))}
          </ul>
        </>
      )}

      <ListenSummary
        lang={currentLang}
        panel="appeal"
        summary={buildAppealSummary(
          {
            outcome: result.outcome,
            violationCount: result.regulatory_violations.length,
            questionCount: result.questions_for_insurer.length,
          },
          currentLang
        )}
      />
    </section>
  );
}
