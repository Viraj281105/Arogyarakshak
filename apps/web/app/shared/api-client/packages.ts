// GENERATED - do not edit; source: packages/api-client/src
/* eslint-disable */
import type { components } from "./generated/schema";

/** An operation and what was billed beside it (ADR-050). Each app has the sentences; which one fits and its figures come from here. */

export type PackageView = components["schemas"]["PackageView"];
export type PackagePlace = components["schemas"]["PackageGroup"]["place"];
export type PackageResult = "above" | "within" | "longer_stay" | "count_missing" | "lines_unclear";

export const packageResult = (view: PackageView): PackageResult => view.no_comparison ?? (view.difference ? "above" : "within");

/** What fills the sentences. */
export function packageValues(view: PackageView, money: (amount: number) => string): Record<string, string | number> {
  return {
    billed: money(view.billed),
    reference: money(view.reference ?? 0),
    difference: money(view.difference ?? 0),
    days: view.days_covered,
    stayed: view.days_stayed ?? 0,
  };
}
