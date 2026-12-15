import type { components } from "../shared/api-client";
import { msg } from "../i18n/format";
import { apiFetch, retryAfterSeconds } from "./apiFetch";

/**
 * Reading an insurer's rejection letter (ADR-038, week plan task 3.2).
 *
 * POST /api/v1/bimanyay/denial-letter/read returns the facts the reader proposes, each with the exact words
 * it came from. Nothing is stored by the API and nothing here is stored either: the file and the result live
 * in component state only. A proposed value never reaches the form or an appeal until the person has
 * confirmed it (the check screen, task 3.3).
 */

export type DenialLetterRead = components["schemas"]["DenialLetterReadResponse"];

export const LETTER_PATH = "/api/v1/bimanyay/denial-letter/read";
/** Matches the API's allow-list (app/services/denial_letter.py). */
export const LETTER_EXTENSIONS = [".pdf", ".png", ".jpg", ".jpeg", ".webp", ".bmp", ".txt"] as const;
/** The API's default MAX_UPLOAD_BYTES; the API still has the last word (413). */
export const LETTER_MAX_BYTES = 10 * 1024 * 1024;

export type LetterProblemKind = "type" | "empty" | "too_large" | "busy" | "signed_out" | "offline" | "other";

/** An interface sentence (a translation key) the screen shows in the person's language. */
export class LetterReadError extends Error {
  constructor(
    public readonly kind: LetterProblemKind,
    message: string,
    public readonly retryAfter: number | null = null,
    public readonly vars: Record<string, string | number> = {},
    /** The HTTP status behind a "busy" answer: only 503 (the reader is occupied) is worth waiting for, not 429. */
    public readonly status: number | null = null,
  ) {
    super(message);
    this.name = "LetterReadError";
  }
}

const SENTENCES = {
  type: msg("This file type cannot be read. Use a PDF, a photo (JPG, PNG, WEBP, BMP) or a text file."),
  empty: msg("This file is empty. Choose the letter again."),
  tooLarge: msg("This file is larger than {limit} MB. Try a smaller photo or a PDF with fewer pages."),
  busy: msg("The letter reader is busy. Please try again in a moment."),
  signedOut: msg("Please sign in again to read your letter."),
  offline: msg("Could not reach the server. Check your connection and try again."),
  other: msg("We could not read this letter. You can type the details below instead."),
} as const;

/** Problems a second attempt can fix without choosing another file. */
export const RETRYABLE: readonly LetterProblemKind[] = ["busy", "offline", "other"];

/** Any thrown value as a {@link LetterReadError}. */
export function toLetterError(e: unknown): LetterReadError {
  return e instanceof LetterReadError ? e : new LetterReadError("other", SENTENCES.other);
}

/** A problem with the chosen file that needs no upload to know, or null. */
export function checkLetterFile(file: { name: string; size: number }): LetterReadError | null {
  const name = file.name.toLowerCase();
  if (!LETTER_EXTENSIONS.some((ext) => name.endsWith(ext))) return new LetterReadError("type", SENTENCES.type);
  if (file.size === 0) return new LetterReadError("empty", SENTENCES.empty);
  if (file.size > LETTER_MAX_BYTES) {
    return new LetterReadError("too_large", SENTENCES.tooLarge, null, { limit: LETTER_MAX_BYTES / (1024 * 1024) });
  }
  return null;
}

/** Uploads the letter and returns what was read. Throws {@link LetterReadError}; never returns partial data. */
export async function readDenialLetter(file: File): Promise<DenialLetterRead> {
  const problem = checkLetterFile(file);
  if (problem) throw problem;

  const form = new FormData();
  form.append("file", file);
  let res: Response;
  try {
    res = await apiFetch(LETTER_PATH, { method: "POST", body: form });
  } catch {
    throw new LetterReadError("offline", SENTENCES.offline);
  }

  if (res.ok) return (await res.json()) as DenialLetterRead;

  switch (res.status) {
    case 400:
      throw new LetterReadError("empty", SENTENCES.empty);
    case 401:
      throw new LetterReadError("signed_out", SENTENCES.signedOut);
    case 413:
      throw new LetterReadError("too_large", SENTENCES.tooLarge, null, { limit: LETTER_MAX_BYTES / (1024 * 1024) });
    case 415:
      throw new LetterReadError("type", SENTENCES.type);
    case 429:
    case 503:
      throw new LetterReadError("busy", SENTENCES.busy, retryAfterSeconds(res), {}, res.status);
    default:
      // The server's own text is not shown for a server error: it is not written for this screen.
      throw new LetterReadError("other", SENTENCES.other);
  }
}

