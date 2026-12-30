import type { components, ClaimFactInput } from "../shared/api-client";
import { msg } from "../i18n/format";
import { apiFetch, retryAfterSeconds } from "./apiFetch";
import { checkLetterFile, LETTER_MAX_BYTES, LetterReadError, type LetterProblemKind } from "./denialLetter";

/**
 * Reading a policy schedule, a discharge summary or a printed prescription (plan item K4, ADR-077). The API keeps nothing and neither
 * does this: the file and the answer live in component state. A value is saved with the case only after the person ticked it.
 */

export type PaperRead = components["schemas"]["PaperReadResponse"];
export type PaperKind = components["schemas"]["DocumentType"];
export type PaperField = components["schemas"]["DocumentField"];
export type PaperLine = components["schemas"]["PrintedLine"];
export type PaperDifference = components["schemas"]["Disagreement"];

export const paperPath = (caseId: string) => `/api/v1/kadi/cases/${encodeURIComponent(caseId)}/papers/read`;

export const PAPER_KINDS: readonly { value: PaperKind; label: string }[] = [
  { value: "policy_schedule", label: msg("Policy schedule or health card") },
  { value: "discharge_summary", label: msg("Discharge summary") },
  { value: "prescription", label: msg("Printed prescription") },
];

const PROBLEMS: Record<LetterProblemKind, string> = {
  type: msg("This file type cannot be read. Use a PDF, a photo (JPG, PNG, WEBP, BMP) or a text file."),
  empty: msg("This file is empty. Choose your paper again."),
  too_large: msg("This file is larger than {limit} MB. Try a smaller photo or a PDF with fewer pages."),
  busy: msg("The document reader is busy. Please try again in a moment."),
  signed_out: msg("Please sign in again to read your paper."),
  offline: msg("Could not reach the server. Check your connection and try again."),
  other: msg("We could not read this paper. Use the paper itself for the details."),
};

const problem = (kind: LetterProblemKind, retryAfter: number | null = null) =>
  new LetterReadError(kind, PROBLEMS[kind], retryAfter, kind === "too_large" ? { limit: LETTER_MAX_BYTES / (1024 * 1024) } : {});

export const toPaperError = (e: unknown): LetterReadError => (e instanceof LetterReadError ? e : problem("other"));

export function checkPaperFile(file: { name: string; size: number }): LetterReadError | null {
  const found = checkLetterFile(file);
  return found && problem(found.kind);
}

const BY_STATUS: Record<number, LetterProblemKind> = { 400: "empty", 401: "signed_out", 413: "too_large", 415: "type", 429: "busy", 503: "busy" };

export const readPaper = (caseId: string, kind: PaperKind, file: File, signal?: AbortSignal): Promise<PaperRead> =>
  sendPaper<PaperRead>(paperPath(caseId), { document_type: kind }, file, signal);

/** Uploads one paper or photo to a reader. Throws a {@link LetterReadError}; the server's own text is never shown. */
export async function sendPaper<T>(path: string, fields: Record<string, string>, file: File, signal?: AbortSignal): Promise<T> {
  const refused = checkPaperFile(file);
  if (refused) throw refused;
  const form = new FormData();
  for (const [name, value] of Object.entries(fields)) form.append(name, value);
  form.append("file", file);
  let res: Response;
  try {
    res = await apiFetch(path, { method: "POST", body: form, signal });
  } catch (e) {
    if ((e as Error)?.name === "AbortError") throw e;
    throw problem("offline");
  }
  if (res.ok) return (await res.json()) as T;
  const kindOfProblem = BY_STATUS[res.status] ?? "other";
  throw problem(kindOfProblem, kindOfProblem === "busy" ? retryAfterSeconds(res) : null);
}

export const FIELD_LABEL: Record<PaperField["name"], string> = {
  insurer_name: msg("Insurer"),
  policy_number: msg("Policy number"),
  period_start: msg("Policy starts on"),
  period_end: msg("Policy ends on"),
  first_inception_date: msg("First policy began on"),
  continuous_cover_years: msg("Years of cover without a gap"),
  sum_insured: msg("Sum insured"),
  room_rent_limit: msg("Room rent limit"),
  co_payment: msg("Share you pay (co-payment)"),
  waiting_initial: msg("First waiting period"),
  waiting_specific: msg("Waiting period for listed diseases"),
  waiting_pre_existing: msg("Waiting period for diseases you had before"),
  hospital_name: msg("Hospital"),
  admission_date: msg("Admitted on"),
  discharge_date: msg("Discharged on"),
  diagnosis: msg("Diagnosis"),
  procedure: msg("Operation or procedure"),
  treating_doctor: msg("Treating doctor"),
  prescription_date: msg("Date of the prescription"),
  prescriber: msg("Doctor who prescribed"),
};

/** What does not match, as a sentence that calls neither side wrong. */
export const DIFFERENCE: Record<PaperDifference["kind"], string> = {
  differs_from_case: msg("{field}: this paper says {paper}, and your case says {other}."),
  ends_before_it_starts: msg("The date of discharge ({paper}) is before the date of admission ({other}). One of the two may be misread or misprinted."),
  stay_outside_policy_period: msg("The admission and the policy period do not match: {paper} on this paper, {other} in your case. This may be the policy of another year."),
  letter_before_policy_period: msg("The insurer's letter ({other}) is older than this policy period, which starts on {paper}."),
  letter_before_admission: msg("The insurer's letter ({other}) is older than this admission ({paper}). This may be another stay."),
  outside_the_stay: msg("The prescription ({paper}) is not from the days of your stay ({other})."),
};

export interface PaperRow {
  field: PaperField;
  /** The value as the claim record takes it. Empty until the person picks one of several readings. */
  value: string;
  ticked: boolean;
}

/** The rows to check: what was found, and what has several readings. Nothing is ticked for the person. */
export function paperRows(read: PaperRead): PaperRow[] {
  return (read.reading?.fields ?? [])
    .filter((field) => field.fact.state !== "not_found")
    .map((field) => ({ field, value: field.fact.value ?? "", ticked: false }));
}

export const notFound = (read: PaperRead): PaperField[] => (read.reading?.fields ?? []).filter((field) => field.fact.state === "not_found");

export const canBeKept = (row: PaperRow): boolean => !!row.field.fact_key;

/** The ticked values that have a place in the claim record. A prescription has none. */
export function paperFacts(kind: PaperKind, rows: readonly PaperRow[]): ClaimFactInput[] {
  if (kind === "prescription") return [];
  return rows
    .filter((row) => row.ticked && row.value && row.field.fact_key)
    .map((row) => ({ key: row.field.fact_key!, value: row.value, source: kind }));
}

const ISO = /^\d{4}-\d{2}-\d{2}$/;

/** A value for the screen: dates in the person's language, sums with Indian commas, everything else as printed. */
export function shownValue(value: string, kind: PaperField["kind"], locale: string): string {
  if (kind === "amount" && /^\d+(\.\d+)?$/.test(value)) return `₹${Number(value).toLocaleString("en-IN")}`;
  // A paper's date is a calendar day: midday keeps it the same day in every time zone.
  return value
    .split(" / ")
    .map((part) => (ISO.test(part) ? new Date(`${part}T12:00:00`).toLocaleDateString(locale, { day: "numeric", month: "short", year: "numeric" }) : part))
    .join(" – ");
}
