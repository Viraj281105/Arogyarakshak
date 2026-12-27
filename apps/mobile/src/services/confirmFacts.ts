import type { components } from '../shared/api-client';
import { REJECTION_TYPES, type AcceptedAnswers, type ClaimFactInput } from '../shared/api-client';
import { msg } from '../translations/tr';
import type { DenialLetterRead } from './denialLetter';

/**
 * The rules of the "check what we read" screen (docs/design/denial-letter-confirm.md, ADR-038)
 *
 * This is the web app's apps/web/app/lib/confirmFacts.ts with only the three import lines changed; the rules must
 * not differ between the two apps. tests/denial_letter_confirm.test.ts fails if the two drift apart.
 *
 * The reader only PROPOSES facts. A proposed value reaches the BimaNyay form only from a row the person has
 * confirmed (ticked it, or edited it, or chose among the unclear candidates, or typed it themselves). Opening
 * the screen confirms nothing and there is no "confirm all". This module holds those rules as plain functions
 * so they can be tested without a browser; the component only draws what these return.
 */

export type LetterFact = components["schemas"]["LetterFact"];
export type FactName = keyof DenialLetterRead["facts"];

/** The fields of the form a confirmed row can fill. */
export interface FormPatch {
  policyNumber?: string;
  insurerName?: string;
  claimNumber?: string;
  replyDate?: string;
  claimedAmount?: string;
  paidAmount?: string;
  deniedAmount?: string;
  denialReason?: string;
  /** The letter cites a clause: only ever "yes", never "no" (not finding a clause is not a finding that there is none). */
  clauseCited?: "yes";
  clauseText?: string;
  denialCategory?: string;
}

/** What the check screen gives the form: the confirmed rows and the accepted answers. */
export type ConfirmedLetter = FormPatch & Omit<AcceptedAnswers, "facts">;

/** How many values were added. The clause and the "yes" that goes with it are one. */
export function confirmedTotal(letter: ConfirmedLetter): number {
  const { answers, ...rest } = letter;
  return Object.keys(rest).filter((key) => key !== "clauseCited").length + Object.keys(answers).length;
}

export type RowKind = "text" | "date" | "amount" | "long";

export interface RowSpec {
  field: FactName;
  kind: RowKind;
  /** The form field a confirmed value fills. */
  target: Exclude<keyof FormPatch, "clauseCited" | "denialCategory">;
  /** Left empty without comment when the letter does not give it. */
  optional: boolean;
}

/** In the order the letter usually gives them. */
export const ROWS: readonly RowSpec[] = [
  { field: "insurer_name", kind: "text", target: "insurerName", optional: false },
  { field: "policy_number", kind: "text", target: "policyNumber", optional: false },
  { field: "claim_number", kind: "text", target: "claimNumber", optional: true },
  { field: "letter_date", kind: "date", target: "replyDate", optional: true },
  { field: "claimed_amount", kind: "amount", target: "claimedAmount", optional: false },
  { field: "paid_amount", kind: "amount", target: "paidAmount", optional: true },
  { field: "denied_amount", kind: "amount", target: "deniedAmount", optional: false },
  { field: "stated_reason", kind: "long", target: "denialReason", optional: false },
  { field: "clause_cited", kind: "text", target: "clauseText", optional: true },
];

export const TYPED = "__typed__";

export interface RowState {
  spec: RowSpec;
  fact: LetterFact;
  /** What the form would receive: the proposal, an edit, a chosen candidate or typed text. */
  value: string;
  /** For an unclear fact: the chosen candidate, TYPED, or null while nothing is chosen. */
  choice: string | null;
  /** The person ticked "this is correct", edited the value or chose among candidates. */
  confirmed: boolean;
}

export type RowStatus =
  /** Nothing to do: confirmed, filled in by the person, or nothing to fill. */
  | "done"
  /** A proposed value is waiting for the person (found and not yet ticked or edited; unclear and not chosen). */
  | "needs_action"
  /** The value cannot be used as it stands (a future date, a non-number). */
  | "problem"
  /** Nothing was found and nothing typed: fine, the form is filled in by hand. */
  | "empty";

export function initialRows(facts: DenialLetterRead["facts"]): RowState[] {
  return ROWS.map((spec) => {
    // The API may leave a field out; treat that exactly like "not found".
    const fact: LetterFact = facts[spec.field] ?? { state: "not_found", source: "rules" };
    return { spec, fact, value: fact.state === "found" ? (fact.value ?? "") : "", choice: null, confirmed: false };
  });
}

