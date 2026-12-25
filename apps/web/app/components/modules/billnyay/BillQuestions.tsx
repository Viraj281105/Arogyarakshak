"use client";

import React from "react";
import { findingValues, uncheckedParts, type BillChecks } from "../../../shared/api-client";
import { msg } from "../../../i18n/format";
import { useT } from "../../../i18n/useT";

const inr = (n: number) => `₹${n.toLocaleString("en-IN")}`;

const QUESTIONS: Record<string, string> = {
  repeated_line: msg("“{item}” is on the bill {count} times at {each} each, {total} in all. Ask if each one was done, and on which date."),
  total_differs: msg("The lines add up to {total}, but the bill says {stated}, a difference of {difference}. First check that we read every line, then ask what the difference is for."),
  more_days_than_stay: msg("{billed} days are billed, but {admission} to {discharge} is at most {possible} days. Ask which days these are."),
  beside_package: msg("“{package}” is billed as a package, and these lines are billed as well. The CGHS list counts such items as part of a package. It does not bind other hospitals, so ask what this package includes."),
};
const UNCHECKED = {
  total: msg("We could not check whether the lines add up to the total."),
  days: msg("We could not check the number of days, because the dates of the stay could not be read."),
};

/** Questions that need no rate list: a repeated line, the total, the days, care billed beside a package. */
export function BillQuestions({ checks }: { checks?: BillChecks }) {
  const tr = useT();
  if (!checks) return null;
  const findings = checks.findings ?? [];
  const unchecked = uncheckedParts(checks);
  return (
    <section className="bn-questions" aria-labelledby="bn-questions-title">
      <h4 id="bn-questions-title">{tr("Questions to ask the hospital")}</h4>
      {findings.length > 0 && <p className="bn-fine">{tr("These are questions, not proof of a mistake. No prices are compared here.")}</p>}
      {findings.length === 0 && unchecked.length === 0 && (
        <p className="bn-fine">{tr("We looked for repeated lines, a wrong total and extra days, and found nothing to ask about.")}</p>
      )}
      {findings.length > 0 && (
        <ul>
          {findings.map((finding, i) => (
            <li key={i} className="bn-notice is-guidance">
              <p>{tr(QUESTIONS[finding.kind], findingValues(finding, inr))}</p>
              {finding.kind !== "repeated_line" && (finding.lines?.length ?? 0) > 0 && (
                <ul>
                  {finding.lines!.map((line, n) => (
                    <li key={line.line_id ?? n}>{line.item_name}: <span className="code-tabular">{inr(line.charged)}</span></li>
                  ))}
                </ul>
              )}
              {finding.document && <p className="bn-fine">{finding.document}</p>}
            </li>
          ))}
        </ul>
      )}
      {unchecked.map((part) => <p key={part} className="bn-fine">{tr(UNCHECKED[part])}</p>)}
    </section>
  );
}
