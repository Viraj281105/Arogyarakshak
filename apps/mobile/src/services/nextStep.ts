import type { GrievanceTimelineEvent } from '../api/types';

/**
 * The one thing to do next, and its date, worked out from the deadlines the server returned (week plan 5.6; the web
 * app has the same rule in nextStepLogic.ts). It follows the dates, not only the status the server labelled, so it
 * stays right when the person comes back weeks later. It never says the person will win and never calls a missed date
 * "too late to do anything".
 */
export type NextStepKind = 'APPEAL_TO_INSURER' | 'BIMA_BHAROSA' | 'OMBUDSMAN' | 'LIMIT_PASSED';

export interface NextStep {
  kind: NextStepKind;
  /** YYYY-MM-DD: the end of this step's window. */
  date: string;
  /** Whole calendar days from today; negative only for LIMIT_PASSED. */
  daysLeft: number;
}

const ORDER = ['LEVEL_1_GRO', 'LEVEL_2_BIMA_BHAROSA', 'LEVEL_3_OMBUDSMAN'] as const;
const KIND: Record<(typeof ORDER)[number], NextStepKind> = {
  LEVEL_1_GRO: 'APPEAL_TO_INSURER',
  LEVEL_2_BIMA_BHAROSA: 'BIMA_BHAROSA',
  LEVEL_3_OMBUDSMAN: 'OMBUDSMAN',
};
const ISO = /^\d{4}-\d{2}-\d{2}$/;

/** Whole days from `from` to `to`, both YYYY-MM-DD, counted on the calendar (no time zone, no daylight saving). */
export function daysBetween(from: string, to: string): number {
  const a = Date.UTC(+from.slice(0, 4), +from.slice(5, 7) - 1, +from.slice(8, 10));
  const b = Date.UTC(+to.slice(0, 4), +to.slice(5, 7) - 1, +to.slice(8, 10));
  return Math.round((b - a) / 86_400_000);
}

/** `today` is the person's own calendar date, YYYY-MM-DD. Null when there is nothing to base a step on. */
export function nextStep(events: GrievanceTimelineEvent[], today: string): NextStep | null {
  const byTier = new Map(events.filter((e) => ISO.test(e.deadline_date)).map((e) => [e.tier, e]));
  const limit = byTier.get('LEVEL_3_OMBUDSMAN');
  if (limit && limit.status !== 'COMPLETED' && limit.deadline_date < today) {
    return { kind: 'LIMIT_PASSED', date: limit.deadline_date, daysLeft: daysBetween(today, limit.deadline_date) };
  }
  for (const tier of ORDER) {
    const e = byTier.get(tier);
    if (!e || e.status === 'COMPLETED') continue;
    if (e.deadline_date >= today) return { kind: KIND[tier], date: e.deadline_date, daysLeft: daysBetween(today, e.deadline_date) };
  }
  return null;
}
