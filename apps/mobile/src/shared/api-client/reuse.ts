// GENERATED - do not edit; source: packages/api-client/src
/* eslint-disable */
import { factValue, type ClaimFact, type ClaimFactInput, type FactKey } from "./claimFacts";
import type { PolicyText } from "./partPayment";
import type { RejectionFields } from "./rejectionTypes";

/**
 * A detail that one module was told and another asks for (ADR-084). It comes only from confirmed facts of the case, stands in an
 * ordinary field, and what the person types there wins.
 */

/** What a refused cashless request can start from. The reason and the date of another kind of refusal belong to another letter. */
export function refusalFromFacts(facts: readonly ClaimFact[]): { insurer?: string; reason?: string; date?: string } {
  const type = factValue(facts, "denial_category");
  const sameLetter = type === undefined || type === "CASHLESS_REFUSED";
  const known = { insurer: factValue(facts, "insurer_name"), ...(sameLetter && { reason: factValue(facts, "stated_reason"), date: factValue(facts, "letter_date") }) };
  return Object.fromEntries(Object.entries(known).filter(([, value]) => value !== undefined));
}

/** The limit given for the rejection, in the field where the part payment is worked out. */
export function policyFromAnswers({ policy_limit_kind: kind, policy_limit_value: value }: Pick<RejectionFields, "policy_limit_kind" | "policy_limit_value">): Partial<PolicyText> {
  if (!kind || value === null) return {};
  return kind === "CO_PAYMENT" ? { coPayment: String(value) } : { claimLimit: String(value) };
}

/** The day a complaint was sent, or "" for anything that is not a real day or still to come. */
export function sentDay(text: string, today: string): string {
  const day = text.trim();
  const real = /^\d{4}-\d{2}-\d{2}$/.test(day) && new Date(`${day}T00:00:00Z`).getUTCDate() === Number(day.slice(8));
  return real && day <= today ? day : "";
}

/** What the next step after a complaint keeps with the case. `repayment` is kept only once: a later change would read as a change
 *  in what the first letter rested on. */
export function disputeFacts(saved: readonly ClaimFact[], said: { sentOn: string; state: string; repayment: string }, today: string): ClaimFactInput[] {
  const repayment = factValue(saved, "repayment_claim_sent") ?? said.repayment.toUpperCase();
  const told: [FactKey, string][] = [["complaint_sent_on", sentDay(said.sentOn, today)], ["home_state", said.state], ["repayment_claim_sent", repayment]];
  return told.filter(([key, value]) => value && factValue(saved, key) !== value).map(([key, value]) => ({ key, value, source: "typed" }));
}
