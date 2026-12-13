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
      throw new LetterReadError("busy", SENTENCES.busy, retryAfterSeconds(res));
    default:
      // The server's own text is not shown for a server error: it is not written for this screen.
      throw new LetterReadError("other", SENTENCES.other);
  }
}
