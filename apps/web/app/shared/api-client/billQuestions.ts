// GENERATED - do not edit; source: packages/api-client/src
/* eslint-disable */
import type { components } from "./generated/schema";
import { findingValues, type BillChecks, type BillFinding } from "./billChecks";
import { packageValues, type PackageView } from "./packages";

/** The points a person can put in the letter to the hospital (ADR-054). The server makes the list and its order; each app has the sentences. */

export type BillQuestion = components["schemas"]["BillQuestion"];
export type PointKind = "overcharged" | "bundled" | "not_benchmarked" | "package" | BillFinding["kind"];
/** What the person ticked or unticked. A point not in it is ticked when it is suggested. */
export type Ticks = Record<string, boolean>;

interface AuditedLine {
  item_name: string;
  charged: number;
  cghs_benchmark?: number | null;
  benchmarked: boolean;
  status: string;
}

interface AuditedBill {
  audit_items: AuditedLine[];
  bill_checks?: BillChecks;
  packages?: PackageView[];
}

export interface Point {
  kind: PointKind;
  /** The name on the bill; empty for the total of the bill. */
  title: string;
  /** What fills the sentences; `amount` is the money the point is about. */
  values: Record<string, string | number>;
  /** The lines to show under it: none when the title and the sentence already say it. */
  lines: NonNullable<BillFinding["lines"]>;
  document?: string | null;
}

export const isTicked = (question: BillQuestion, ticks: Ticks): boolean => ticks[question.id] ?? question.suggested;

export const tickedIds = (questions: BillQuestion[] | undefined, ticks: Ticks): string[] =>
  (questions ?? []).filter((q) => isTicked(q, ticks)).map((q) => q.id);

export function describePoint(question: BillQuestion, bill: AuditedBill, money: (amount: number) => string): Point {
  const amount = money(question.amount);
  if (question.about === "finding") {
    const finding = bill.bill_checks!.findings![question.index];
    const values = findingValues(finding, money);
    const all = finding.lines ?? [];
    const lines = finding.package || (all.length > 1 && finding.kind !== "repeated_line") ? all : [];
    return { kind: finding.kind, title: String(values.package || values.item), values: { ...values, amount }, lines, document: finding.document };
  }
  if (question.about === "package") {
    const view = bill.packages![question.index];
    return { kind: "package", title: view.operations.map((o) => o.item_name).join(", "), values: { ...packageValues(view, money), amount }, lines: [] };
  }
  const line = bill.audit_items[question.index];
  return {
    kind: line.status as PointKind,
    title: line.item_name,
    values: { charged: money(line.charged), reference: money(line.cghs_benchmark ?? 0), amount },
    lines: [],
  };
}

/** Every line in one of three groups, the biggest charge first. */
export function groupLines<T extends AuditedLine>(lines: T[]): { above: T[]; within: T[]; notCompared: T[] } {
  const groups: { above: T[]; within: T[]; notCompared: T[] } = { above: [], within: [], notCompared: [] };
  for (const line of [...lines].sort((a, b) => b.charged - a.charged)) {
    const compared = line.benchmarked && typeof line.cghs_benchmark === "number";
    groups[!compared ? "notCompared" : line.status === "within_benchmark" ? "within" : "above"].push(line);
  }
  return groups;
}
