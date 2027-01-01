import type { Translate } from "../../../i18n/format";
import type { components } from "../../../shared/api-client";

export type HouseholdCheckResult = components["schemas"]["HouseholdCheck"];
export type SchemeAnswer = HouseholdCheckResult["schemes"][number];
export type QuestionKey = HouseholdCheckResult["open_questions"][number];
export type YesNo = "unknown" | "yes" | "no";

/** What the person said so far. "unknown" (or an empty state) is never turned into a "no". */
export interface Household {
  location_state: string;
  has_maharashtra_ration_card: YesNo;
  /** Asked only about that card, so a "no" or "I don't know" above clears it. */
  has_antyodaya_ration_card: YesNo;
  in_maharashtra_special_group: YesNo;
  has_member_aged_70_or_above: YesNo;
  is_asha_or_anganwadi_family: YesNo;
  on_pmjay_list: YesNo;
}

export const QUESTION_ORDER: readonly QuestionKey[] = [
  "location_state", "has_maharashtra_ration_card", "has_antyodaya_ration_card", "in_maharashtra_special_group", "has_member_aged_70_or_above", "is_asha_or_anganwadi_family", "on_pmjay_list",
];

export const isKnown = (household: Household, key: QuestionKey): boolean =>
  household[key] !== unknownOf(key);

export const unknownOf = (key: QuestionKey): string => (key === "location_state" ? "" : "unknown");

/** The state to save with the case, or null when it is the one shown already. `chosen` is what the person picked before on this page. */
export const stateToKeep = (value: string, chosen: string, known: string): string | null =>
  value && value !== (chosen || known) ? value : null;

/** The household with one answer changed. */
export function withAnswer(household: Household, key: QuestionKey, value: string): Household {
  const next = { ...household, [key]: value } as Household;
  return key === "has_maharashtra_ration_card" && value !== "yes" ? { ...next, has_antyodaya_ration_card: "unknown" } : next;
}

/** The answer to one question as the person reads it. */
export function answerWords(household: Household, key: QuestionKey, tr: Translate): string {
  if (!isKnown(household, key)) return tr("Not known");
  if (key === "location_state") return tr(household[key]);
  return household[key] === "yes" ? tr("Yes") : tr("No");
}

/** The request body: a fact the person does not know is left out. */
export function checkBody(household: Household): Record<string, string | boolean> {
  return Object.fromEntries(
    QUESTION_ORDER.filter((key) => isKnown(household, key)).map((key) => [key, key === "location_state" ? household[key] : household[key] === "yes"]),
  );
}

export const sameAnswers = (a: Household, b: Household): boolean => QUESTION_ORDER.every((key) => a[key] === b[key]);

/** The one question to show, or null. Before the first check the first unanswered one is asked. */
export function nextQuestion(open: readonly QuestionKey[] | undefined, household: Household, skipped: readonly QuestionKey[]): QuestionKey | null {
  return (open ?? QUESTION_ORDER).find((key) => !isKnown(household, key) && !skipped.includes(key)) ?? null;
}
