// GENERATED - do not edit; source: packages/api-client/src
/* eslint-disable */
import type { ClaimFactInput, FactKey } from "./claimFacts";
import type { components } from "./generated/schema";
import { changeAnswer, NO_ANSWERS, questionsFor, rejectionQuestionOf, type RejectionAnswers, type RejectionQuestion } from "./rejectionTypes";

/**
 * Answers the rejection letter seems to give to the questions the rules ask (ADR-059). The reader only proposes. An answer is
 * used once the person said it is right, and only while the type they agreed to asks for it. These are the rules web and
 * mobile share; each app only draws them.
 */

export type LetterAnswers = components["schemas"]["LetterAnswers"];
type AnswerKey = keyof LetterAnswers;

export interface AnswerRow {
  key: AnswerKey;
  /** The question on the form this answers; null for the allegation of fraud, which is asked for every type. */
  question: RejectionQuestion | null;
  value: string;
  /** The letter's own sentence. */
  quote: string;
  /** What the person said: right, wrong, or nothing yet. */
  accepted: boolean | null;
}

const ORDER: readonly AnswerKey[] = ["waiting_period_kind", "policy_limit_kind", "policy_limit_value", "missing_papers_from_hospital", "fraud_alleged"];

export function answerRows(answers: LetterAnswers | undefined): AnswerRow[] {
  return ORDER.flatMap((key) => {
    const fact = answers?.[key];
    if (fact?.state !== "found" || !fact.value) return [];
    return [{ key, question: rejectionQuestionOf(key as FactKey) ?? null, value: fact.value, quote: fact.quote ?? "", accepted: null }];
  });
}

export const decide = (row: AnswerRow, accepted: boolean): AnswerRow => ({ ...row, accepted });

/** As the form holds it: yes and no in small letters, everything else as it is. */
const formValue = (value: string) => (value === "YES" ? "yes" : value);

function collected(rows: readonly AnswerRow[]): Partial<RejectionAnswers> {
  const answers: Partial<RejectionAnswers> = {};
  for (const row of rows) if (row.question && row.accepted) answers[row.question] = formValue(row.value);
  return answers;
}

/** The answers to put in front of the person for the type they agreed to. The size of a limit waits for its kind. */
export function shownAnswers(rows: readonly AnswerRow[], type: string | null): AnswerRow[] {
  const asked = questionsFor(type ?? "", { ...NO_ANSWERS, ...collected(rows) });
  return rows.filter((row) => row.question === null || asked.includes(row.question));
}

export const answersPending = (rows: readonly AnswerRow[], type: string | null): number =>
  shownAnswers(rows, type).filter((row) => row.accepted === null).length;

export interface AcceptedAnswers {
  answers: Partial<RejectionAnswers>;
  /** Only ever "yes": a letter that does not mention fraud does not say there is none. */
  fraudAlleged?: "yes";
  /** To keep with the case. Whether fraud was alleged is not kept (ADR-041). */
  facts: ClaimFactInput[];
}

/** The form's answers with the accepted ones filled in. A new kind of limit forgets the old number. */
export function fillAnswers(now: RejectionAnswers, accepted: Partial<RejectionAnswers>): RejectionAnswers {
  const { limitValue, ...rest } = accepted;
  const filled = Object.entries(rest).reduce((all, [question, value]) => changeAnswer(all, question as RejectionQuestion, value), now);
  return limitValue ? changeAnswer(filled, "limitValue", limitValue) : filled;
}

/** The size of the limit as the check screens show it: percent for a co-payment, rupees for a sub-limit. */
export function limitInWords(rows: readonly AnswerRow[], value: string): string {
  const percent = rows.some((row) => row.key === "policy_limit_kind" && row.value === "CO_PAYMENT");
  return percent ? `${value}%` : `₹${Number(value).toLocaleString("en-IN")}`;
}

/** The only way a proposed answer leaves the check screen. */
export function acceptedAnswers(rows: readonly AnswerRow[], type: string | null): AcceptedAnswers {
  const right = shownAnswers(rows, type).filter((row) => row.accepted);
  return {
    answers: collected(right),
    ...(right.some((row) => row.question === null) ? { fraudAlleged: "yes" as const } : {}),
    facts: right.filter((row) => row.question).map((row) => ({ key: row.key as FactKey, value: row.value, source: "insurer_letter" as const })),
  };
}
