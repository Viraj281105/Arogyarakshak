// GENERATED - do not edit; source: packages/api-client/src
/* eslint-disable */
import type { components } from "./generated/schema";
import { answersFromFacts, rejectionFields, rejectionQuestionOf, type RejectionFields } from "./rejectionTypes";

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
  /** What the insurer paid. Empty means not known, "0" that nothing was paid. */
  paidAmount: string;
  clauseCited: string;
  /** The clause as the letter writes it. */
  clauseText: string;
  /** The day the first complaint was sent (ADR-084). Never a day still to come. */
  complaintDate: string;
}

const FORM_FACTS: readonly [Exclude<keyof DisputeForm, "clauseCited" | "clauseText">, FactKey][] = [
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
  ["paidAmount", "paid_amount"],
  ["complaintDate", "complaint_sent_on"],
];

/** Whether an appeal rests on this fact. Only such a fact can change what the first letter said. */
const isAppealFact = (key: FactKey): boolean =>
  key === "clause_cited" || rejectionQuestionOf(key) !== undefined || (key !== "complaint_sent_on" && FORM_FACTS.some(([, k]) => k === key));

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
  const clause = factValue(facts, "clause_cited");
  if (clause) {
    form.clauseCited = "yes";
    form.clauseText = clause;
  }
  return form;
}

/** Rupees as typed, commas allowed, or null when it is not a plain amount. "1,20,000" is never read as 1. */
export function rupees(text: string): number | null {
  const plain = text.replace(/[,\s]/g, "");
  return /^\d{1,12}(\.\d{1,2})?$/.test(plain) ? Number(plain) : null;
}

const AMOUNT_FIELDS: ReadonlySet<string> = new Set(["claimedAmount", "deniedAmount", "paidAmount"]);

const clauseOf = (form: Partial<Pick<DisputeForm, "clauseText" | "clauseCited">>): string =>
  form.clauseCited === "no" ? "" : (form.clauseText ?? "").trim();

/** The filled-in fields. The yes/no about policy terms is left out: "yes" is not the clause itself. */
export function factsFromForm(form: Partial<DisputeForm>): ClaimFactInput[] {
  const facts = FORM_FACTS.flatMap(([field, key]) => {
    const typed = (form[field] ?? "").trim();
    const value = AMOUNT_FIELDS.has(field) ? String(rupees(typed) ?? typed) : typed;
    return value ? [{ key, value, source: "typed" as const }] : [];
  });
  const clause = clauseOf(form);
  return clause ? [...facts, { key: "clause_cited", value: clause, source: "typed" }] : facts;
}

/** Saved details this form now contradicts: an optional field the person emptied, or a clause they say is not there. */
export function clearedFacts(saved: readonly ClaimFact[], form: Pick<DisputeForm, "claimNumber" | "replyDate" | "paidAmount" | "clauseCited" | "clauseText" | "complaintDate">): FactKey[] {
  const gone: FactKey[] = [];
  if (!form.claimNumber.trim()) gone.push("claim_number");
  if (!form.replyDate.trim()) gone.push("letter_date");
  if (!form.paidAmount.trim()) gone.push("paid_amount");
  if (!clauseOf(form)) gone.push("clause_cited");
  if (!form.complaintDate.trim()) gone.push("complaint_sent_on");
  return gone.filter((key) => factValue(saved, key) !== undefined);
}

/** What the letter says besides the reason (ADR-059), as the BimaNyay routes take it. */
export interface LetterFactFields {
  paid_amount: number | null;
  policy_clause_text: string | null;
}

/** A clause that is filled in means the letter names its terms; with "no", no clause is sent. */
export function letterFacts(form: Pick<DisputeForm, "paidAmount" | "clauseText" | "clauseCited">): LetterFactFields & { policy_clause_cited: boolean | null } {
  const clause = clauseOf(form) || null;
  return {
    paid_amount: rupees(form.paidAmount),
    policy_clause_text: clause,
    policy_clause_cited: clause || form.clauseCited === "yes" ? true : form.clauseCited === "no" ? false : null,
  };
}

/** Whether the form's clause and paid amount came with an earlier letter than the one just confirmed, which gives none of its own. */
export function outdatedByLetter(
  form: Pick<DisputeForm, "denialReason" | "deniedAmount">,
  letter: Partial<Pick<DisputeForm, "denialReason" | "deniedAmount" | "clauseText" | "paidAmount">>,
): { clause: boolean; paid: boolean } {
  const reason = form.denialReason.trim();
  const denied = rupees(form.deniedAmount);
  return {
    clause: letter.clauseText === undefined && letter.denialReason !== undefined && reason !== "" && letter.denialReason.trim() !== reason,
    paid: letter.paidAmount === undefined && letter.deniedAmount !== undefined && denied !== null && rupees(letter.deniedAmount) !== denied,
  };
}

/** The saved facts to remove with them, so the case never pairs a new reason with an old clause. */
export function outdatedFacts(saved: readonly ClaimFact[], outdated: { clause: boolean; paid: boolean }): FactKey[] {
  const gone: FactKey[] = [...(outdated.paid ? ["paid_amount" as const] : []), ...(outdated.clause ? ["clause_cited" as const] : [])];
  return gone.filter((key) => factValue(saved, key) !== undefined);
}

/** What a newer letter leaves standing. The amount paid belongs to the refused amount, the clause to the reason: when either
 *  changed, the old value was confirmed for another letter and is not sent for this one. */
export function stillInForce(
  before: Partial<LetterFactFields> & Pick<AppealFacts, "denied_or_deducted_amount" | "denial_reason_raw">,
  now: { denied: number; reason: string; clauseCited: boolean | null },
): LetterFactFields {
  return {
    paid_amount: now.denied === before.denied_or_deducted_amount ? before.paid_amount ?? null : null,
    policy_clause_text: now.clauseCited && now.reason.trim() === before.denial_reason_raw.trim() ? before.policy_clause_text ?? null : null,
  };
}

/** The facts an appeal rests on, as the BimaNyay routes take them. */
export interface AppealFacts extends RejectionFields, LetterFactFields {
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
    ...letterFacts({ paidAmount: f.paidAmount ?? "", clauseText: f.clauseText ?? "", clauseCited: f.clauseCited ?? "unknown" }),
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
  const changed = facts.some((f) => isAppealFact(f.key) && dailyValues(f).length > 1);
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
