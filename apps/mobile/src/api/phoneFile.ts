/** A file on the phone, as an upload names it. */
export interface PhoneFile {
  uri: string;
  name: string;
  type: string;
}

/** Reading a photo or a long paper can take the server a minute. */
export const UPLOAD_TIMEOUT_MS = 120_000;
