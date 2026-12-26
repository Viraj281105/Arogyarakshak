"use client";

import React, { useState } from "react";
import { describePoint, isTicked, tickedIds, uncheckedParts, type PointKind, type Ticks } from "../../../shared/api-client";
import { msg } from "../../../i18n/format";
import { useT } from "../../../i18n/useT";
import { RESULTS } from "./OperationPackage";
import type { AuditResponse } from "./types";

const inr = (n: number) => `₹${n.toLocaleString("en-IN")}`;

export const QUESTIONS: Record<PointKind, string> = {
  overcharged: msg("The bill says {charged} and the CGHS rate is {reference}. Ask why the price is higher and what it includes."),
  bundled: msg("CGHS counts this in another charge. Ask why it is billed separately."),
  not_benchmarked: msg("Ask what this covers, how many were given, and the price of each."),
  package: RESULTS.above,
  repeated_line: msg("“{item}” is on the bill {count} times at {each} each, {total} in all. Ask if each one was done, and on which date."),
  total_differs: msg("The lines add up to {total}, but the bill says {stated}, a difference of {difference}. First check that we read every line, then ask what the difference is for."),
  more_days_than_stay: msg("{billed} days are billed, but {admission} to {discharge} is at most {possible} days. Ask which days these are."),
  beside_package: msg("“{package}” is billed as a package, and these lines are billed as well. The CGHS list counts such items as part of a package. It does not bind other hospitals, so ask what this package includes."),
};
/** What the amount of a point is. It is never what the person would get back. */
const AMOUNTS: Partial<Record<PointKind, string>> = {
  overcharged: msg("{amount} above the CGHS rate"),
  bundled: msg("{amount} billed separately"),
  package: msg("{amount} above the CGHS package rate"),
  repeated_line: msg("{amount} billed again"),
  total_differs: msg("{amount} difference"),
  more_days_than_stay: msg("{amount} for these lines"),
  beside_package: msg("{amount} billed separately"),
};
const UNCHECKED = {
  total: msg("We could not check whether the lines add up to the total."),
  days: msg("We could not check the number of days, because the dates of the stay could not be read."),
};
const SHOWN_FIRST = 5;

/** The points the person puts in the letter to the hospital, and the button that writes it. */
export interface LetterChoice {
  ticks: Ticks;
  onTick: (id: string, ticked: boolean) => void;
  onWrite: () => void;
  writing: boolean;
}

export function LetterBar({ audit, letter }: { audit: AuditResponse; letter: LetterChoice }) {
  const tr = useT();
  const count = tickedIds(audit.questions, letter.ticks).length;
  return (
    <div className="bn-letter-bar">
      <button type="button" className="btn btn-primary" onClick={letter.onWrite} disabled={letter.writing || count === 0}>
        {tr("Write the letter to the hospital ({count})", { count })}
      </button>
      <p className="bn-fine">
        {count > 0 ? tr("It asks only about the points you ticked. No AI is used to write it.") : tr("Tick at least one point to write the letter.")}
      </p>
    </div>
  );
}

/** What is worth asking the hospital, biggest amount first, each with one plain question. */
export function AskList({ audit, letter, startOpen = false }: { audit: AuditResponse; letter?: LetterChoice; startOpen?: boolean }) {
  const tr = useT();
  const [all, setAll] = useState(startOpen);
  const asked = (audit.questions ?? []).filter((q) => q.suggested);
  const most = Math.max(1, ...asked.map((q) => q.amount));
  return (
    <section className="bn-ask" aria-labelledby="bn-ask-title">
      <h4 id="bn-ask-title">{tr("Worth asking the hospital")}</h4>
      <p className="bn-fine">
        {asked.length > 0
          ? tr("Biggest amount first. These are questions, not proof of a mistake. CGHS rates do not cap what a private hospital may charge.")
          : tr("We found nothing that stands out to ask about. You can still tick a line below to ask what it covers.")}
      </p>
      {asked.length > 0 && (
        <ol>
          {(all ? asked : asked.slice(0, SHOWN_FIRST)).map((q, i) => {
            const { kind, title, values, lines, document } = describePoint(q, audit, inr);
            const name = title || tr("The total on the bill");
            return (
              <li key={q.id}>
                <div className="bn-ask-head">
                  {letter ? (
                    <label>
                      <input type="checkbox" checked={isTicked(q, letter.ticks)} disabled={letter.writing} onChange={(e) => letter.onTick(q.id, e.target.checked)} />
                      <strong>{name}</strong>
                    </label>
                  ) : <strong>{name}</strong>}
                  {i === 0 && <span className="bn-ask-biggest">{tr("Biggest")}</span>}
                  <span className="bn-ask-amount">{tr(AMOUNTS[kind] ?? "", values)}</span>
                </div>
                <span className="bn-ask-bar" aria-hidden="true"><span style={{ width: `${((q.amount / most) * 100).toFixed(1)}%` }} /></span>
                <p>{tr(QUESTIONS[kind], values)}</p>
                {lines.length > 0 && (
                  <ul className="bn-fine">
                    {lines.map((line, n) => (
                      <li key={line.line_id ?? n}>{line.item_name}: <span className="code-tabular">{inr(line.charged)}</span></li>
                    ))}
                  </ul>
                )}
                {document && <p className="bn-fine">{document}</p>}
              </li>
            );
          })}
        </ol>
      )}
      {asked.length > SHOWN_FIRST && (
        <button type="button" className="btn btn-ghost btn-compact" aria-expanded={all} onClick={() => setAll((v) => !v)}>
          {all ? tr("Show fewer") : tr("Show all {count} points", { count: asked.length })}
        </button>
      )}
      {uncheckedParts(audit.bill_checks).map((part) => <p key={part} className="bn-fine">{tr(UNCHECKED[part])}</p>)}
      {letter && (audit.questions?.length ?? 0) > 0 && <LetterBar audit={audit} letter={letter} />}
    </section>
  );
}
