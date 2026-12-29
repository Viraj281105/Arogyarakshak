/** A file on the phone, as an upload names it. */
export interface PhoneFile {
  uri: string;
  name: string;
  type: string;
}

/** Reading a photo or a long paper can take the server a minute. */
export const UPLOAD_TIMEOUT_MS = 120_000;

/**
 * The file as a form part. Expo's fetch takes a part that can give its bytes and refuses React Native's own
 * { uri, name, type } before anything is sent.
 */
export async function filePart({ uri, name, type }: PhoneFile): Promise<Blob> {
  const bytes = () => {
    // Loaded lazily so services stay importable in the Node test environment.
    const { File } = require('expo-file-system') as typeof import('expo-file-system');
    return new File(uri).bytes();
  };
  return { name, type, bytes } as unknown as Blob;
}
