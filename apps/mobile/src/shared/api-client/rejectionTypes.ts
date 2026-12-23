// GENERATED - do not edit; source: packages/api-client/src
/* eslint-disable */
import type { ClaimFact, ClaimFactInput, FactKey } from "./claimFacts";

/**
 * The types of rejection BimaNyay has rules for, and the questions only some of them need (ADR-045). An answer counts
 * only while its question is on the screen: one given for another type is not sent.
 */

export const REJECTION_TYPES = [
  "PED_NON_DISCLOSURE", "WAITING_PERIOD", "ROOM_RENT_CAPPING", "NON_PAYABLE_ITEMS", "MISSING_DOCUMENTS", "DELAYED_INTIMATION", "INVESTIGATION_ONLY",
  "NOT_MEDICALLY_NECESSARY", "EXCLUSION_CLAUSE",
] as const;
export type RejectionType = (typeof REJECTION_TYPES)[number];

export const WAITING_KINDS = ["INITIAL", "SPECIFIC_DISEASE", "PRE_EXISTING"] as const;

/** "unknown" everywhere means the person does not know. The three questions are answered "yes" or "no". */
export interface RejectionAnswers {
  waitingKind: string;
  accident: string;
  declared: string;
  hospitalPapers: string;
}
export type RejectionQuestion = keyof RejectionAnswers;

export const NO_ANSWERS: RejectionAnswers = { waitingKind: "unknown", accident: "unknown", declared: "unknown", hospitalPapers: "unknown" };

export function questionsFor(type: string, answers: RejectionAnswers): RejectionQuestion[] {
  if (type === "MISSING_DOCUMENTS") return ["hospitalPapers"];
  if (type !== "WAITING_PERIOD") return [];
  if (answers.waitingKind === "unknown") return ["waitingKind"];
  return ["waitingKind", answers.waitingKind === "PRE_EXISTING" ? "declared" : "accident"];
}

export interface RejectionFields {
  waiting_period_kind: (typeof WAITING_KINDS)[number] | null;
  treatment_after_accident: boolean | null;
  condition_declared: boolean | null;
  missing_papers_from_hospital: boolean | null;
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
  };
}

const ANSWER_FACTS: readonly [RejectionQuestion, FactKey][] = [
  ["waitingKind", "waiting_period_kind"],
  ["accident", "treatment_after_accident"],
  ["declared", "condition_declared"],
  ["hospitalPapers", "missing_papers_from_hospital"],
];

/** The question a saved fact answers, or undefined for any other fact. */
export const rejectionQuestionOf = (key: FactKey): RejectionQuestion | undefined => ANSWER_FACTS.find(([, k]) => k === key)?.[0];

export function answersFromFacts(facts: readonly ClaimFact[]): RejectionAnswers {
  const answers = { ...NO_ANSWERS };
  for (const [question, key] of ANSWER_FACTS) {
    const value = facts.find((f) => f.key === key)?.value;
    if (value) answers[question] = question === "waitingKind" ? value : value.toLowerCase();
  }
  return answers;
}

/**
 * What to save with the case, and which saved answers the person took back. Answers of another type stay: they are not
 * sent, but a follow-up letter compares with the letter that rested on them.
 */
export function answerChanges(saved: readonly ClaimFact[], type: string, answers: RejectionAnswers): { save: ClaimFactInput[]; remove: FactKey[] } {
  const asked = questionsFor(type, answers);
  const known = asked.filter((q) => answers[q] !== "unknown");
  return {
    save: ANSWER_FACTS.filter(([q]) => known.includes(q)).map(([q, key]) => ({ key, value: answers[q].toUpperCase(), source: "typed" as const })),
    remove: ANSWER_FACTS.filter(([q, key]) => asked.includes(q) && !known.includes(q) && saved.some((f) => f.key === key)).map(([, key]) => key),
  };
}
