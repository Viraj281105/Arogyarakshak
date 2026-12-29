import { describe, it, beforeEach } from 'node:test';
import assert from 'node:assert';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import {
  setCaseAccessToken,
  getCaseAccessToken,
  clearCaseAccessToken,
  hydrateCaseAccessTokens,
} from '../src/api/caseAuth';

const screenSrc = readFileSync(join(process.cwd(), 'src', 'screens', 'DaaviSetuScreen.tsx'), 'utf-8');
const hookSrc = readFileSync(join(process.cwd(), 'src', 'hooks', 'useOfflineQueue.ts'), 'utf-8');
const caseAuthSrc = readFileSync(join(process.cwd(), 'src', 'api', 'caseAuth.ts'), 'utf-8');

describe('SEC-08: file downloads are authorised by the session header', () => {
  const downloadSrc = readFileSync(join(process.cwd(), 'src', 'api', 'download.ts'), 'utf-8');

  it('downloads go through the one authenticated helper, not a bare link', () => {
    assert.ok(/downloadCaseFile\(/.test(screenSrc));
    assert.ok(!/Linking\.openURL/.test(screenSrc));
    assert.ok(/headers: sessionHeaders\(\)/.test(downloadSrc));
  });

  it('the temporary copy is deleted after sharing, and nothing about it is logged', () => {
    assert.ok(/finally \{\s*await FileSystem\.deleteAsync/.test(downloadSrc));
    assert.ok(!/console\./.test(downloadSrc));
  });
});

describe('SEC-14: case access tokens survive an app restart (persisted, not memory-only)', () => {
  beforeEach(() => {
    clearCaseAccessToken('CASE-persist-test-1');
    clearCaseAccessToken('CASE-persist-test-2');
  });

  it('setCaseAccessToken and getCaseAccessToken still round-trip synchronously within a session', () => {
    setCaseAccessToken('CASE-persist-test-1', 'token-abc');
    assert.strictEqual(getCaseAccessToken('CASE-persist-test-1'), 'token-abc');
  });

  it('clearCaseAccessToken removes the token from the in-memory store', () => {
    setCaseAccessToken('CASE-persist-test-2', 'token-xyz');
    clearCaseAccessToken('CASE-persist-test-2');
    assert.strictEqual(getCaseAccessToken('CASE-persist-test-2'), undefined);
  });

  it('hydrateCaseAccessTokens is exported and resolves without throwing', async () => {
    // In this plain Node test environment there is no real SecureStore backing (no RN
    // runtime) — the module degrades gracefully (logs a warning, in-memory store still
    // works for the session) rather than crashing every caller that merely imports
    // caseAuth.ts. The real persistence round-trip is exercised on-device.
    await assert.doesNotReject(hydrateCaseAccessTokens());
  });

  it('hydrateCaseAccessTokens never overwrites a token already set in memory this session', async () => {
    setCaseAccessToken('CASE-persist-test-1', 'freshest-token');
    await hydrateCaseAccessTokens();
    assert.strictEqual(getCaseAccessToken('CASE-persist-test-1'), 'freshest-token');
  });

  it('the token store is backed by expo-secure-store, the same mechanism the offline queue uses', () => {
    assert.ok(
      /expo-secure-store/.test(caseAuthSrc),
      'caseAuth.ts must persist through expo-secure-store, not an ad-hoc/insecure store'
    );
  });

  it('setCaseAccessToken persists to secure storage, not only to the in-memory Map', () => {
    assert.ok(
      /persistTokenInBackground/.test(caseAuthSrc),
      'setCaseAccessToken must write through to secure storage'
    );
  });

  it('the offline queue hydrates tokens before the queue is read, so no replay runs without them (SEC-14)', () => {
    assert.match(hookSrc, /read: \(\) => hydrateCaseAccessTokens\(\)[^\n]*\.then\(\(\) => getStored\(QUEUE_STORAGE_KEY\)\)/);
  });
  // A 401 or 403 is kept, not retried on every check, and holds nothing back: tests/offline_queue.test.ts.
});
