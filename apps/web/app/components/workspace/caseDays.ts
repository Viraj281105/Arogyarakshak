// How much of a case's time is left (tests/case_desk.test.ts). Both dates come from the API.
import { parseServerDate } from "./workspaceFormat";

const DAY_MS = 86_400_000;

/** From this many days on, a case is marked as ending soon and is never folded away. */
export const EXPIRING_SOON_DAYS = 14;
/** How many cases the desk lists before "Show all". */
const FIRST_CASES = 6;

export interface CaseDays {
  /** Whole days, a started day counting as one; 0 once the date has passed. */
  left: number;
  /** Part of the case's own period that is left, 0 to 1. */
  share: number;
  soon: boolean;
}

type Dated = { created_at?: string | null; expires_at?: string | null };

/** Null when a date is missing or unreadable: then no ring is drawn, and nothing is guessed. */
export function caseDays(createdAt: string | null | undefined, expiresAt: string | null | undefined, now: number): CaseDays | null {
  const start = createdAt ? parseServerDate(createdAt)?.getTime() : undefined;
  const end = expiresAt ? parseServerDate(expiresAt)?.getTime() : undefined;
  if (start === undefined || end === undefined || end <= start) return null;
  const left = Math.max(0, Math.ceil((end - now) / DAY_MS));
  const share = Math.min(1, Math.max(0, (end - now) / (end - start)));
  return { left, share, soon: left <= EXPIRING_SOON_DAYS };
}

/** The newest cases, plus any that end soon; all of them once asked for. Keeps the API's order. */
export function shownCases<T extends Dated>(cases: readonly T[], now: number, all: boolean): T[] {
  return cases.filter((k, i) => all || i < FIRST_CASES || caseDays(k.created_at, k.expires_at, now)?.soon);
}
