"use client";

import React, { useState } from "react";
import { StatePanel } from "../../clinical/StatePanel";
import { useT } from "../../../i18n/useT";
import { caseAuthHeaders } from "../../../hooks/useApi";
import { apiFetch } from "../../../lib/apiFetch";
import {
  MAX_BILL_LINES,
  type DeductionResult,
  linesAsText,
  matchDeduction,
  outcomeText,
  parseAmount,
  parseBillLines,
} from "../../../lib/deductions";

interface Props {
  caseId?: string;
  caseToken?: string;
  /** The refused amount already typed into the form, offered as the amount deducted. Always editable. */
  deniedAmount: string;
}

const money = (n: number) => `₹${n.toLocaleString("en-IN", { maximumFractionDigits: 2 })}`;

/** Part payment: which lines of the person's own bill add up to what the insurer did not pay. It shows
 *  arithmetic and asks the person to get the insurer's list; it never says the insurer was wrong. */
export const DeductionMatch: React.FC<Props> = ({ caseId, caseToken, deniedAmount }) => {
  const tr = useT();
  const [typed, setTyped] = useState<string | null>(null);
  const [bill, setBill] = useState("");
  const [busy, setBusy] = useState(false);
  const [problem, setProblem] = useState("");
  // An answer is kept with the inputs it was for, so it is shown only while they are still on screen.
  const [answer, setAnswer] = useState<{ forInput: string; result: DeductionResult } | null>(null);

  // Until the person types here, the field follows the form's refused amount.
  const amountText = typed ?? deniedAmount;
  const amount = parseAmount(amountText);
  const { lines, unread } = parseBillLines(bill);
  const total = lines.reduce((sum, l) => sum + l.amount, 0);
  const tooMany = lines.length > MAX_BILL_LINES;
  const ready = amount !== null && amount > 0 && lines.length > 0 && !tooMany && !busy;
  const input = JSON.stringify([amountText, bill]);
  const result = answer?.forInput === input ? answer.result : null;

  const changed = () => {
    setAnswer(null);
    setProblem("");
  };

  const useCaseBill = async () => {
    changed();
    setBusy(true);
    try {
      const res = await apiFetch(`/api/v1/billnyay/cases/${caseId}/audit`, { method: "POST", headers: caseAuthHeaders(caseToken) });
      if (!res.ok) throw new Error(String(res.status));
      const audit = (await res.json()) as { audit_items: { item_name: string; charged: number }[] };
      if (audit.audit_items.length === 0) setProblem(tr("No bill lines were found in your case. Add your itemised bill to the case, or type the lines below."));
      else setBill(linesAsText(audit.audit_items.map((i) => ({ description: i.item_name, amount: i.charged }))));
    } catch {
      setProblem(tr("Could not get the bill lines from your case. You can type them below instead."));
    } finally {
      setBusy(false);
    }
  };

  const match = async () => {
    if (!ready || amount === null) return;
    changed();
    setBusy(true);
    try {
      setAnswer({ forInput: input, result: await matchDeduction({ deducted_amount: amount, lines }) });
    } catch (e) {
      setProblem(
        (e as { status?: number }).status === 401
          ? tr("Please sign in again to check your bill.")
          : tr("Could not check your bill. Please try again."),
      );
    } finally {
      setBusy(false);
    }
  };

  const outcome = result ? outcomeText(result) : null;
  const flagged = result?.possible_consumable_lines ?? [];

  return (
    <section className="case-panel bn-card" aria-labelledby="bm-deduction-title">
      <div className="case-panel-head">
        <h3 id="bm-deduction-title">{tr("Paid only part of your bill?")}</h3>
      </div>
      <p className="bn-fine">{tr("Enter what the insurer did not pay and your itemised bill. We show which lines add up to that amount, so you know what to ask about.")}</p>

      <div className="ds-field">
        <label className="input-label" htmlFor="bm-deducted">{tr("Amount the insurer did not pay (₹)")}</label>
        <input id="bm-deducted" type="text" inputMode="decimal" className="input-field" value={amountText}
          aria-invalid={amountText.trim() !== "" && amount === null}
          onChange={(e) => { setTyped(e.target.value); changed(); }} />
      </div>

      <div className="ds-field">
        <label className="input-label" htmlFor="bm-bill-lines">{tr("Your bill, one item a line, with the amount at the end")}</label>
        <textarea id="bm-bill-lines" className="input-field" rows={8} value={bill} aria-describedby="bm-bill-read"
          placeholder={tr("Room rent 3 days 9000")}
          onChange={(e) => { setBill(e.target.value); changed(); }} />
        <p id="bm-bill-read" className="bn-fine" aria-live="polite">
          {lines.length > 0 ? tr("Read {count} lines, total {total}.", { count: lines.length, total: money(total) }) : ""}
          {unread.length > 0 ? ` ${tr("Not read (no amount or no name): line {lines}.", { lines: unread.join(", ") })}` : ""}
          {tooMany ? ` ${tr("At most {max} lines can be checked.", { max: MAX_BILL_LINES })}` : ""}
        </p>
      </div>

      <div className="ds-form-actions">
        <button type="button" className="btn btn-secondary" onClick={match} disabled={!ready}>{tr("Find the lines")}</button>
        {caseId && (
          <button type="button" className="btn btn-ghost" onClick={useCaseBill} disabled={busy}>{tr("Use the bill in my case")}</button>
        )}
      </div>

      <div aria-live="polite">
        {busy && <StatePanel kind="loading">{tr("Checking your bill…")}</StatePanel>}
        {problem && <StatePanel kind="warning">{problem}</StatePanel>}
        {result && outcome && (
          <div className="bm-group">
            <p>{tr(outcome.key, outcome.vars)}</p>
            {(result.matches ?? []).map((m) => (
              <ul key={m.line_indexes.join("-")} className="bn-fine bm-deduction-list">
                {m.line_indexes.map((index, i) => (
                  <li key={index}>{m.descriptions[i]}: {money(lines[index]?.amount ?? 0)}</li>
                ))}
              </ul>
            ))}
            {result.searched_sets_up_to < 4 && (
              <p className="bn-fine">{tr("This bill has many lines, so only single lines and pairs were checked.")}</p>
            )}
            {flagged.length > 0 && (
              <>
                <p className="bn-fine">{tr("Lines often not paid as consumables, {total} in all:", { total: money(result.possible_consumable_total ?? 0) })}</p>
                <ul className="bn-fine bm-deduction-list">
                  {flagged.map((index) => <li key={index}>{lines[index]?.description}: {money(lines[index]?.amount ?? 0)}</li>)}
                </ul>
                <p className="bn-fine">{tr("This marking uses a short word list of this project, not the insurer's or IRDAI's list. Check your own policy's list of items it does not pay for.")}</p>
              </>
            )}
            <p className="bn-fine">{tr("This is arithmetic on the amounts you entered, not a finding about the insurer. Ask the insurer, in writing, for the lines it deducted and the policy clause for each.")}</p>
          </div>
        )}
      </div>
    </section>
  );
};