/** Automatic retries when the reader is busy with another image (it reads one at a time and answers 503). */
export const BUSY_RETRIES = 2;
const BUSY_WAIT_MIN_SECONDS = 2;
const BUSY_WAIT_MAX_SECONDS = 15;
const BUSY_WAIT_DEFAULT_SECONDS = 10;

/** How long to wait before the next attempt: the server's Retry-After, kept between 2 and 15 seconds. */
export function busyWaitSeconds(retryAfter: number | null): number {
  if (retryAfter === null) return BUSY_WAIT_DEFAULT_SECONDS;
  return Math.min(BUSY_WAIT_MAX_SECONDS, Math.max(BUSY_WAIT_MIN_SECONDS, retryAfter));
}

export interface PatientReadOptions {
  /** Retries after a 503 "busy" answer; 0 turns them off. */
  retries?: number;
  /** Replaceable so a test does not really wait. */
  sleep?: (ms: number) => Promise<void>;
  /** Called before each wait: seconds to wait, the attempt about to be made, the most attempts. */
  onWait?: (seconds: number, attempt: number, attempts: number) => void;
  /** Aborting (the person left the screen) ends the wait and sends nothing more. */
  signal?: AbortSignal;
}

const realSleep = (ms: number) => new Promise<void>((resolve) => setTimeout(resolve, ms));

function aborted(): Error {
  const e = new Error("The read was cancelled.");
  e.name = "AbortError";
  return e;
}

/** {@link readDenialLetter}, but a 503 "busy" answer is waited out and tried again up to `retries` times. Any other
 *  problem (a refused file, a rate limit, a dropped connection, a server error) is thrown at once, as before. */
export async function readDenialLetterPatiently(file: File, options: PatientReadOptions = {}): Promise<DenialLetterRead> {
  const { retries = BUSY_RETRIES, sleep = realSleep, onWait, signal } = options;
  for (let attempt = 1; ; attempt++) {
    if (signal?.aborted) throw aborted();
    try {
      return await readDenialLetter(file);
    } catch (e) {
      const err = toLetterError(e);
      if (err.kind !== "busy" || err.status !== 503 || attempt > retries) throw err;
      const seconds = busyWaitSeconds(err.retryAfter);
      onWait?.(seconds, attempt + 1, retries + 1);
      await sleep(seconds * 1000);
    }
  }
}

/** What to tell the person about a poor reading, from the API's `note` (the cause) and `status`. An English
 *  interface sentence (a translation key); null when nothing needs saying. Before 2026-12-15 every poor photo got
 *  "only part of this document" and every unreadable one "a clearer photo usually helps", which is wrong for a Hindi
 *  or Marathi letter that the reader could not read. An older API without `note` keeps those two sentences. */
export const NOTES = {
  partial: msg("We could only read part of this document, so some facts may be missing."),
  lowQuality: msg("This photo was hard to read, so what we found may be wrong or incomplete. Check every value against your letter, or take a clearer photo in good light."),
  scriptTriedRead: msg("This photo was hard to read, even after we tried Hindi and Marathi as well, so what we found may be wrong or incomplete. Check every value against your letter."),
  scriptNotEnabledRead: msg("This photo was hard to read, so what we found may be wrong or incomplete. If the letter is in Hindi or Marathi, this reader is not set up for those languages here yet. Check every value against your letter."),
  unreadable: msg("We could not read text from this document. A clearer photo or a text PDF usually helps."),
  scriptTriedUnreadable: msg("We could not read this photo, even after trying Hindi and Marathi as well. Photograph one page flat, in good light, close enough to fill the frame."),
  scriptNotEnabledUnreadable: msg("We could not read this photo. If the letter is in Hindi or Marathi, this reader is not set up for those languages here yet. A clearer photo may help if it is in English."),
} as const;

export function letterNoteKey(result: Pick<DenialLetterRead, "status" | "note">): string | null {
  const { status, note } = result;
  if (status === "unreadable") {
    if (note === "script_tried") return NOTES.scriptTriedUnreadable;
    if (note === "script_not_enabled") return NOTES.scriptNotEnabledUnreadable;
    return NOTES.unreadable;
  }
  if (note === "partial") return NOTES.partial;
  if (note === "low_quality") return NOTES.lowQuality;
  if (note === "script_tried") return NOTES.scriptTriedRead;
  if (note === "script_not_enabled") return NOTES.scriptNotEnabledRead;
  return status === "partly_read" ? NOTES.partial : null;
}
