import type { components } from "../shared/api-client";
import { msg } from "../i18n/format";
import { apiFetch, retryAfterSeconds } from "./apiFetch";
import { checkLetterFile, LETTER_MAX_BYTES, LetterReadError, type LetterProblemKind } from "./denialLetter";

/**
 * Looking up the insurer's clause in the person's own policy (plan item I5, ADR-066). The API keeps nothing and neither does this:
 * the file and the answer live in component state. A clause reaches the form only when the person ticks it and presses the button.
 */

export type PolicyClauseAnswer = components["schemas"]["PolicyClauseResponse"];
export type PolicyClauseResult = components["schemas"]["PolicyClauseResult"];
export type PolicyClause = components["schemas"]["PolicyClause"];

export const POLICY_CLAUSE_PATH = "/api/v1/bimanyay/policy-clause/find";
/** What the API takes for policy_clause_text. */
export const CLAUSE_FIELD_CHARS = 300;

const PROBLEMS: Record<LetterProblemKind, string> = {
  type: msg("This file type cannot be read. Use a PDF, a photo (JPG, PNG, WEBP, BMP) or a text file."),
  empty: msg("This file is empty. Choose your policy again."),
  too_large: msg("This file is larger than {limit} MB. Look for the policy wording on its own, without other papers."),
  busy: msg("The document reader is busy. Please try again in a moment."),
  signed_out: msg("Please sign in again to check your policy."),
  offline: msg("Could not reach the server. Check your connection and try again."),
  other: msg("We could not check this policy. You can look up the clause by hand."),
};

const problem = (kind: LetterProblemKind, retryAfter: number | null = null) =>
  new LetterReadError(kind, PROBLEMS[kind], retryAfter, kind === "too_large" ? { limit: LETTER_MAX_BYTES / (1024 * 1024) } : {});

export function toPolicyError(e: unknown): LetterReadError {
  return e instanceof LetterReadError ? e : problem("other");
}

export function checkPolicyFile(file: { name: string; size: number }): LetterReadError | null {
  const found = checkLetterFile(file);
  return found && problem(found.kind);
}

const BY_STATUS: Record<number, LetterProblemKind> = { 400: "empty", 401: "signed_out", 413: "too_large", 415: "type", 429: "busy", 503: "busy" };

export async function findPolicyClause(file: File, reference: string, signal?: AbortSignal): Promise<PolicyClauseAnswer> {
  const refused = checkPolicyFile(file);
  if (refused) throw refused;
  const form = new FormData();
  form.append("file", file);
  form.append("clause_reference", reference.slice(0, CLAUSE_FIELD_CHARS));
  let res: Response;
  try {
    res = await apiFetch(POLICY_CLAUSE_PATH, { method: "POST", body: form, signal });
  } catch (e) {
    if ((e as Error)?.name === "AbortError") throw e;
    throw problem("offline");
  }
  if (res.ok) return (await res.json()) as PolicyClauseAnswer;
  const kind = BY_STATUS[res.status] ?? "other";
  throw problem(kind, kind === "busy" ? retryAfterSeconds(res) : null);
}

const FOUND: Record<Exclude<PolicyClauseResult["status"], "not_found">, string> = {
  found: msg("We found this clause in your policy."),
  several: msg("This clause number stands in more than one place in your policy. Read each one, and choose the one that your insurer means."),
  mismatch: msg("The clause number and the other details in the letter do not lead to one clause in your policy. Compare what we found, and ask the insurer in writing which clause it means."),
};
const NOT_FOUND: Record<NonNullable<PolicyClauseResult["reason"]>, string> = {
  reference_not_understood: msg("We could not tell which clause this is. Write one clause number as the letter does, for example Clause 4.2."),
  not_there: msg("We did not find this clause in the file you uploaded."),
  only_mentioned: msg("The policy mentions this clause, but we did not find where the clause itself starts."),
  part_not_found: msg("We found the clause, but not the part of it that the letter names."),
  columns_mixed: msg("The words on this page are in columns that we could not read in the right order, so we do not quote them."),
};

/** The sentence that says what was found (a translation key). */
export function resultSentence(result: PolicyClauseResult): string {
  return result.status === "not_found" ? NOT_FOUND[result.reason ?? "not_there"] : FOUND[result.status];
}

export const CHECK_BY_HAND: readonly string[] = [
  msg("Look in the policy wording, not only in the policy schedule or the card."),
  msg("Check that the wording is for the policy year of your treatment, and read any pages that were added to it."),
  msg("If the clause is not there, ask the insurer in writing for the page and the full text of the clause."),
];

/** What comes between the insurer's reference and the policy's words. It keeps the two apart in the letter and in the field. */
export const IN_MY_POLICY = {
  page: msg("in my policy, page {page} of the file"),
  noPage: msg("in my policy"),
} as const;

/** The insurer's own reference, without the policy's words that were added behind it earlier. */
export function insurersClause(field: string): string {
  return field.replace(/ – [^"]*: "[\s\S]*$/, "").trim();
}

export const clauseText = (clause: PolicyClause): string => clause.passages.map((p) => p.text).join("\n");

const oneLine = (text: string) => text.replace(/\s+/g, " ").trim();
const codes = (text: string) => new Set((text.match(/Excl[\s\-–.]*\d{2}/gi) ?? []).map((c) => c.slice(-2)));

/**
 * The value for the clause field: the insurer's reference, then the policy's words in quotation marks. The field is short, so a long
 * clause gives its first whole sentences, marked [...], or its heading. Null when not even the heading fits.
 */
export function clauseFieldValue(reference: string, clause: PolicyClause, inMyPolicy: string): string | null {
  const wrap = (words: string) => `${reference} – ${inMyPolicy}: "${words}"`;
  const heading = oneLine(clause.heading);
  const whole = oneLine(clauseText(clause));
  const options = clause.cut_short ? [] : [whole];
  const ends = [...whole.matchAll(/[.।](?= )/g)].map((m) => m.index + 1).filter((end) => end > heading.length + 1).reverse();
  options.push(...ends.map((end) => `${whole.slice(0, end)} [...]`), heading);
  // A code of another exclusion inside the text would be taken for the one that the insurer relies on.
  const own = codes(`${reference} ${heading}`);
  const fits = options.find((words) => wrap(words).length <= CLAUSE_FIELD_CHARS && [...codes(words)].every((c) => own.has(c)));
  return fits === undefined ? null : wrap(fits);
}
