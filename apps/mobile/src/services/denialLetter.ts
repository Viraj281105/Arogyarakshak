import type { components } from '../shared/api-client';
import { apiClient } from '../api/client';
import { filePart } from '../api/filePart';
import { UPLOAD_TIMEOUT_MS } from '../api/phoneFile';
import { msg } from '../translations/tr';

/**
 * Reading an insurer's rejection letter (ADR-038, week plan tasks 3.2 and 3.4).
 *
 * POST /api/v1/bimanyay/denial-letter/read returns the facts the reader proposes, each with the exact words it came
 * from. Nothing is stored by the API and nothing here is stored either: the photo and the result live in screen
 * state only, and the screen deletes the photo from the device cache as soon as the upload ends. A proposed value
 * never reaches the form until the person has confirmed it (confirmFacts.ts).
 */

export type DenialLetterRead = components['schemas']['DenialLetterReadResponse'];

export const LETTER_PATH = '/api/v1/bimanyay/denial-letter/read';

export type LetterProblemKind = 'type' | 'empty' | 'too_large' | 'busy' | 'signed_out' | 'offline' | 'other';

/** `message` is an interface sentence (a translation key); the screen shows it with tr(). */
export class LetterReadError extends Error {
  constructor(
    public readonly kind: LetterProblemKind,
    message: string,
    /** The HTTP status behind a "busy" answer: only 503 (the reader is occupied) is worth waiting for, not 429. */
    public readonly status: number | null = null,
    public readonly vars: Record<string, string | number> = {},
  ) {
    super(message);
    this.name = 'LetterReadError';
  }
}

export const SENTENCES = {
  type: msg('This file type cannot be read. Use a PDF, a photo (JPG, PNG, WEBP, BMP) or a text file.'),
  empty: msg('This file is empty. Choose the letter again.'),
  too_large: msg('This file is larger than {limit} MB. Try a smaller photo or a PDF with fewer pages.'),
  busy: msg('The letter reader is busy. Please try again in a moment.'),
  signed_out: msg('Please sign in again to read your letter.'),
  offline: msg('Could not reach the server. Check your connection and try again.'),
  other: msg('We could not read this letter. You can type the details below instead.'),
} as const;

/** The API's status code as a problem the person can act on. The server's own text is never shown. */
export function letterErrorFor(statusCode: number | undefined): LetterReadError {
  switch (statusCode) {
    case 0:
      return new LetterReadError('offline', SENTENCES.offline);
    case 400:
      return new LetterReadError('empty', SENTENCES.empty);
    case 401:
      return new LetterReadError('signed_out', SENTENCES.signed_out);
    case 413:
      return new LetterReadError('too_large', SENTENCES.too_large, null, { limit: 10 });
    case 415:
      return new LetterReadError('type', SENTENCES.type);
    case 429:
    case 503:
      return new LetterReadError('busy', SENTENCES.busy, statusCode);
    default:
      return new LetterReadError('other', SENTENCES.other);
  }
}

/** Problems a second attempt can fix with the same photo. */
export const RETRYABLE: readonly LetterProblemKind[] = ['busy', 'offline', 'other'];

interface LetterFile {
  uri: string;
  mimeType?: string;
  /** Left out for a photo. */
  name?: string;
}

/** Uploads one letter and returns what was read. Throws {@link LetterReadError}; never partial data. */
export async function readDenialLetter(photo: LetterFile): Promise<DenialLetterRead> {
  const form = new FormData();
  form.append('file', await filePart({ uri: photo.uri, name: photo.name ?? `letter_${Date.now()}.jpg`, type: photo.mimeType || 'image/jpeg' }));
  try {
    return await apiClient.post<DenialLetterRead>(LETTER_PATH, form, { timeoutMs: UPLOAD_TIMEOUT_MS });
  } catch (e) {
    throw letterErrorFor((e as { statusCode?: number }).statusCode);
  }
}

/** Automatic retries when the reader is busy with another image (it reads one at a time and answers 503). */
export const BUSY_RETRIES = 2;
/** The API's own Retry-After for a busy answer (the shared client does not pass the header on). */
const BUSY_WAIT_SECONDS = 10;

export function busyWaitSeconds(): number {
  return BUSY_WAIT_SECONDS;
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
  const e = new Error('aborted');
  e.name = 'AbortError';
  return e;
}

/** {@link readDenialLetter}, but a 503 "busy" answer is waited out and tried again up to `retries` times. Any other
 *  problem (a rate limit, a refused file, a dropped connection, a server error) is thrown at once, as before. */
export const readDenialLetterPatiently = (photo: LetterFile, options?: PatientReadOptions): Promise<DenialLetterRead> =>
  patiently(() => readDenialLetter(photo), options);

/** Waits out a busy reader for any one paper. */
export async function patiently<T>(readOnce: () => Promise<T>, options: PatientReadOptions = {}): Promise<T> {
  const { retries = BUSY_RETRIES, sleep = realSleep, onWait, signal } = options;
  for (let attempt = 1; ; attempt++) {
    if (signal?.aborted) throw aborted();
    try {
      return await readOnce();
    } catch (e) {
      const err = e instanceof LetterReadError ? e : new LetterReadError('other', SENTENCES.other);
      if (err.kind !== 'busy' || err.status !== 503 || attempt > retries) throw err;
      const seconds = busyWaitSeconds();
      onWait?.(seconds, attempt + 1, retries + 1);
      await sleep(seconds * 1000);
    }
  }
}

/** What to tell the person about a poor reading, from the API's `note` (the cause) and `status`. An English
 *  interface sentence (a translation key); null when nothing needs saying. Before 2026-12-15 every poor photo got
 *  'only part of this document' and every unreadable one 'a clearer photo usually helps', which is wrong for a Hindi
 *  or Marathi letter that the reader could not read. An older API without `note` keeps those two sentences. */
export const NOTES = {
  partial: msg('We could only read part of this document, so some facts may be missing.'),
  lowQuality: msg('This photo was hard to read, so what we found may be wrong or incomplete. Check every value against your letter, or take a clearer photo in good light.'),
  scriptTriedRead: msg('This photo was hard to read, even after we tried Hindi and Marathi as well, so what we found may be wrong or incomplete. Check every value against your letter.'),
  scriptNotEnabledRead: msg('This photo was hard to read, so what we found may be wrong or incomplete. If the letter is in Hindi or Marathi, this reader is not set up for those languages here yet. Check every value against your letter.'),
  unreadable: msg('We could not read text from this document. A clearer photo or a text PDF usually helps.'),
  scriptTriedUnreadable: msg('We could not read this photo, even after trying Hindi and Marathi as well. Photograph one page flat, in good light, close enough to fill the frame.'),
  scriptNotEnabledUnreadable: msg('We could not read this photo. If the letter is in Hindi or Marathi, this reader is not set up for those languages here yet. A clearer photo may help if it is in English.'),
} as const;

export function letterNoteKey(result: Pick<DenialLetterRead, 'status' | 'note'>): string | null {
  const { status, note } = result;
  if (status === 'unreadable') {
    if (note === 'script_tried') return NOTES.scriptTriedUnreadable;
    if (note === 'script_not_enabled') return NOTES.scriptNotEnabledUnreadable;
    return NOTES.unreadable;
  }
  if (note === 'partial') return NOTES.partial;
  if (note === 'low_quality') return NOTES.lowQuality;
  if (note === 'script_tried') return NOTES.scriptTriedRead;
  if (note === 'script_not_enabled') return NOTES.scriptNotEnabledRead;
  return status === 'partly_read' ? NOTES.partial : null;
}
