import { apiClient } from '../api/client';
import { filePart } from '../api/filePart';
import { UPLOAD_TIMEOUT_MS, type PhoneFile } from '../api/phoneFile';
import { letterErrorFor, LetterReadError, patiently, type LetterProblemKind, type PatientReadOptions } from './denialLetter';

/**
 * One paper on its way to a reader: a chosen file or a photo. It is held only until it was read, and the phone's
 * copy that the app made is then deleted. The person's own file is never touched.
 */
export interface Paper extends PhoneFile {
  /** True for a photo taken here and for the copy iOS makes of a chosen file. */
  ours: boolean;
  /** 0 when the phone cannot tell. */
  size: number;
}

/** What the server reads (app/services/denial_letter.py), by the type the phone reports. */
export const PAPER_TYPES: Record<string, string> = {
  'application/pdf': '.pdf',
  'image/jpeg': '.jpg',
  'image/png': '.png',
  'image/webp': '.webp',
  'image/bmp': '.bmp',
  'text/plain': '.txt',
  // What some Android apps report for the two.
  'image/jpg': '.jpg',
  'image/x-ms-bmp': '.bmp',
};
/** The server's own default limit; it still has the last word (413). */
export const MAX_PAPER_BYTES = 10 * 1024 * 1024;

/** The file's own name can hold a person's name or an illness, so it stays on the phone. */
export function chosenPaper(file: { uri: string; type?: string | null; extension: string; size: number }, ours: boolean): Paper {
  const ending = file.extension.toLowerCase().replace('.jpeg', '.jpg');
  const type = file.type && PAPER_TYPES[file.type] ? file.type : (Object.keys(PAPER_TYPES).find((t) => PAPER_TYPES[t] === ending) ?? '');
  return { uri: file.uri, name: `paper${PAPER_TYPES[type] ?? ''}`, type, size: file.size, ours };
}

export const photoPaper = (photo: { uri: string; mimeType: string }): Paper => chosenPaper({ uri: photo.uri, type: photo.mimeType, extension: '.jpg', size: 0 }, true);

/** A problem that needs no upload to know, or null. */
export function paperProblem(paper: Paper): LetterProblemKind | null {
  if (!paper.type) return 'type';
  return paper.size > MAX_PAPER_BYTES ? 'too_large' : null;
}

export const paperError = (kind: LetterProblemKind, sentences: Record<LetterProblemKind, string>, status: number | null = null) =>
  new LetterReadError(kind, sentences[kind], status, kind === 'too_large' ? { limit: MAX_PAPER_BYTES / (1024 * 1024) } : {});

/** Uploads one paper; a busy reader is waited out as for a letter. The server's own text is never shown. */
export const sendPaper = <T>(path: string, paper: Paper, fields: Record<string, string>, sentences: Record<LetterProblemKind, string>, options: PatientReadOptions = {}): Promise<T> =>
  patiently(async () => {
    const form = new FormData();
    for (const [name, value] of Object.entries(fields)) form.append(name, value);
    form.append('file', await filePart(paper));
    try {
      return await apiClient.post<T>(path, form, { timeoutMs: UPLOAD_TIMEOUT_MS, signal: options.signal });
    } catch (e) {
      const { kind, status } = letterErrorFor((e as { statusCode?: number }).statusCode);
      throw paperError(kind, sentences, status);
    }
  }, options);

/** Deletes the app's own copy. */
export async function discardPaper(paper: Paper): Promise<void> {
  if (!paper.ours) return;
  try {
    const FileSystem = require('expo-file-system/legacy') as typeof import('expo-file-system/legacy');
    await FileSystem.deleteAsync(paper.uri, { idempotent: true });
  } catch {
    // Nothing more can be done; the phone clears this folder by itself.
  }
}
