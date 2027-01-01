"use client";

import React, { useRef, useState } from "react";
import { StatePanel } from "../../clinical/StatePanel";
import { msg } from "../../../i18n/format";
import { useT } from "../../../i18n/useT";
import { caseAuthHeaders } from "../../../hooks/useApi";
import { apiFetch } from "../../../lib/apiFetch";
import {
  MAX_BILL_LINES,
  linesAsText,
  matchDeduction,
  outcomeText,
  parseAmount,
  parseBillLines,
} from "../../../lib/deductions";
import { POLICY_PROBLEM } from "../../../lib/partPaymentWords";
import {
  billFromAudit, inRupees as money, linesToSend, NO_POLICY, policyProblem, readPolicy,
  type ChargeGroup, type DeductionResult, type LineFact, type LineFacts, type PolicyProblem, type PolicyText,
} from "../../../shared/api-client";
import { PolicyCalculations } from "./PolicyCalculations";

interface Props {
  caseId?: string;
  caseToken?: string;
  /** The refused amount already typed into the form, offered as the amount deducted. Always editable. */
  deniedAmount: string;
  /** The policy limit already given for the rejection. Always editable. */
  knownPolicy?: Partial<PolicyText>;
}

type Kinds = ReturnType<typeof billFromAudit>["kinds"];

const POLICY_FIELDS: readonly { field: keyof PolicyText; id: string; label: string; problem: PolicyProblem }[] = [
  { field: "roomLimit", id: "bm-room-limit", label: msg("Room rent limit for one day (₹)"), problem: "ROOM_LIMIT" },
  { field: "roomDays", id: "bm-room-days", label: msg("Days in the room"), problem: "ROOM_DAYS" },
  { field: "coPayment", id: "bm-co-payment", label: msg("Co-payment (%)"), problem: "CO_PAYMENT" },
  { field: "deductible", id: "bm-deductible", label: msg("Deductible (₹)"), problem: "DEDUCTIBLE" },
  { field: "claimLimit", id: "bm-claim-limit", label: msg("Most the policy pays for this claim (₹)"), problem: "CLAIM_LIMIT" },
];

/** Part payment: which lines of the person's own bill add up to what the insurer did not pay, and what the limits the
 *  person reads in their policy would cut (ADR-061, ADR-062). It shows arithmetic and asks the person to get the insurer's list;
 *  it never says the insurer was wrong. */