/**
 * The rows for a letter. When the letter has several sentences that may be the reason, the person picks one: the
 * reader's own pick is right only about half the time, so it is not shown as the answer. One sentence is proposed
 * for a tick like any other fact. A server that sends no options behaves as before.
 */
export function letterRows(read: DenialLetterRead): RowState[] {
  const texts = (read.reason_options ?? []).map((o) => o.text);
  const reason = read.facts.stated_reason;
  const source = reason?.source ?? "rules";
  let fact = reason;
  if (texts.length > 1) fact = { state: "unclear", value: null, quote: null, candidates: texts, source };
  else if (texts.length === 1 && reason?.state !== "found") fact = { state: "found", value: texts[0], quote: texts[0], candidates: [], source };
  return initialRows({ ...read.facts, stated_reason: fact });
}

const ISO_DATE = /^(\d{4})-(\d{2})-(\d{2})$/;

/** The reason a date cannot be used, or null. `today` is an ISO date. */
export function dateProblem(value: string, today: string): string | null {
  const m = ISO_DATE.exec(value.trim());
  if (!m) return msg("Enter a real date.");
  const d = new Date(`${value}T00:00:00Z`);
  if (Number.isNaN(d.getTime()) || d.toISOString().slice(0, 10) !== value) return msg("Enter a real date.");
  if (value > today) return msg("The date of the letter cannot be in the future.");
  return null;
}

/** True when the date is more than a year before `today`: allowed, but worth a warning. */
export function dateIsOverAYearOld(value: string, today: string): boolean {
  const limit = new Date(`${today}T00:00:00Z`);
  limit.setUTCFullYear(limit.getUTCFullYear() - 1);
  return value < limit.toISOString().slice(0, 10);
}

export function amountProblem(value: string): string | null {
  const v = value.trim();
  return /^\d+(\.\d{1,2})?$/.test(v) ? null : msg("Enter the amount as a number, for example 125000.");
}

/** The reason this row's current value cannot be used, or null. */
export function rowProblem(row: RowState, today: string): string | null {
  const v = row.value.trim();
  if (!v) return null;
  if (row.spec.kind === "date") return dateProblem(v, today);
  if (row.spec.kind === "amount") return amountProblem(v);
  return null;
}

export function rowStatus(row: RowState, today: string): RowStatus {
  if (rowProblem(row, today) && (row.confirmed || row.fact.state !== "found")) return "problem";
  const filled = row.value.trim() !== "";
  switch (row.fact.state) {
    case "found":
      return row.confirmed && filled ? "done" : "needs_action";
    case "unclear":
      return row.choice !== null && filled ? "done" : "needs_action";
    default:
      return filled ? "done" : "empty";
  }
}

// ---- row edits (each returns a new row) ----

/** The person typed or edited the value: that is a decision, so the row counts as confirmed. */
export function editRow(row: RowState, value: string): RowState {
  if (row.fact.state === "unclear") return { ...row, value, choice: TYPED, confirmed: value.trim() !== "" };
  return { ...row, value, confirmed: value.trim() !== "" };
}

export function tickRow(row: RowState, ticked: boolean): RowState {
  return row.fact.state === "found" ? { ...row, confirmed: ticked && row.value.trim() !== "" } : row;
}

/** Choose one of the unclear candidates (or TYPED, which clears the value for the person to type). */
export function chooseCandidate(row: RowState, choice: string): RowState {
  if (choice === TYPED) return { ...row, choice: TYPED, value: "", confirmed: false };
  return { ...row, choice, value: choice, confirmed: true };
}

// ---- the screen as a whole ----

export function pendingCount(rows: readonly RowState[], today: string): number {
  return rows.filter((r) => {
    const s = rowStatus(r, today);
    return s === "needs_action" || s === "problem";
  }).length;
}

/** The rows the person has to act on: found or unclear. Used for "N of M confirmed". */
export function actionRows(rows: readonly RowState[]): RowState[] {
  return rows.filter((r) => r.fact.state !== "not_found");
}

export function confirmedCount(rows: readonly RowState[], today: string): number {
  return actionRows(rows).filter((r) => rowStatus(r, today) === "done").length;
}

export function isReady(rows: readonly RowState[], today: string): boolean {
  return pendingCount(rows, today) === 0;
}

/** The categories the form offers. One the server adds later is shown as information until the form has it. */
export const FORM_CATEGORIES: readonly string[] = REJECTION_TYPES;

