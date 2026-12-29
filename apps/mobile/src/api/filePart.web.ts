import type { PhoneFile } from './phoneFile';

/** The browser preview: the browser's own form takes a real file. */
export async function filePart({ uri, name, type }: PhoneFile): Promise<Blob> {
  return new File([await (await fetch(uri)).blob()], name, { type });
}
