import { readSecure } from '../services/secureValue';

/**
 * ArogyaRakshak Transient Secure Session Storage
 *
 * Strict Invariant (BYOD Policy):
 * Only transient session IDs, user preferences, and offline tokens are permitted.
 * Storing raw medical documents, bills, or prescription images to permanent disk
 * is strictly prohibited by ArogyaRakshak privacy architecture.
 */
export const getStored = readSecure;

/** Whether the phone really stored it: the caller tells the person when it did not. */
export async function setStored(key: string, value: string): Promise<boolean> {
  // Enforce BYOD zero-retention invariant against raw documents
  if (key.includes('doc_raw') || key.includes('patient_file') || value.length > 50000) {
    console.warn('[BYOD Invariant Guard] Rejected attempt to store large or raw patient file persistently.');
    return false;
  }
  try {
    const SecureStore = require('expo-secure-store') as typeof import('expo-secure-store');
    await SecureStore.setItemAsync(key, value);
    return true;
  } catch {
    return false;
  }
}