export type CategoryState =
  | { kind: "suggested"; category: string }
  /** A suggestion the form cannot take yet: shown as information, not applied. */
  | { kind: "unavailable"; category: string }
  | { kind: "unclear"; candidates: string[] }
  /** The person has not picked the reason yet, and the type depends on it. */
  | { kind: "waiting" }
  | { kind: "none"; unsupported: string | null };

export function categoryState(s: DenialLetterRead["category_suggestion"]): CategoryState {
  if (s.state === "suggested" && s.category) {
    return FORM_CATEGORIES.includes(s.category) ? { kind: "suggested", category: s.category } : { kind: "unavailable", category: s.category };
  }
  if (s.state === "unclear") return { kind: "unclear", candidates: (s.candidates ?? []).filter((c) => FORM_CATEGORIES.includes(c)) };
  return { kind: "none", unsupported: s.unsupported_kind ?? null };
}

/** True when `next` picks a different reason: a type agreed for the old one no longer applies. */
export function picksAnotherReason(rows: readonly RowState[], next: RowState): boolean {
  return next.spec.field === "stated_reason" && next.choice !== rows.find((r) => r.spec.field === "stated_reason")?.choice;
}

/** The suggested type for the reason the person picked. A reason they typed themselves gets no suggestion. */
export function letterCategory(read: DenialLetterRead, rows: readonly RowState[]): CategoryState {
  const options = read.reason_options ?? [];
  if (options.length === 0) return categoryState(read.category_suggestion);
  if (options.length === 1) return categoryState(options[0].category_suggestion);
  const choice = rows.find((r) => r.spec.field === "stated_reason")?.choice ?? null;
  if (choice === null) return { kind: "waiting" };
  const picked = options.find((o) => o.text === choice);
  return picked ? categoryState(picked.category_suggestion) : { kind: "none", unsupported: null };
}

/**
 * The only way a value from the letter reaches the form: rows that are done, with a target and a value.
 * `category` is the category the person agreed to (or chose), or null.
 */
export function collectPatch(rows: readonly RowState[], today: string, category: string | null): FormPatch {
  const patch: FormPatch = {};
  for (const row of rows) {
    const target = row.spec.target;
    const value = row.value.trim();
    if (!value || rowStatus(row, today) !== "done") continue;
    // A done row of a not-found fact is the person's own typing; a found or unclear row was confirmed.
    patch[target] = value;
    if (target === "clauseText") patch.clauseCited = "yes";
  }
  if (category && FORM_CATEGORIES.includes(category)) patch.denialCategory = category;
  return patch;
}

/**
 * The same confirmed rows as facts to keep with the case (ADR-041). A value is marked as the letter's only while it is
 * exactly what the letter says. The letter's own words go along for the reason and the clause only.
 */
export function collectFacts(rows: readonly RowState[], today: string, category: string | null): ClaimFactInput[] {
  const facts: ClaimFactInput[] = [];
  for (const row of rows) {
    const value = row.value.trim();
    if (!value || rowStatus(row, today) !== 'done') continue;
    const key = row.spec.field;
    const fromLetter = row.fact.state === 'found' ? value === (row.fact.value ?? '').trim() : row.choice !== null && row.choice !== TYPED;
    const quote = fromLetter && (key === 'stated_reason' || key === 'clause_cited') ? row.fact.quote : null;
    facts.push({ key, value, source: fromLetter ? 'insurer_letter' : 'typed', ...(quote ? { quote } : {}) });
  }
  if (category && FORM_CATEGORIES.includes(category)) facts.push({ key: 'denial_category', value: category, source: 'typed' });
  return facts;
}

/** Plain warnings about the confirmed numbers; they never block. */
export function amountWarnings(rows: readonly RowState[], today: string): string[] {
  const num = (field: FactName): number | null => {
    const row = rows.find((r) => r.spec.field === field);
    if (!row || rowStatus(row, today) === "problem") return null;
    const v = row.value.trim();
    // Only numbers the person has settled count: a proposal still waiting for a tick does not.
    const settled = row.fact.state === "not_found" || row.confirmed;
    if (!v || !settled || amountProblem(v)) return null;
    return Number(v);
  };
  const claimed = num("claimed_amount");
  const paid = num("paid_amount");
  const denied = num("denied_amount");
  const out: string[] = [];
  if (claimed !== null && denied !== null && denied > claimed) out.push(msg("The refused amount is larger than the amount claimed."));
  else if (claimed !== null && denied !== null && paid !== null && paid + denied > claimed) out.push(msg("The amount paid plus the amount refused is more than the amount claimed."));
  return out;
}
