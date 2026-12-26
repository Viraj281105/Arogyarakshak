"use client";

import React from "react";
import { packageResult, packageValues, type PackagePlace, type PackageResult, type PackageView } from "../../../shared/api-client";
import { msg } from "../../../i18n/format";
import { useT } from "../../../i18n/useT";

const inr = (n: number) => `₹${n.toLocaleString("en-IN")}`;

export const RESULTS: Record<PackageResult, string> = {
  above: msg("This operation and the lines that price counts in come to {billed}. The CGHS rate is {reference}, which is {difference} less. Ask the hospital what its price for this operation includes."),
  within: msg("This operation and the lines that price counts in come to {billed}. The CGHS rate is {reference}, so this is not above it."),
  longer_stay: msg("Not compared with the CGHS rate: the stay was {stayed} days, and the rate covers up to {days}. Later days may be billed on top."),
  count_missing: msg("Not compared with the CGHS rate yet: add below how many the operation line covers, for example one eye or both."),
  lines_unclear: msg("Not compared with the CGHS rate: the bill may list some charges twice."),
};
export const PLACE_LABELS: Record<PackagePlace, string> = {
  included: msg("Counted in the CGHS price"),
  may_be_included: msg("May be counted in it, such as tests for this operation"),
  separate: msg("Billed on top, also under CGHS"),
  not_covered: msg("Personal items CGHS does not pay for"),
  not_stated: msg("Not named in the CGHS document"),
};
export const NOTES = {
  title: msg("The operation and what was billed with it"),
  about: msg("The CGHS rate for an operation is one price for the whole stay. This fits only if you were admitted for this operation. It does not bind a private hospital, which may have its own package."),
  days: msg("The rate covers a stay of up to {days} days."),
  several: msg("There is more than one operation. We used the highest rate and 75% of each other one. CGHS may pay less."),
  named: msg("Left out of the price by the CGHS name of this operation"),
  namedIn: msg("Included in the price by the CGHS name of this operation"),
};
/** The other explanations are the words of the CGHS document, shown as it prints them. */
export const isOurs = (clause: string): boolean => clause === NOTES.named || clause === NOTES.namedIn;

/** An operation, the lines the CGHS document counts in its price, and what they come to together. */
export function OperationPackage({ views }: { views?: PackageView[] }) {
  const tr = useT();
  if (!views?.length) return null;
  return (
    <section className="bn-questions" aria-labelledby="bn-package-title">
      <h4 id="bn-package-title">{tr(NOTES.title)}</h4>
      <p className="bn-fine">{tr(NOTES.about)}</p>
      <ul>
        {views.map((view, i) => {
          const result = packageResult(view);
          const values = packageValues(view, inr);
          const compared = result === "above" || result === "within";
          return (
            <li key={view.document ?? i} className="bn-notice is-guidance">
              {view.operations.map((o, n) => (
                <p key={o.line_id ?? n}><strong>{o.item_name}</strong>: <span className="code-tabular">{inr(o.charged)}</span></p>
              ))}
              <p>{tr(RESULTS[result], values)}</p>
              {compared && <p className="bn-fine">{tr(NOTES.days, values)}{view.operations.length > 1 && <> {tr(NOTES.several)}</>}</p>}
              {view.groups.map((group) => (
                <details key={group.place} className="bn-pick">
                  <summary><span>{tr(PLACE_LABELS[group.place])}: <span className="code-tabular">{inr(group.amount)}</span></span></summary>
                  <ul>
                    {group.lines.map((line, n) => (
                      <li key={line.line_id ?? n}>
                        {line.item_name}: <span className="code-tabular">{inr(line.charged)}</span>
                        {line.clause && <span className="bn-fine" lang={isOurs(line.clause) ? undefined : "en"}> {isOurs(line.clause) ? tr(line.clause) : line.clause}</span>}
                      </li>
                    ))}
                  </ul>
                </details>
              ))}
              {view.document && <p className="bn-fine">{view.document}</p>}
            </li>
          );
        })}
      </ul>
    </section>
  );
}
