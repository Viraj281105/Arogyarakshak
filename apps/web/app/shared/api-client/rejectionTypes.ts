// GENERATED - do not edit; source: packages/api-client/src
/* eslint-disable */
import type { ClaimFact, ClaimFactInput, FactKey } from "./claimFacts";

/**
 * The types of rejection BimaNyay has rules for, and the questions only some of them need (ADR-045, ADR-046). An answer counts
 * only while its question is on the screen: one given for another type is not sent.
 */

export const REJECTION_TYPES = [
  "PED_NON_DISCLOSURE", "WAITING_PERIOD", "ROOM_RENT_CAPPING", "NON_PAYABLE_ITEMS", "MISSING_DOCUMENTS", "DELAYED_INTIMATION", "INVESTIGATION_ONLY",
  "NOT_MEDICALLY_NECESSARY", "EXCLUSION_CLAUSE", "SUB_LIMIT_OR_COPAY", "REASONABLE_CHARGES", "CASHLESS_REFUSED",
] as const;
export type RejectionType = (typeof REJECTION_TYPES)[number];

export const WAITING_KINDS = ["INITIAL", "SPECIFIC_DISEASE", "PRE_EXISTING"] as const;

export const LIMIT_KINDS = ["SUB_LIMIT", "CO_PAYMENT"] as const;

/** "unknown" everywhere means the person does not know. The limit is a number as typed; the rest are "yes" or "no". */
export interface RejectionAnswers {
  waitingKind: string;
  accident: string;
  declared: string;
  hospitalPapers: string;
  limitKind: string;
  limitValue: string;
  limitOnly: string;
  repaymentSent: string;
}
export type RejectionQuestion = keyof RejectionAnswers;

export const NO_ANSWERS: RejectionAnswers = {
  waitingKind: "unknown", accident: "unknown", declared: "unknown", hospitalPapers: "unknown",
  limitKind: "unknown", limitValue: "unknown", limitOnly: "unknown", repaymentSent: "unknown",
};

export function questionsFor(type: string, answers: RejectionAnswers): RejectionQuestion[] {
  if (type === "MISSING_DOCUMENTS") return ["hospitalPapers"];
  if (type === "CASHLESS_REFUSED") return ["repaymentSent"];
  if (type === "SUB_LIMIT_OR_COPAY") return answers.limitKind === "unknown" ? ["limitKind"] : ["limitKind", "limitValue", "limitOnly"];
  if (type !== "WAITING_PERIOD") return [];
  if (answers.waitingKind === "unknown") return ["waitingKind"];
  return ["waitingKind", answers.waitingKind === "PRE_EXISTING" ? "declared" : "accident"];
}

/** One answer changed. A new kind of limit forgets the number: rupees are not percent. */
export function changeAnswer(answers: RejectionAnswers, question: RejectionQuestion, value: string): RejectionAnswers {
  const next = { ...answers, [question]: value.trim() ? value : "unknown" };
  return question === "limitKind" && value !== answers.limitKind ? { ...next, limitValue: "unknown" } : next;
}

/** The limit as a number, or null when it is not known or cannot be a real one. */
function limitNumber(answers: RejectionAnswers): number | null {
  const text = answers.limitValue.replace(/[,\s]/g, "");
  const value = /^\d{1,9}(\.\d{1,2})?$/.test(text) ? Number(text) : 0;
  return value > 0 && (answers.limitKind !== "CO_PAYMENT" || value <= 100) ? value : null;
}

/** Something was typed as the limit, and it cannot be one. */
export const limitIsUnusable = (answers: RejectionAnswers): boolean => answers.limitValue !== "unknown" && limitNumber(answers) === null;

export interface RejectionFields {
  waiting_period_kind: (typeof WAITING_KINDS)[number] | null;
  treatment_after_accident: boolean | null;
  condition_declared: boolean | null;
  missing_papers_from_hospital: boolean | null;
  policy_limit_kind: (typeof LIMIT_KINDS)[number] | null;
  policy_limit_value: number | null;
  limit_is_only_reason: boolean | null;
  repayment_claim_sent: boolean | null;
}

