import type { components } from '../shared/api-client';
import { apiClient } from '../api/client';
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
  ) {
    super(message);
    this.name = 'LetterReadError';
  }
}

export const SENTENCES = {
  type: msg('This file type cannot be read. Use a PDF, a photo (JPG, PNG, WEBP, BMP) or a text file.'),
  empty: msg('This file is empty. Choose the letter again.'),
  tooLarge: msg('This photo is too large. Take it again a little further from the page.'),
  busy: msg('The letter reader is busy. Please try again in a moment.'),
  signedOut: msg('Please sign in again to read your letter.'),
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
      return new LetterReadError('signed_out', SENTENCES.signedOut);
    case 413:
      return new LetterReadError('too_large', SENTENCES.tooLarge);
    case 415:
      return new LetterReadError('type', SENTENCES.type);
    case 429:
    case 503:
      return new LetterReadError('busy', SENTENCES.busy);
    default:
      return new LetterReadError('other', SENTENCES.other);
  }
}

/** Problems a second attempt can fix with the same photo. */
export const RETRYABLE: readonly LetterProblemKind[] = ['busy', 'offline', 'other'];

/** Uploads one photographed letter and returns what was read. Throws {@link LetterReadError}; never partial data. */
export async function readDenialLetter(photo: { uri: string; mimeType?: string }): Promise<DenialLetterRead> {
  const form = new FormData();
  form.append('file', { uri: photo.uri, name: `letter_${Date.now()}.jpg`, type: photo.mimeType || 'image/jpeg' } as any);
  try {
    return await apiClient.post<DenialLetterRead>(LETTER_PATH, form);
  } catch (e) {
    throw letterErrorFor((e as { statusCode?: number }).statusCode);
  }
}
