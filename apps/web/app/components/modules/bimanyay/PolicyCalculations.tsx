"use client";

import React, { useState } from "react";
import { useT } from "../../../i18n/useT";
import { calculationTitle, fitText, GROUP_LABEL, LINE_FACT_LABEL, LINE_FACT_PROBLEM, orderMatters, policyNotes, STEP_LABEL } from "../../../lib/partPaymentWords";
import {
  CHARGE_GROUPS, inRupees, lineFact, lineKey, stepSum,
  type BillLine, type Calculation, type ChargeGroup, type DeductionResult, type LineFact, type LineFacts,
} from "../../../shared/api-client";

interface Props {
  result: DeductionResult;
  /** The lines the result is for, in the order they were sent. */
  lines: BillLine[];
  /** What the person wrote for single lines, by line key. */
  facts: LineFacts;
  onGroup: (description: string, group: ChargeGroup) => void;
  onFact: (key: string, fact: LineFact, value: number | null) => void;
}

/** What the person's own policy facts would cut, step by step, beside what the insurer cut (ADR-061, ADR-062). */
export const PolicyCalculations: React.FC<Props> = ({ result, lines, facts, onGroup, onFact }) => {
  const tr = useT();
  const calculations = result.calculations ?? [];
  const asked = result.room_check !== "not_asked";
  return (
    <>
      {policyNotes(result).map((note) => <p key={note.key}>{tr(note.key, note.vars)}</p>)}
      {calculations.length > 0 && (
        <div className="bm-group">
          <h4>{tr("Worked out from what your policy says")}</h4>
          <p className="bn-fine">{tr("Bill total: {total}. Not paid: {cut}.", { total: inRupees(result.bill_total), cut: inRupees(result.deducted_amount) })}</p>
          {result.room_check === "above_limit" && (
            <p className="bn-fine">{tr("Policies differ in which charges a room limit also cuts, so each way is worked out. The words of your own policy decide.")}</p>
          )}
          {orderMatters(calculations) && (
            <p className="bn-fine">{tr("Policies also differ in which comes first: a deductible, a limit on the claim or a co-payment. We take them in that order, and show another order only if it alone fits.")}</p>
          )}
          {calculations.map((c) => <OneCalculation key={c.room_method ?? "co_payment"} calculation={c} result={result} lines={lines} />)}
        </div>
      )}
      <details className="bm-groups">
        <summary>{tr("Check each line, or add a limit for one item")}</summary>
        {asked && <p className="bn-fine">{tr("The groups come from the words on each line and can be wrong. Change one and the sums are worked out again. Intensive care is left out of the room, because it often has its own limit.")}</p>}
        {asked && <p className="bn-fine">{tr("If you were in more than one room, write the days for each. Leave the days empty for a charge that is for the whole stay.")}</p>}
        <p className="bn-fine">{tr("If your policy limits one item, such as an ambulance or intensive care, write the most it pays for that item. For a daily limit, multiply it by the days. That item is then not cut again by the room share.")}</p>
        <ul>
          {lines.map((line, i) => {
            const group = result.groups?.[i] ?? "other";
            const fact: LineFact | null = group !== "room" ? "limit" : asked ? "days" : null;
            return (
              <li key={i}>
                <span id={`bm-line-${i}`}>{line.description}: {inRupees(line.amount)}</span>
                {asked && (
                  <select aria-labelledby={`bm-line-${i}`} className="input-field" value={group}
                    onChange={(e) => onGroup(line.description, e.target.value as ChargeGroup)}>
                    {CHARGE_GROUPS.map((g) => <option key={g} value={g}>{tr(GROUP_LABEL[g])}</option>)}
                  </select>
                )}
                {fact && (
                  <LineNumber key={fact} index={i} fact={fact} used={fact === "days" ? result.line_days?.[i] ?? null : facts[lineKey(lines, i)]?.limit ?? null}
                    onCommit={(value) => onFact(lineKey(lines, i), fact, value)} />
                )}
              </li>
            );
          })}
        </ul>
      </details>
    </>
  );
};

function OneCalculation({ calculation, result, lines }: { calculation: Calculation; result: DeductionResult; lines: BillLine[] }) {
  const tr = useT();
  return (
    <div className="bm-calculation">
      <h5>{tr(calculationTitle(calculation))}</h5>
      <ol>
        {calculation.steps.map((step, i) => (
          <li key={i}>
            {tr(STEP_LABEL[step.rule])}{step.line_index != null && ` (${lines[step.line_index]?.description})`}: <span className="code-tabular">{stepSum(calculation, i, result.policy ?? {})}</span>
          </li>
        ))}
      </ol>
      {fitText(calculation).map((w) => <p key={w.key}>{tr(w.key, w.vars)}</p>)}
      {(calculation.item_sets ?? []).map((set) => (
        <ul key={set.line_indexes.join("-")} className="bn-fine bm-deduction-list">
          {set.line_indexes.map((index) => <li key={index}>{lines[index]?.description}: {inRupees(lines[index]?.amount ?? 0)}</li>)}
        </ul>
      ))}
    </div>
  );
}

/** One number for one line. It counts when the person leaves the field or presses Enter, not at every key. */
function LineNumber({ index, fact, used, onCommit }: { index: number; fact: LineFact; used: number | null; onCommit: (value: number | null) => void }) {
  const tr = useT();
  const [text, setText] = useState(used === null ? "" : String(used));
  const [sent, setSent] = useState(used);
  const value = lineFact(fact, text);
  const id = `bm-line-${index}-${fact}`;
  const commit = () => {
    if (value === undefined || value === sent) return;
    setSent(value);
    onCommit(value);
  };
  return (
    <div>
      <label id={`${id}-label`} className="bn-fine" htmlFor={id}>{tr(LINE_FACT_LABEL[fact])}</label>
      <input id={id} type="text" inputMode="decimal" className="input-field" value={text} aria-labelledby={`bm-line-${index} ${id}-label`}
        aria-invalid={value === undefined} aria-describedby={value === undefined ? `${id}-problem` : undefined}
        onChange={(e) => setText(e.target.value)} onBlur={commit} onKeyDown={(e) => { if (e.key === "Enter") commit(); }} />
      {value === undefined && <p id={`${id}-problem`} className="bn-fine bm-fact-problem">{tr(LINE_FACT_PROBLEM[fact])}</p>}
    </div>
  );
}