/** The answers as the BimaNyay routes take them. */
export function rejectionFields(type: string, answers: RejectionAnswers): RejectionFields {
  const asked = questionsFor(type, answers);
  const yesNo = (q: RejectionQuestion) => (!asked.includes(q) || answers[q] === "unknown" ? null : answers[q] === "yes");
  return {
    waiting_period_kind: (asked.includes("waitingKind") && WAITING_KINDS.find((kind) => kind === answers.waitingKind)) || null,
    treatment_after_accident: yesNo("accident"),
    condition_declared: yesNo("declared"),
    missing_papers_from_hospital: yesNo("hospitalPapers"),
    policy_limit_kind: (asked.includes("limitKind") && LIMIT_KINDS.find((kind) => kind === answers.limitKind)) || null,
    policy_limit_value: asked.includes("limitValue") ? limitNumber(answers) : null,
    limit_is_only_reason: yesNo("limitOnly"),
    repayment_claim_sent: yesNo("repaymentSent"),
  };
}

/** The answers behind a request that was already sent. */
export function answersFromFields(f: Partial<RejectionFields>): RejectionAnswers {
  const yesNo = (value: boolean | null | undefined) => (value === true ? "yes" : value === false ? "no" : "unknown");
  return {
    waitingKind: f.waiting_period_kind ?? "unknown",
    accident: yesNo(f.treatment_after_accident),
    declared: yesNo(f.condition_declared),
    hospitalPapers: yesNo(f.missing_papers_from_hospital),
    limitKind: f.policy_limit_kind ?? "unknown",
    limitValue: f.policy_limit_value == null ? "unknown" : String(f.policy_limit_value),
    limitOnly: yesNo(f.limit_is_only_reason),
    repaymentSent: yesNo(f.repayment_claim_sent),
  };
}

const ANSWER_FACTS: readonly [RejectionQuestion, FactKey][] = [
  ["waitingKind", "waiting_period_kind"],
  ["accident", "treatment_after_accident"],
  ["declared", "condition_declared"],
  ["hospitalPapers", "missing_papers_from_hospital"],
  ["limitKind", "policy_limit_kind"],
  ["limitValue", "policy_limit_value"],
  ["limitOnly", "limit_is_only_reason"],
  ["repaymentSent", "repayment_claim_sent"],
];
/** Stored and sent as they are; the other answers are yes or no. */
const NOT_YES_NO: readonly RejectionQuestion[] = ["waitingKind", "limitKind", "limitValue"];

/** The question a saved fact answers, or undefined for any other fact. */
export const rejectionQuestionOf = (key: FactKey): RejectionQuestion | undefined => ANSWER_FACTS.find(([, k]) => k === key)?.[0];

export function answersFromFacts(facts: readonly ClaimFact[]): RejectionAnswers {
  const answers = { ...NO_ANSWERS };
  for (const [question, key] of ANSWER_FACTS) {
    const value = facts.find((f) => f.key === key)?.value;
    if (value) answers[question] = NOT_YES_NO.includes(question) ? value : value.toLowerCase();
  }
  return answers;
}

/**
 * What to save with the case, and which saved answers the person took back. Answers of another type stay: they are not
 * sent, but a follow-up letter compares with the letter that rested on them.
 */
export function answerChanges(saved: readonly ClaimFact[], type: string, answers: RejectionAnswers): { save: ClaimFactInput[]; remove: FactKey[] } {
  const asked = questionsFor(type, answers);
  const known = asked.filter((q) => (q === "limitValue" ? limitNumber(answers) !== null : answers[q] !== "unknown"));
  const stored = (q: RejectionQuestion) => (q === "limitValue" ? String(limitNumber(answers)) : answers[q].toUpperCase());
  return {
    save: ANSWER_FACTS.filter(([q]) => known.includes(q)).map(([q, key]) => ({ key, value: stored(q), source: "typed" as const })),
    remove: ANSWER_FACTS.filter(([q, key]) => asked.includes(q) && !known.includes(q) && saved.some((f) => f.key === key)).map(([, key]) => key),
  };
}
