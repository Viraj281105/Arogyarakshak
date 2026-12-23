// GENERATED - do not edit; source: packages/api-client/src
/* eslint-disable */
import type { components } from "./generated/schema";
import { answersFromFacts, rejectionFields, type RejectionFields } from "./rejectionTypes";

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

/** Saved details this form now contradicts: an optional field the person emptied, or a clause they say is not there. */
export function clearedFacts(saved: readonly ClaimFact[], form: Pick<DisputeForm, "claimNumber" | "replyDate" | "clauseCited">): FactKey[] {
  const gone: FactKey[] = [];
  if (!form.claimNumber.trim()) gone.push("claim_number");
  if (!form.replyDate.trim()) gone.push("letter_date");
  if (form.clauseCited === "no") gone.push("clause_cited");
  return gone.filter((key) => factValue(saved, key) !== undefined);
}

/** The facts an appeal rests on, as the BimaNyay routes take them. */
export interface AppealFacts extends RejectionFields {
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
    ...rejectionFields(f.denialCategory, answersFromFacts(facts)),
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
  /** A fact was changed on a later day than it was first saved. */
  changed: boolean;
  /** It was, and no usable date is given: only the date of the first appeal says which value that appeal used. */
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
  return { earlier: appealFacts(then) ?? current, current, changed, needsFirstDate: changed && day === null };
}

export interface FollowUpBase {
  earlier: AppealFacts;
  current: AppealFacts;
  needsFirstDate: boolean;
  /** The comparison uses saved facts, which do not say whether the first letter alleged fraud. */
  fromSaved: boolean;
}

/**
 * What a follow-up compares. Facts checked on this visit are compared as they were sent, unless the saved record shows
 * that a fact changed since an earlier day: then the facts just checked may already be the insurer's newest ones.
 */
export function followUpBase(saved: readonly ClaimFact[], checkedNow: AppealFacts | null, firstAppealDate: string): FollowUpBase | null {
  const start = followUpStart(saved, firstAppealDate);
  if (checkedNow && !start?.changed) return { earlier: checkedNow, current: checkedNow, needsFirstDate: false, fromSaved: false };
  if (!start) return null;
  return { earlier: start.earlier, current: checkedNow ?? start.current, needsFirstDate: start.needsFirstDate, fromSaved: true };
}

export type FollowUpGap = "FIRST_DATE" | "FIRST_FRAUD";

/** What the person still has to say before the letter can state truthfully what changed. Answers are "yes", "no" or "unknown". */
export function followUpGap(base: FollowUpBase, fraudNow: string, fraudFirst: string): FollowUpGap | null {
  if (base.needsFirstDate) return "FIRST_DATE";
  return base.fromSaved && fraudNow === "yes" && fraudFirst === "unknown" ? "FIRST_FRAUD" : null;
}
