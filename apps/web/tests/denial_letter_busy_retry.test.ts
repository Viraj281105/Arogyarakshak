import { describe, it, afterEach } from 'node:test';
import assert from 'node:assert';
import { BUSY_RETRIES, LETTER_PATH, LetterReadError, busyWaitSeconds, readDenialLetterPatiently } from '../app/lib/denialLetter';

// Stress run 2026-12-15: the letter reader reads one image at a time and answers 503 "busy" with Retry-After.
// The screen now waits and tries again by itself (twice) before it asks the person to press the button.

const realFetch = globalThis.fetch;
afterEach(() => { globalThis.fetch = realFetch; });

const letter = () => new File([new Uint8Array(50).fill(65)], 'letter.jpg');
const ok = () => new Response(JSON.stringify({ status: 'read', facts: {}, requires_confirmation: true }), { status: 200 });
const busy = (retryAfter?: string) => new Response('{}', { status: 503, headers: retryAfter ? { 'Retry-After': retryAfter } : {} });

/** Answers from a script, one response per call; returns the call count. */
function script(...answers: Array<() => Response>) {
  const state = { calls: 0 };
  // A 401 also makes the app check the session (a different URL); only requests to the reader are counted.
  globalThis.fetch = (async (url: string) => {
    if (!String(url).endsWith(LETTER_PATH)) return new Response('{}', { status: 401 });
    return answers[Math.min(state.calls++, answers.length - 1)]();
  }) as typeof fetch;
  return state;
}
const sleeps: number[] = [];
const sleep = async (ms: number) => { sleeps.push(ms); };
const fresh = () => { sleeps.length = 0; };

describe('waiting before another attempt', () => {
  it('uses the seconds the server asks for, between 2 and 15', () => {
    assert.equal(busyWaitSeconds(10), 10);
    assert.equal(busyWaitSeconds(0), 2);
    assert.equal(busyWaitSeconds(1), 2);
    assert.equal(busyWaitSeconds(600), 15);
  });
  it('uses 10 seconds when the server gives no figure', () => assert.equal(busyWaitSeconds(null), 10));
});

describe('a busy reader is retried by itself', () => {
  it('a letter that is read at once is not retried and nobody waits', async () => {
    fresh();
    const s = script(ok);
    const got = await readDenialLetterPatiently(letter(), { sleep });
    assert.equal(got.status, 'read');
    assert.equal(s.calls, 1);
    assert.deepEqual(sleeps, []);
  });

  it('one busy answer, then a read: waits the Retry-After time once', async () => {
    fresh();
    const s = script(() => busy('7'), ok);
    const got = await readDenialLetterPatiently(letter(), { sleep });
    assert.equal(got.status, 'read');
    assert.equal(s.calls, 2);
    assert.deepEqual(sleeps, [7000]);
  });

  it('tells the screen how long it will wait and which attempt is next', async () => {
    fresh();
    script(() => busy('10'), () => busy('10'), ok);
    const seen: Array<[number, number, number]> = [];
    await readDenialLetterPatiently(letter(), { sleep, onWait: (s, a, of) => seen.push([s, a, of]) });
    assert.deepEqual(seen, [[10, 2, BUSY_RETRIES + 1], [10, 3, BUSY_RETRIES + 1]]);
  });

  it('gives up after the retries and then shows the busy message with its wait', async () => {
    fresh();
    const s = script(() => busy('10'));
    await assert.rejects(readDenialLetterPatiently(letter(), { sleep }), (e: LetterReadError) => e.kind === 'busy' && e.retryAfter === 10);
    assert.equal(s.calls, BUSY_RETRIES + 1);
    assert.equal(sleeps.length, BUSY_RETRIES);
  });

  it('retries can be switched off', async () => {
    fresh();
    const s = script(() => busy('10'));
    await assert.rejects(readDenialLetterPatiently(letter(), { sleep, retries: 0 }), (e: LetterReadError) => e.kind === 'busy');
    assert.equal(s.calls, 1);
    assert.deepEqual(sleeps, []);
  });
});

describe('only a busy reader is retried', () => {
  for (const [status, kind] of [[429, 'busy'], [401, 'signed_out'], [413, 'too_large'], [415, 'type'], [500, 'other']] as const) {
    it(`${status} is shown at once`, async () => {
      fresh();
      const s = script(() => new Response('{}', { status, headers: { 'Retry-After': '5' } }));
      await assert.rejects(readDenialLetterPatiently(letter(), { sleep }), (e: LetterReadError) => e.kind === kind);
      assert.equal(s.calls, 1, 'one request only');
      assert.deepEqual(sleeps, []);
    });
  }
  it('a dropped connection is shown at once', async () => {
    fresh();
    let calls = 0;
    globalThis.fetch = (async () => { calls++; throw new TypeError('network'); }) as typeof fetch;
    await assert.rejects(readDenialLetterPatiently(letter(), { sleep }), (e: LetterReadError) => e.kind === 'offline');
    assert.equal(calls, 1);
  });
  it('a refused file is never uploaded, busy or not', async () => {
    fresh();
    const s = script(ok);
    await assert.rejects(readDenialLetterPatiently(new File(['x'], 'letter.exe'), { sleep }), (e: LetterReadError) => e.kind === 'type');
    assert.equal(s.calls, 0);
  });
});

describe('leaving the screen stops the waiting', () => {
  it('an aborted wait ends with no further request', async () => {
    fresh();
    const s = script(() => busy('10'), ok);
    const controller = new AbortController();
    const abortingSleep = async () => { controller.abort(); };
    await assert.rejects(readDenialLetterPatiently(letter(), { sleep: abortingSleep, signal: controller.signal }), (e: Error) => e.name === 'AbortError');
    assert.equal(s.calls, 1);
  });
  it('an already aborted signal sends nothing', async () => {
    const s = script(ok);
    const controller = new AbortController();
    controller.abort();
    await assert.rejects(readDenialLetterPatiently(letter(), { signal: controller.signal }), (e: Error) => e.name === 'AbortError');
    assert.equal(s.calls, 0);
  });
});
