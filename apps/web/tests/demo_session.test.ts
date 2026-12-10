import { describe, it, beforeEach } from 'node:test';
import assert from 'node:assert';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import {
  _resetDemoSessionForTests,
  demoStatusRetryDelay,
  getDemoCredentials,
  getDemoKey,
  loadDemoStatusOnce,
  setDemoCredentials,
  setDemoKey,
} from '../app/lib/demoSession';
import type { DemoCredentials, DemoStatus } from '../app/lib/demo';

const STATUS: DemoStatus = { demo_mode: true, banner: 'DEMO MODE', simulated: [], scenarios: [], governance_configured: true };
const err = (status: number) => Object.assign(new Error(`HTTP ${status}`), { status, statusCode: status });
const noSleep = async () => {};

describe('Demo status survives rate limiting (defect: HTTP 429 hid the demo banner)', () => {
  beforeEach(() => _resetDemoSessionForTests());

  it('retries after a 429 and returns the status', async () => {
    let calls = 0;
    const fetcher = async () => {
      calls += 1;
      if (calls < 3) throw err(429);
      return STATUS;
    };
    const got = await loadDemoStatusOnce(fetcher, noSleep);
    assert.deepStrictEqual(got, STATUS);
    assert.strictEqual(calls, 3);
  });

  it('asks the server once per tab: later callers reuse the answer', async () => {
    let calls = 0;
    const fetcher = async () => {
      calls += 1;
      return STATUS;
    };
    await loadDemoStatusOnce(fetcher, noSleep);
    await loadDemoStatusOnce(fetcher, noSleep);
    await Promise.all([loadDemoStatusOnce(fetcher, noSleep), loadDemoStatusOnce(fetcher, noSleep)]);
    assert.strictEqual(calls, 1);
  });

  it('does not retry a refusal such as 401 and does not cache the failure', async () => {
    let calls = 0;
    const failing = async () => {
      calls += 1;
      throw err(401);
    };
    await assert.rejects(loadDemoStatusOnce(failing, noSleep));
    assert.strictEqual(calls, 1);
    assert.deepStrictEqual(await loadDemoStatusOnce(async () => STATUS, noSleep), STATUS);
  });

  it('retries rate limits, network loss and server errors with growing, capped delays', () => {
    assert.ok((demoStatusRetryDelay(429, 0) ?? 0) > 0);
    assert.ok((demoStatusRetryDelay(0, 0) ?? 0) > 0);
    assert.ok((demoStatusRetryDelay(503, 0) ?? 0) > 0);
    assert.ok((demoStatusRetryDelay(429, 3) ?? 0) > (demoStatusRetryDelay(429, 0) ?? 0));
    assert.ok((demoStatusRetryDelay(429, 5) ?? Infinity) <= 30_000);
    assert.strictEqual(demoStatusRetryDelay(401, 0), null);
    assert.strictEqual(demoStatusRetryDelay(404, 0), null);
    assert.strictEqual(demoStatusRetryDelay(429, 99), null, 'gives up eventually');
  });
});

describe('Demo credentials and key survive page changes (defect: lost on navigation)', () => {
  beforeEach(() => _resetDemoSessionForTests());

  it('keeps the one-time credentials and operator key in tab memory', () => {
    const creds = { warning: 'w', reviewers: {}, institution: { institution_id: 'i', name: 'n', institution_token: 't' }, playbook_id: 'p' } as DemoCredentials;
    assert.strictEqual(getDemoCredentials(), null);
    setDemoCredentials(creds);
    setDemoKey('k');
    assert.strictEqual(getDemoCredentials(), creds);
    assert.strictEqual(getDemoKey(), 'k');
  });

  it('never writes them to web storage', () => {
    const src = readFileSync(join(process.cwd(), 'app', 'lib', 'demoSession.ts'), 'utf-8');
    assert.ok(!/localStorage|sessionStorage|document\.cookie|indexedDB/.test(src));
  });
});
