"use client";

import React from "react";
import { useT } from "../../../i18n/useT";
import { calculationTitle, fitText, GROUP_LABEL, policyNotes, STEP_LABEL } from "../../../lib/partPaymentWords";
import { CHARGE_GROUPS, inRupees, stepSum, type BillLine, type Calculation, type ChargeGroup, type DeductionResult } from "../../../shared/api-client";

interface Props {
  result: DeductionResult;
  /** The lines the result is for, in the order they were sent. */
  lines: BillLine[];
  onGroup: (description: string, group: ChargeGroup) => void;
}

/** What the person's own policy facts would cut, step by step, beside what the insurer cut (ADR-061). */
export const PolicyCalculations: React.FC<Props> = ({ result, lines, onGroup }) => {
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
          {calculations.map((c) => <OneCalculation key={c.room_method ?? "co_payment"} calculation={c} result={result} lines={lines} />)}
        </div>
      )}
      {asked && (
        <details className="bm-groups">
          <summary>{tr("Check how each line was grouped")}</summary>
          <p className="bn-fine">{tr("The groups come from the words on each line and can be wrong. Change one and the sums are worked out again. Intensive care is left out of the room, because it often has its own limit.")}</p>
          <ul>
            {lines.map((line, i) => (
              <li key={i}>
                <label htmlFor={`bm-line-group-${i}`}>{line.description}: {inRupees(line.amount)}</label>
                <select id={`bm-line-group-${i}`} className="input-field" value={result.groups?.[i] ?? "other"}
                  onChange={(e) => onGroup(line.description, e.target.value as ChargeGroup)}>
                  {CHARGE_GROUPS.map((group) => <option key={group} value={group}>{tr(GROUP_LABEL[group])}</option>)}
                </select>
              </li>
            ))}
          </ul>
        </details>
      )}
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
          <li key={step.rule}>
            {tr(STEP_LABEL[step.rule])}: <span className="code-tabular">{stepSum(calculation, i, result.policy ?? {})}</span>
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