export const DeductionMatch: React.FC<Props> = ({ caseId, caseToken, deniedAmount, knownPolicy }) => {
  const tr = useT();
  const [typed, setTyped] = useState<string | null>(null);
  const [bill, setBill] = useState("");
  const [busy, setBusy] = useState(false);
  const [problem, setProblem] = useState("");
  // An answer is kept with the inputs it was for, so it is shown only while they are still on screen.
  const [answer, setAnswer] = useState<{ forInput: string; result: DeductionResult } | null>(null);
  const [typedPolicy, setPolicy] = useState<Partial<PolicyText>>({});
  const policy: PolicyText = { ...NO_POLICY, ...knownPolicy, ...typedPolicy };
  // All by line name, so that they survive an edit of the bill: BillNyay's kinds, and what the person chose or wrote.
  const [kinds, setKinds] = useState<Kinds>({});
  const [groups, setGroups] = useState<Record<string, ChargeGroup>>({});
  const [facts, setFacts] = useState<LineFacts>({});
  // Two quick changes of a group: only the answer to the last one counts.
  const asked = useRef(0);

  // Until the person types here, the field follows the form's refused amount.
  const amountText = typed ?? deniedAmount;
  const amount = parseAmount(amountText);
  const { lines, unread } = parseBillLines(bill);
  const total = lines.reduce((sum, l) => sum + l.amount, 0);
  const tooMany = lines.length > MAX_BILL_LINES;
  const unusable = policyProblem(policy);
  const ready = amount !== null && amount > 0 && lines.length > 0 && !tooMany && !busy && unusable === null;
  const input = JSON.stringify([amountText, bill, policy]);
  const result = answer?.forInput === input ? answer.result : null;

  const changed = () => {
    asked.current += 1;
    setBusy(false);
    setAnswer(null);
    setProblem("");
  };

  const useCaseBill = async () => {
    changed();
    const mine = asked.current;
    setBusy(true);
    try {
      const res = await apiFetch(`/api/v1/billnyay/cases/${caseId}/audit`, { method: "POST", headers: caseAuthHeaders(caseToken) });
      if (!res.ok) throw new Error(String(res.status));
      const audit = (await res.json()) as { audit_items: Parameters<typeof billFromAudit>[0] };
      if (mine !== asked.current) return;
      if (audit.audit_items.length === 0) setProblem(tr("No bill lines were found in your case. Add your itemised bill to the case, or type the lines below."));
      else {
        const own = billFromAudit(audit.audit_items);
        setBill(linesAsText(own.lines));
        setKinds(own.kinds);
        setGroups({});
        setFacts(own.facts);
        // The days are on the person's own bill. They stay in a field that can be corrected.
        setPolicy((now) => (now.roomDays?.trim() ? now : { ...now, roomDays: own.roomDays }));
      }
    } catch {
      if (mine === asked.current) setProblem(tr("Could not get the bill lines from your case. You can type them below instead."));
    } finally {
      if (mine === asked.current) setBusy(false);
    }
  };

  const match = async (chosen = groups, written = facts) => {
    if (amount === null) return;
    const mine = ++asked.current;
    setProblem("");
    setBusy(true);
    try {
      const found = await matchDeduction({ deducted_amount: amount, lines: linesToSend(lines, kinds, chosen, written), policy: readPolicy(policy) });
      if (mine === asked.current) setAnswer({ forInput: input, result: found });
    } catch (e) {
      if (mine !== asked.current) return;
      setAnswer(null);
      setProblem(
        (e as { status?: number }).status === 401
          ? tr("Please sign in again to check your bill.")
          : tr("Could not check your bill. Please try again."),
      );
    } finally {
      if (mine === asked.current) setBusy(false);
    }
  };

  // The old answer stays until the new one is there, so that the list being corrected does not close.
  const regroup = (description: string, group: ChargeGroup) => {
    const chosen = { ...groups, [description]: group };
    setGroups(chosen);
    void match(chosen);
  };
  // An empty field for days means the whole stay, also when the line itself names other days.
  const writeFact = (key: string, fact: LineFact, value: number | null) => {
    const own = { ...facts[key], [fact]: value ?? (fact === "days" ? result?.policy?.room_days ?? undefined : undefined) };
    const written = { ...facts, [key]: own };
    setFacts(written);
    void match(groups, written);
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

      <fieldset className="bm-group">
        <legend>{tr("What your policy says, if you know it")}</legend>
        <p id="bm-policy-hint" className="bn-fine">{tr("Leave empty what you do not know. We work only with what you write here and never guess it. A room limit may be written as a percentage: 1% of a sum insured of ₹3,00,000 is ₹3,000 a day.")}</p>
        <p className="bn-fine">{tr("A deductible is the first part of a claim, which you pay yourself. The limit on the claim can be a limit for one treatment, or what was left of the sum insured.")}</p>
        <div className="ds-grid">
          {POLICY_FIELDS.map(({ field, id, label, problem: own }) => (
            <div key={field} className="ds-field">
              <label className="input-label" htmlFor={id}>{tr(label)}</label>
              <input id={id} type="text" inputMode="decimal" className="input-field" value={policy[field]}
                aria-invalid={unusable === own} aria-describedby={unusable === own ? "bm-policy-problem" : "bm-policy-hint"}
                onChange={(e) => { setPolicy({ ...typedPolicy, [field]: e.target.value }); changed(); }} />
            </div>
          ))}
        </div>
        <p id="bm-policy-problem" className="bn-fine bm-fact-problem" aria-live="polite">{unusable ? tr(POLICY_PROBLEM[unusable]) : ""}</p>
      </fieldset>

      <div className="ds-form-actions">
        <button type="button" className="btn btn-secondary" onClick={() => void match()} disabled={!ready}>{tr("Find the lines")}</button>
        {caseId && (
          <button type="button" className="btn btn-ghost" onClick={useCaseBill} disabled={busy}>{tr("Use the bill in my case")}</button>
        )}
      </div>

      <div aria-live="polite">
        {busy && <StatePanel kind="loading">{tr("Checking your bill…")}</StatePanel>}
        {problem && <StatePanel kind="warning">{problem}</StatePanel>}
        {result && (
          <div className="bm-group">
            <PolicyCalculations result={result} lines={lines} facts={facts} onGroup={regroup} onFact={writeFact} />
            {outcome && <p>{tr(outcome.key, outcome.vars)}</p>}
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
