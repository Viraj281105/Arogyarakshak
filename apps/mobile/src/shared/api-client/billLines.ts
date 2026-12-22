// GENERATED - do not edit; source: packages/api-client/src
/* eslint-disable */
import type { components } from "./generated/schema";

/** Choosing which CGHS row a bill line means, when the list has several that may fit. Shared by web and mobile. */

export type CghsRow = components["schemas"]["CghsRow"];

/** The saved answer when no offered row fits. */
export const NONE_FITS = "NONE";

export const billLinePaths = {
  cghsRow: (caseId: string, lineId: string) =>
    `/api/v1/billnyay/cases/${encodeURIComponent(caseId)}/lines/${encodeURIComponent(lineId)}/cghs-row`,
} as const;

interface ChoosableLine {
  candidates?: CghsRow[];
  choice?: string | null;
}

/** Lines with rows to choose from and no answer yet. */
export const linesToChoose = <T extends ChoosableLine>(lines: T[]): T[] =>
  lines.filter((line) => (line.candidates?.length ?? 0) > 0 && !line.choice);
