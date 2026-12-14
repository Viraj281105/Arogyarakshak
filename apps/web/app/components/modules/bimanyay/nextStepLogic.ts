import type { GrievanceTimelineEvent } from "./types";

/**
 * The one thing to do next, and its date (week plan task 5.6), worked out from the deadlines the server returned.
 *
 * It follows the dates, not only the status the server labelled, so it stays right when the person comes back weeks
 * later: once the insurer's reply window has passed, the step is the next window. It never says the person will win,
 * never calls a missed date "too late to do anything", and tells them to check dates against their own records.
 */
export type NextStepKind = "APPEAL_TO_INSURER" | "BIMA_BHAROSA" | "OMBUDSMAN" | "LIMIT_PASSED";

export interface NextStep {
  kind: NextStepKind;
  /** The date this step is for (YYYY-MM-DD): the end of its window. */
  date: string;
  /** Whole days from today to `date`; negative only for LIMIT_PASSED. */
  daysLeft: number;
}

const ORDER = ["LEVEL_1_GRO", "LEVEL_2_BIMA_BHAROSA", "LEVEL_3_OMBUDSMAN"] as const;
const KIND: Record<(typeof ORDER)[number], NextStepKind> = {
  LEVEL_1_GRO: "APPEAL_TO_INSURER",
  LEVEL_2_BIMA_BHAROSA: "BIMA_BHAROSA",
  LEVEL_3_OMBUDSMAN: "OMBUDSMAN",
};

/** Whole days from `from` to `to`, both YYYY-MM-DD, counted on the calendar (no time zone, no daylight saving). */
export function daysBetween(from: string, to: string): number {
  const a = Date.UTC(+from.slice(0, 4), +from.slice(5, 7) - 1, +from.slice(8, 10));
  const b = Date.UTC(+to.slice(0, 4), +to.slice(5, 7) - 1, +to.slice(8, 10));
  return Math.round((b - a) / 86_400_000);
}

const ISO = /^\d{4}-\d{2}-\d{2}$/;

/** `today` is the person's own calendar date, YYYY-MM-DD. Returns null when there is nothing to base a step on. */
export function nextStep(events: GrievanceTimelineEvent[], today: string): NextStep | null {
  const byTier = new Map(events.filter((e) => ISO.test(e.deadline_date)).map((e) => [e.tier, e]));
  const limit = byTier.get("LEVEL_3_OMBUDSMAN");
  // The one-year limit is the last word: once it has passed, no earlier step is the "next" one.
  if (limit && limit.status !== "COMPLETED" && limit.deadline_date < today) {
    return { kind: "LIMIT_PASSED", date: limit.deadline_date, daysLeft: daysBetween(today, limit.deadline_date) };
  }
  for (const tier of ORDER) {
    const e = byTier.get(tier);
    if (!e || e.status === "COMPLETED") continue;
    if (e.deadline_date >= today) return { kind: KIND[tier], date: e.deadline_date, daysLeft: daysBetween(today, e.deadline_date) };
  }
  return null;
}
