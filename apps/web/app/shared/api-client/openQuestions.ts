// GENERATED - do not edit; source: packages/api-client/src
/* eslint-disable */
import type { DisputeForm, FactKey } from "./claimFacts";
import type { components } from "./generated/schema";
import { changeAnswer, limitIsUnusable, rejectionQuestionOf, type RejectionAnswers } from "./rejectionTypes";

/**
 * Asking only what is missing, one question at a time (ADR-060). The server decides which facts can still change the
 * result; these are the rules web and mobile share for asking them. An answer goes into the form, and the check runs again.
 */

export type OpenQuestion = components["schemas"]["OpenQuestion"];
export type QuestionKey = OpenQuestion["key"];

/** The part of the form a question can fill. */
export interface AskedFacts extends Pick<DisputeForm, "denialCategory" | "replyDate" | "policyAgeYears" | "clauseCited"> {
  fraudAlleged: string;
  rejection: RejectionAnswers;
}

/** What was asked since the last full check. */
export interface Asked {
  answered: readonly QuestionKey[];
  skipped: readonly QuestionKey[];
}
export const NOTHING_ASKED: Asked = { answered: [], skipped: [] };

/** The one question to show. One that was answered or skipped is not repeated, so the questions always end. */
export const currentQuestion = (open: readonly OpenQuestion[] | undefined, asked: Asked): OpenQuestion | null =>
  open?.find((q) => !asked.answered.includes(q.key) && !asked.skipped.includes(q.key)) ?? null;

export function afterAnswer(asked: Asked, form: AskedFacts, key: QuestionKey, value: string): Asked {
  // Another type has other rules, so what was skipped before may matter now.
  if (key === "denial_category" && value !== form.denialCategory) return { answered: [key], skipped: [] };
  return { ...asked, answered: [...asked.answered, key] };
}

export const afterSkip = (asked: Asked, key: QuestionKey): Asked => ({ ...asked, skipped: [...asked.skipped, key] });

/** True while a fact the person was not sure about could still change the result. */
export const stillUnsure = (open: readonly OpenQuestion[] | undefined, asked: Asked): boolean =>
  open?.some((q) => asked.skipped.includes(q.key)) ?? false;

export const askSkippedAgain = (asked: Asked): Asked => ({ ...asked, skipped: [] });

/** The form with the answer in it. */
export function answerForm(form: AskedFacts, key: QuestionKey, value: string): AskedFacts {
  const text = value.trim();
  switch (key) {
    case "denial_category": return { ...form, denialCategory: text };
    case "insurer_letter_date": return { ...form, replyDate: text };
    case "policy_age_years": return { ...form, policyAgeYears: text };
    case "fraud_alleged": return { ...form, fraudAlleged: text };
    case "policy_clause_cited": return { ...form, clauseCited: text };
    default: {
      const question = rejectionQuestionOf(key as FactKey);
      return question ? { ...form, rejection: changeAnswer(form.rejection, question, text) } : form;
    }
  }
}

export const questionInput = (key: QuestionKey): "date" | "number" | "choice" =>
  key === "insurer_letter_date" ? "date" : key === "policy_age_years" || key === "policy_limit_value" ? "number" : "choice";

export type AnswerProblem = "DATE" | "YEARS" | "LIMIT";

/** Why a typed answer cannot be used, or null. `today` is the person's own day, YYYY-MM-DD. */
export function answerProblem(form: AskedFacts, key: QuestionKey, value: string, today: string): AnswerProblem | null {
  const text = value.trim();
  if (key === "insurer_letter_date") {
    const real = /^\d{4}-\d{2}-\d{2}$/.test(text) && !Number.isNaN(Date.parse(text)) && new Date(text).toISOString().slice(0, 10) === text;
    return real && text <= today ? null : "DATE";
  }
  if (key === "policy_age_years") return /^\d{1,3}(\.\d+)?$/.test(text) && Number(text) > 0 && Number(text) <= 100 ? null : "YEARS";
  if (key === "policy_limit_value") return text && !limitIsUnusable(answerForm(form, key, text).rejection) ? null : "LIMIT";
  return null;
}
