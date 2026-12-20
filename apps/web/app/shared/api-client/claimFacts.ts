// GENERATED - do not edit; source: packages/api-client/src
/* eslint-disable */
import type { components } from "./generated/schema";

/**
 * The shared claim record (ADR-041): what the person confirmed for a case, so it comes back on the next visit. These are
 * the rules web and mobile share; each app only draws them. Nothing here saves a value the person has not confirmed.
 */

export type ClaimFact = components["schemas"]["ClaimFact"];
export type ClaimFactInput = components["schemas"]["ClaimFactInput"];
export type ClaimFactList = components["schemas"]["ClaimFactList"];
export type FactKey = components["schemas"]["FactKey"];

const K = "/api/v1/kadi/cases";

export const claimFactPaths = {
  list: (caseId: string) => `${K}/${encodeURIComponent(caseId)}/facts`,
  one: (caseId: string, key: FactKey) => `${K}/${encodeURIComponent(caseId)}/facts/${encodeURIComponent(key)}`,
} as const;

/** What masking leaves in place of a name (kadi.privacy.redaction). */
export const HIDDEN_MARK = "[REDACTED]";

/** The BimaNyay form, as the strings its fields hold. */
export interface DisputeForm {
  policyNumber: string;
  insurerName: string;
  policyAgeYears: string;
  claimedAmount: string;
  deniedAmount: string;
  denialCategory: string;
  denialReason: string;
  diagnosis: string;
  claimNumber: string;
  replyDate: string;
  clauseCited: string;
}

const FORM_FACTS: readonly [Exclude<keyof DisputeForm, "clauseCited">, FactKey][] = [
  ["policyNumber", "policy_number"],
  ["insurerName", "insurer_name"],
  ["policyAgeYears", "policy_age_years"],
  ["claimedAmount", "claimed_amount"],
  ["deniedAmount", "denied_amount"],
  ["denialCategory", "denial_category"],
  ["denialReason", "stated_reason"],
  ["diagnosis", "diagnosis"],
  ["claimNumber", "claim_number"],
  ["replyDate", "letter_date"],
];

export function factValue(facts: readonly ClaimFact[], key: FactKey): string | undefined {
  return facts.find((f) => f.key === key)?.value;
}

/** True while a field still holds exactly what the case holds: shown as "from your case". */
export function isFromCase(facts: readonly ClaimFact[], key: FactKey, value: string): boolean {
  return value.trim() !== "" && factValue(facts, key) === value.trim();
}

export function formFromFacts(facts: readonly ClaimFact[]): Partial<DisputeForm> {
  const form: Partial<DisputeForm> = {};
  for (const [field, key] of FORM_FACTS) {
    const value = factValue(facts, key);
    if (value !== undefined) form[field] = value;
  }
  // Only ever "yes": no saved clause does not mean the letter cites none.
  if (factValue(facts, "clause_cited")) form.clauseCited = "yes";
  return form;
}

/** The filled-in fields. The yes/no about policy terms is left out: "yes" is not the clause itself. */
export function factsFromForm(form: Partial<DisputeForm>): ClaimFactInput[] {
  return FORM_FACTS.flatMap(([field, key]) => {
    const value = (form[field] ?? "").trim();
    return value ? [{ key, value, source: "typed" as const }] : [];
  });
}

/** The facts an appeal rests on, as the BimaNyay routes take them. */
export interface AppealFacts {
  policy_number: string;
  insurer_name: string;
  policy_age_years: number;
  claimed_amount: number;
  denied_or_deducted_amount: number;
  denial_category: string;
  denial_reason_raw: string;
  diagnosis: string;
  fraud_alleged: boolean | null;
  policy_clause_cited: boolean | null;
  claim_number: string | null;
  insurer_letter_date: string | null;
}

/** Null unless every fact an appeal needs is there. Whether fraud was alleged is not kept, so it is unknown here. */
export function appealFacts(facts: readonly ClaimFact[]): AppealFacts | null {
  const f = formFromFacts(facts);
  if (!f.policyNumber || !f.insurerName || !f.policyAgeYears || !f.claimedAmount || !f.deniedAmount || !f.denialCategory || !f.denialReason || !f.diagnosis) return null;
  return {
    policy_number: f.policyNumber,
    insurer_name: f.insurerName,
    policy_age_years: Number(f.policyAgeYears),
    claimed_amount: Number(f.claimedAmount),
    denied_or_deducted_amount: Number(f.deniedAmount),
    denial_category: f.denialCategory,
    denial_reason_raw: f.denialReason,
    diagnosis: f.diagnosis,
    fraud_alleged: null,
    policy_clause_cited: f.clauseCited ? true : null,
    claim_number: f.claimNumber ?? null,
    insurer_letter_date: f.replyDate ?? null,
  };
}

/** The person's own calendar day, which is what they mean by "the day I sent it". */
function localDay(timestamp: string): string {
  const d = new Date(timestamp);
  const p = (n: number) => String(n).padStart(2, "0");
  return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())}`;
}

/** The value a fact held at the end of each day it changed, oldest first. A same-day correction replaces a mistake. */
function dailyValues(fact: ClaimFact): { day: string; value: string }[] {
  const all = [...fact.earlier].reverse().concat({ ...fact, replaced_at: fact.confirmed_at });
  const byDay = new Map<string, string>();
  for (const v of all) byDay.set(localDay(v.confirmed_at), v.value);
  return [...byDay].map(([day, value]) => ({ day, value }));
}

export interface FollowUpStart {
  /** The facts the first appeal rested on. */
  earlier: AppealFacts;
  /** The newest saved facts: what the person starts editing from. */
  current: AppealFacts;
  /** A fact was changed on a later day, so only the date of the first appeal says which value it used. */
  needsFirstDate: boolean;
}

/** Where a follow-up letter starts when the first appeal was written on an earlier visit. */
export function followUpStart(facts: readonly ClaimFact[], firstAppealDate: string): FollowUpStart | null {
  const current = appealFacts(facts);
  if (!current) return null;
  const day = /^\d{4}-\d{2}-\d{2}$/.test(firstAppealDate.trim()) ? firstAppealDate.trim() : null;
  const changed = facts.some((f) => dailyValues(f).length > 1);
  const then = facts.map((f) => {
    const values = dailyValues(f);
    const held = day === null ? undefined : values.filter((v) => v.day <= day).pop() ?? values[0];
    return held ? { ...f, value: held.value } : f;
  });
  return { earlier: appealFacts(then) ?? current, current, needsFirstDate: changed && day === null };
}
