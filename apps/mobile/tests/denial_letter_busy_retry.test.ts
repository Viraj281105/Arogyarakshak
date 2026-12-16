import { describe, it, afterEach } from 'node:test';
import assert from 'node:assert';
import {
  BUSY_RETRIES, LETTER_PATH, LetterReadError, busyWaitSeconds, readDenialLetterPatiently,
} from '../src/services/denialLetter';

// Stress run 2026-12-15: the letter reader reads one image at a time and answers 503 "busy". The phone waits and
// tries again by itself (twice) before it asks the person to press "Try again". The shared client does not expose
// the Retry-After header, so the wait is the server's own 10 seconds.

const realFetch = globalThis.fetch;
afterEach(() => { globalThis.fetch = realFetch; });

const photo = { uri: 'file:///cache/letter.jpg', mimeType: 'image/jpeg' };
const ok = () => new Response(JSON.stringify({ status: 'read', facts: {}, requires_confirmation: true }), { status: 200, headers: { 'Content-Type': 'application/json' } });
const answer = (status: number) => () => new Response(JSON.stringify({ detail: 'x' }), { status, headers: { 'Content-Type': 'application/json' } });

function script(...answers: Array<() => Response>) {
  const state = { calls: 0 };
  globalThis.fetch = (async (url: unknown) => {
    assert.ok(String(url).endsWith(LETTER_PATH), String(url));
    return answers[Math.min(state.calls++, answers.length - 1)]();
  }) as typeof fetch;
  return state;
}
const sleeps: number[] = [];
const sleep = async (ms: number) => { sleeps.push(ms); };
const fresh = () => { sleeps.length = 0; };

describe('waiting before another attempt', () => {
  it('is 10 seconds', () => assert.strictEqual(busyWaitSeconds(), 10));
});

describe('a busy reader is retried by itself', () => {
  it('a letter that is read at once is not retried and nobody waits', async () => {
    fresh();
    const s = script(ok);
    const got = await readDenialLetterPatiently(photo, { sleep });
    assert.strictEqual(got.status, 'read');
    assert.strictEqual(s.calls, 1);
    assert.deepStrictEqual(sleeps, []);
  });

  it('one busy answer, then a read: waits once', async () => {
    fresh();
    const s = script(answer(503), ok);
    const got = await readDenialLetterPatiently(photo, { sleep });
    assert.strictEqual(got.status, 'read');
    assert.strictEqual(s.calls, 2);
    assert.deepStrictEqual(sleeps, [10000]);
  });

  it('tells the screen how long it will wait and which attempt is next', async () => {
    fresh();
    script(answer(503), answer(503), ok);
    const seen: Array<[number, number, number]> = [];
    await readDenialLetterPatiently(photo, { sleep, onWait: (s, a, of) => seen.push([s, a, of]) });
    assert.deepStrictEqual(seen, [[10, 2, BUSY_RETRIES + 1], [10, 3, BUSY_RETRIES + 1]]);
  });

  it('gives up after the retries and then shows the busy message', async () => {
    fresh();
    const s = script(answer(503));
    await assert.rejects(readDenialLetterPatiently(photo, { sleep }), (e: LetterReadError) => e.kind === 'busy');
    assert.strictEqual(s.calls, BUSY_RETRIES + 1);
    assert.strictEqual(sleeps.length, BUSY_RETRIES);
  });

  it('retries can be switched off', async () => {
    fresh();
    const s = script(answer(503));
    await assert.rejects(readDenialLetterPatiently(photo, { sleep, retries: 0 }), (e: LetterReadError) => e.kind === 'busy');
    assert.strictEqual(s.calls, 1);
    assert.deepStrictEqual(sleeps, []);
  });
});

describe('only a busy reader is retried', () => {
  for (const [status, kind] of [[429, 'busy'], [401, 'signed_out'], [413, 'too_large'], [415, 'type'], [400, 'empty'], [500, 'other']] as const) {
    it(`${status} is shown at once`, async () => {
      fresh();
      const s = script(answer(status));
      await assert.rejects(readDenialLetterPatiently(photo, { sleep }), (e: LetterReadError) => e.kind === kind);
      assert.strictEqual(s.calls, 1, 'one request only');
      assert.deepStrictEqual(sleeps, []);
    });
  }
  it('a dropped connection is shown at once', async () => {
    fresh();
    let calls = 0;
    globalThis.fetch = (async () => { calls++; throw new TypeError('network'); }) as typeof fetch;
    await assert.rejects(readDenialLetterPatiently(photo, { sleep }), (e: LetterReadError) => e.kind === 'offline');
    assert.strictEqual(calls, 1);
  });
});

describe('leaving the screen stops the waiting', () => {
  it('an aborted wait ends with no further request', async () => {
    fresh();
    const s = script(answer(503), ok);
    const controller = new AbortController();
    await assert.rejects(
      readDenialLetterPatiently(photo, { sleep: async () => { controller.abort(); }, signal: controller.signal }),
      (e: Error) => e.name === 'AbortError',
    );
    assert.strictEqual(s.calls, 1);
  });
  it('an already aborted signal sends nothing', async () => {
    const s = script(ok);
    const controller = new AbortController();
    controller.abort();
    await assert.rejects(readDenialLetterPatiently(photo, { signal: controller.signal }), (e: Error) => e.name === 'AbortError');
    assert.strictEqual(s.calls, 0);
  });
});
