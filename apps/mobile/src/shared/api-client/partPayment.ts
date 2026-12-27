// GENERATED - do not edit; source: packages/api-client/src
/* eslint-disable */
import { rupees } from "./claimFacts";
import type { components } from "./generated/schema";

/**
 * A part payment worked out from what the person's policy says (ADR-061, ADR-062). The server does the arithmetic; these are the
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

/** The fields as typed. Empty means not known. */
export interface PolicyText {
  roomLimit: string;
  roomDays: string;
  coPayment: string;
  deductible: string;
  claimLimit: string;
}
export const NO_POLICY: PolicyText = { roomLimit: "", roomDays: "", coPayment: "", deductible: "", claimLimit: "" };

export type PolicyProblem = "ROOM_LIMIT" | "ROOM_DAYS" | "CO_PAYMENT" | "DEDUCTIBLE" | "CLAIM_LIMIT";

const asciiDigits = (s: string): string => s.replace(/[०-९]/g, (d) => String(d.charCodeAt(0) - 0x0966));
const inRupeesOf = (text: string): number | null => rupees(asciiDigits(text).replace(/^\s*(?:₹|rs\.?|inr)/i, "").replace(/\/-\s*$/, ""));
const daysOf = (text: string): number | null => rupees(asciiDigits(text));
const percentOf = (text: string): number | null => rupees(asciiDigits(text).replace(/%\s*$/, ""));
const MOST_RUPEES = 100_000_000;
const usable = (n: number | null, least: number, most: number): boolean => n !== null && n >= least && n <= most;

/** The first field that cannot be used, or null. */
export function policyProblem(text: PolicyText): PolicyProblem | null {
  const co = percentOf(text.coPayment);
  if (text.coPayment.trim() && (co === null || co >= 100)) return "CO_PAYMENT";
  if (text.deductible.trim() && !usable(inRupeesOf(text.deductible), 0, MOST_RUPEES)) return "DEDUCTIBLE";
  if (text.claimLimit.trim() && !usable(inRupeesOf(text.claimLimit), 1, MOST_RUPEES)) return "CLAIM_LIMIT";
  if (!text.roomLimit.trim()) return null;
  if (!usable(inRupeesOf(text.roomLimit), 1, MOST_RUPEES)) return "ROOM_LIMIT";
  return usable(daysOf(text.roomDays), 0.01, 366) ? null : "ROOM_DAYS";
}

/** What to send, or undefined when the person gave nothing to work with. Call only without a `policyProblem`. */
export function readPolicy(text: PolicyText): PolicyCuts | undefined {
  const limit = inRupeesOf(text.roomLimit);
  const coPayment = percentOf(text.coPayment);
  const deductible = inRupeesOf(text.deductible);
  const claimLimit = inRupeesOf(text.claimLimit);
  if ([limit, coPayment, deductible, claimLimit].every((n) => n === null)) return undefined;
  return {
    room_limit_per_day: limit, room_days: limit === null ? null : daysOf(text.roomDays), co_payment_percent: coPayment, deductible, claim_limit: claimLimit,
  };
}

/** What the person wrote for one line: the most the policy pays for it, or how many days a room charge is for. */
export type LineFact = "limit" | "days";
export type LineFacts = Record<string, Partial<Record<LineFact, number>>>;

/** The number typed for one line, null when empty, undefined when it cannot be used. */
export function lineFact(fact: LineFact, text: string): number | null | undefined {
  if (!text.trim()) return null;
  const n = fact === "limit" ? inRupeesOf(text) : daysOf(text);
  return (fact === "limit" ? usable(n, 0, MOST_RUPEES) : usable(n, 0.01, 366)) ? n : undefined;
}

/** One line of the bill, by name, so that it survives an edit of the bill. A second line with the same name gets its own key. */
export function lineKey(lines: readonly Pick<BillLine, "description">[], index: number): string {
  const { description } = lines[index];
  const before = lines.slice(0, index).filter((line) => line.description === description).length;
  return before ? `${description}\n${before + 1}` : description;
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

/** Lines, kinds by description, the days the person confirmed for a room line, and the days of the stay when every room line
 *  that gives them says the same. */
export function billFromAudit(items: readonly AuditedLine[]): { lines: BillLine[]; kinds: Record<string, LineKind>; facts: LineFacts; roomDays: string } {
  const lines: BillLine[] = [];
  const kinds: Record<string, LineKind> = {};
  const facts: LineFacts = {};
  const days = new Set<string>();
  for (const item of items) {
    const description = asciiDigits(item.item_name).replace(/\s+/g, " ").trim().slice(0, MAX_DESCRIPTION_CHARS);
    const kind = KINDS.find((k) => k === item.kind);
    lines.push({ description, amount: item.charged });
    if (kind) kinds[description] = kind;
    if (kind !== "room") continue;
    const answered = item.count?.unit === "day" && item.count.answer ? item.count.answer : undefined;
    if (answered) facts[lineKey(lines, lines.length - 1)] = { days: answered };
    const found = answered?.toString() ?? DAYS.exec(description)?.[1];
    if (found) days.add(found);
  }
  return { lines, kinds, facts, roomDays: days.size === 1 ? [...days][0] : "" };
}

const has = (record: object, key: string): boolean => Object.prototype.hasOwnProperty.call(record, key);

/** The lines with BillNyay's kind, the person's own choice of group, and what they wrote for that one line. */
export function linesToSend(
  lines: readonly BillLine[], kinds: Record<string, LineKind>, groups: Record<string, ChargeGroup>, facts: LineFacts,
): BillLine[] {
  return lines.map(({ description, amount }, i) => ({
    description,
    amount,
    ...(has(kinds, description) && { kind: kinds[description] }),
    ...(has(groups, description) && { group: groups[description] }),
    ...(has(facts, lineKey(lines, i)) && facts[lineKey(lines, i)]),
  }));
}

export const inRupees = (n: number): string =>
  `₹${n.toLocaleString("en-IN", { minimumFractionDigits: Number.isInteger(n) ? 0 : 2, maximumFractionDigits: 2 })}`;

/** One step as a sum: "₹60,000 × ₹15,000 ÷ ₹40,000 = ₹22,500". Every figure in it is on the bill, in the policy or in a step before. */
export function stepSum(calculation: Calculation, index: number, policy: PolicyCuts): string {
  const step = calculation.steps[index];
  const [base, amount] = [inRupees(step.base), inRupees(step.amount)];
  switch (step.rule) {
    case "item_limit":
      return `${base} − ${inRupees(step.base - step.amount)} = ${amount}`;
    case "room_limit": {
      const days = step.days ?? policy.room_days;
      const shared = step.whole_stay ? ` + ${inRupees(step.whole_stay)} × ${days} ÷ ${policy.room_days}` : "";
      return `${base}${shared} − ${inRupees(policy.room_limit_per_day ?? 0)} × ${days} = ${amount}`;
    }
    case "same_share":
      return `${base} × ${inRupees(step.room_cut ?? 0)} ÷ ${inRupees(step.room_charge ?? 0)} = ${amount}`;
    case "claim_limit":
      return `${base} − ${inRupees(policy.claim_limit ?? 0)} = ${amount}`;
    case "co_payment":
      return `${base} × ${policy.co_payment_percent} ÷ 100 = ${amount}`;
    default:
      return amount;
  }
}
