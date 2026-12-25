// GENERATED - do not edit; source: packages/api-client/src
/* eslint-disable */
import type { components } from "./generated/schema";

/** Questions about a bill that need no rate list (ADR-047). Each app has the sentences; the figures in them come from here. */

export type BillChecks = components["schemas"]["BillChecks"];
export type BillFinding = components["schemas"]["BillFinding"];
export type UncheckedPart = "total" | "days";

const day = (iso: string | null | undefined): string => (iso ? iso.split("-").reverse().join("/") : "");

/** What fills the sentence for a finding. */
export function findingValues(finding: BillFinding, money: (amount: number) => string): Record<string, string | number> {
  const first = finding.lines?.[0];
  return {
    item: first?.item_name ?? "",
    count: finding.lines?.length ?? 0,
    each: money(first?.charged ?? 0),
    total: money(finding.lines_total),
    stated: money(finding.stated_total ?? 0),
    difference: money(finding.difference ?? 0),
    billed: finding.days_billed ?? 0,
    possible: finding.days_possible ?? 0,
    admission: day(finding.admission),
    discharge: day(finding.discharge),
    package: finding.package?.item_name ?? "",
  };
}

/** The checks that could not be made for at least one document, each once. */
export const uncheckedParts = (checks: BillChecks | undefined): UncheckedPart[] =>
  (["total", "days"] as const).filter((part) => checks?.not_checked?.some((n) => n.check === part));
