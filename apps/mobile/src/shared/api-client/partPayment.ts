// GENERATED - do not edit; source: packages/api-client/src
/* eslint-disable */
import { rupees } from "./claimFacts";
import type { components } from "./generated/schema";

/**
 * A part payment worked out from what the person's policy says (ADR-061). The server does the arithmetic; these are the
 * rules web and mobile share for what is sent and for writing each step as a sum. Nothing here is guessed or stored.
 */

export type BillLine = components["schemas"]["BillLine"];
export type DeductionResult = components["schemas"]["DeductionMatchResult"];
export type Calculation = components["schemas"]["Calculation"];
export type PolicyCuts = components["schemas"]["PolicyCuts"];
export type ChargeGroup = NonNullable<BillLine["group"]>;
type LineKind = NonNullable<BillLine["kind"]>;

/** The order the choices are shown in. */
export const CHARGE_GROUPS: readonly ChargeGroup[] = ["room", "related", "medicines", "other"];

/** The three fields as typed. Empty means not known. */
export interface PolicyText {
  roomLimit: string;
  roomDays: string;
  coPayment: string;
}
export const NO_POLICY: PolicyText = { roomLimit: "", roomDays: "", coPayment: "" };

export type PolicyProblem = "ROOM_LIMIT" | "ROOM_DAYS" | "CO_PAYMENT";

const asciiDigits = (s: string): string => s.replace(/[०-९]/g, (d) => String(d.charCodeAt(0) - 0x0966));
const inRupeesOf = (text: string): number | null => rupees(asciiDigits(text).replace(/^\s*(?:₹|rs\.?|inr)/i, "").replace(/\/-\s*$/, ""));
const daysOf = (text: string): number | null => rupees(asciiDigits(text));
const percentOf = (text: string): number | null => rupees(asciiDigits(text).replace(/%\s*$/, ""));
const usable = (n: number | null, least: number, most: number): boolean => n !== null && n >= least && n <= most;

/** The first field that cannot be used, or null. */
export function policyProblem(text: PolicyText): PolicyProblem | null {
  const co = percentOf(text.coPayment);
  if (text.coPayment.trim() && (co === null || co >= 100)) return "CO_PAYMENT";
  if (!text.roomLimit.trim()) return null;
  if (!usable(inRupeesOf(text.roomLimit), 1, 100_000_000)) return "ROOM_LIMIT";
  return usable(daysOf(text.roomDays), 0.01, 366) ? null : "ROOM_DAYS";
}

/** What to send, or undefined when the person gave nothing to work with. Call only without a `policyProblem`. */
export function readPolicy(text: PolicyText): PolicyCuts | undefined {
  const limit = inRupeesOf(text.roomLimit);
  const coPayment = percentOf(text.coPayment);
  if (limit === null && coPayment === null) return undefined;
  return { room_limit_per_day: limit, room_days: limit === null ? null : daysOf(text.roomDays), co_payment_percent: coPayment };
}

/** The part of a BillNyay audit line that is used here. */
interface AuditedLine {
  item_name: string;
  charged: number;
  kind?: string;
  count?: { unit: string; answer?: number | null } | null;
}

const KINDS: readonly LineKind[] = ["room", "doctor", "treatment", "tests", "medicines", "supplies", "implants", "fees", "unsorted"];
const DAYS = /\b(\d{1,3})\s*(?:days?\b|दिन|दिवस)/i;
const MAX_DESCRIPTION_CHARS = 200;

/** Lines, kinds by description, and the days in the room when every room line that gives them says the same. */
export function billFromAudit(items: readonly AuditedLine[]): { lines: BillLine[]; kinds: Record<string, LineKind>; roomDays: string } {
  const lines: BillLine[] = [];
  const kinds: Record<string, LineKind> = {};
  const days = new Set<string>();
  for (const item of items) {
    const description = asciiDigits(item.item_name).replace(/\s+/g, " ").trim().slice(0, MAX_DESCRIPTION_CHARS);
    const kind = KINDS.find((k) => k === item.kind);
    lines.push({ description, amount: item.charged });
    if (kind) kinds[description] = kind;
    if (kind !== "room") continue;
    const answered = item.count?.unit === "day" && item.count.answer ? String(item.count.answer) : undefined;
    const found = answered ?? DAYS.exec(description)?.[1];
    if (found) days.add(found);
  }
  return { lines, kinds, roomDays: days.size === 1 ? [...days][0] : "" };
}

const has = (record: object, key: string): boolean => Object.prototype.hasOwnProperty.call(record, key);

/** The lines with BillNyay's kind and the person's own choice, both kept by description so that they survive an edit of the bill. */
export function linesToSend(lines: readonly BillLine[], kinds: Record<string, LineKind>, groups: Record<string, ChargeGroup>): BillLine[] {
  return lines.map(({ description, amount }) => ({
    description,
    amount,
    ...(has(kinds, description) && { kind: kinds[description] }),
    ...(has(groups, description) && { group: groups[description] }),
  }));
}

export const inRupees = (n: number): string =>
  `₹${n.toLocaleString("en-IN", { minimumFractionDigits: Number.isInteger(n) ? 0 : 2, maximumFractionDigits: 2 })}`;

/** One step as a sum: "₹60,000 × ₹15,000 ÷ ₹40,000 = ₹22,500". */
export function stepSum(calculation: Calculation, index: number, policy: PolicyCuts): string {
  const step = calculation.steps[index];
  const [base, amount] = [inRupees(step.base), inRupees(step.amount)];
  const room = calculation.steps.find((s) => s.rule === "room_limit");
  if (step.rule === "room_limit") return `${base} − ${inRupees(policy.room_limit_per_day ?? 0)} × ${policy.room_days} = ${amount}`;
  if (step.rule === "same_share" && room) return `${base} × ${inRupees(room.amount)} ÷ ${inRupees(room.base)} = ${amount}`;
  if (step.rule === "co_payment") return `${base} × ${policy.co_payment_percent} ÷ 100 = ${amount}`;
  return amount;
}
