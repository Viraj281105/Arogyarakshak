// GENERATED - do not edit; source: packages/api-client/src
/* eslint-disable */
import type { components } from "./generated/schema";

/** What the person can settle about a bill line: which CGHS row it means, and how many visits or days it covers. Shared by web and mobile. */

export type CghsRow = components["schemas"]["CghsRow"];
/** What one kind of charge adds up to on a bill (ADR-048). */
export type KindTotal = components["schemas"]["KindTotal"];
export type LineKind = KindTotal["kind"];
export type LineCount = components["schemas"]["LineCount"];

/** The saved answer when no offered row fits. */
export const NONE_FITS = "NONE";

export const billLinePaths = {
  cghsRow: (caseId: string, lineId: string) =>
    `/api/v1/billnyay/cases/${encodeURIComponent(caseId)}/lines/${encodeURIComponent(lineId)}/cghs-row`,
  count: (caseId: string, lineId: string) =>
    `/api/v1/billnyay/cases/${encodeURIComponent(caseId)}/lines/${encodeURIComponent(lineId)}/count`,
} as const;

interface ChoosableLine {
  candidates?: CghsRow[];
  choice?: string | null;
}

/** Lines with rows to choose from and no answer yet. */
export const linesToChoose = <T extends ChoosableLine>(lines: T[]): T[] =>
  lines.filter((line) => (line.candidates?.length ?? 0) > 0 && !line.choice);

/** Lines whose rate needs a number the bill does not state, and the person has not given yet. */
export const linesToCount = <T extends { count?: LineCount | null }>(lines: T[]): T[] =>
  lines.filter((line) => line.count && !line.count.answer);

/** The whole number typed, or null when it is not one from 1 to `most`. Devanagari digits count. */
export function readCount(text: string, most: number): number | null {
  const digits = text.trim().replace(/[०-९]/g, (d) => String(d.charCodeAt(0) - 0x966));
  const n = /^\d{1,4}$/.test(digits) ? Number(digits) : 0;
  return n >= 1 && n <= most ? n : null;
}
