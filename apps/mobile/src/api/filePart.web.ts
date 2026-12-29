import type { PhoneFile } from './filePart';

export { UPLOAD_TIMEOUT_MS, type PhoneFile } from './filePart';

/** The browser preview: the browser's own form takes a real file. */
export async function filePart({ uri, name, type }: PhoneFile): Promise<Blob> {
  return new File([await (await fetch(uri)).blob()], name, { type });
}
