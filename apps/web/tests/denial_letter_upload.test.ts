import { describe, it, afterEach } from 'node:test';
import assert from 'node:assert';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import {
  LETTER_MAX_BYTES,
  LETTER_PATH,
  LetterReadError,
  RETRYABLE,
  checkLetterFile,
  readDenialLetter,
  toLetterError,
} from '../app/lib/denialLetter';
import { viewSource } from './viewSource';

// Task 3.2: upload a rejection letter from the BimaNyay tab. The values it returns are proposals: they must not
// reach the form or an appeal until the person confirms them (task 3.3).

const realFetch = globalThis.fetch;
afterEach(() => { globalThis.fetch = realFetch; });

function reply(status: number, body: unknown = {}, headers: Record<string, string> = {}) {
  globalThis.fetch = (async () => new Response(JSON.stringify(body), { status, headers })) as typeof fetch;
}
const letter = (name = 'letter.pdf', bytes = 100) => new File([new Uint8Array(bytes).fill(65)], name);

describe('the file is checked before it is sent', () => {
  it('accepts the types the API accepts and refuses others', () => {
    for (const name of ['a.pdf', 'a.PNG', 'a.jpg', 'a.jpeg', 'a.webp', 'a.bmp', 'a.txt']) assert.equal(checkLetterFile({ name, size: 10 }), null, name);
    for (const name of ['a.exe', 'a.docx', 'a', 'a.pdf.exe']) assert.equal(checkLetterFile({ name, size: 10 })?.kind, 'type', name);
  });
  it('refuses an empty file and one over the limit', () => {
    assert.equal(checkLetterFile({ name: 'a.pdf', size: 0 })?.kind, 'empty');
    assert.equal(checkLetterFile({ name: 'a.pdf', size: LETTER_MAX_BYTES + 1 })?.kind, 'too_large');
    assert.equal(checkLetterFile({ name: 'a.pdf', size: LETTER_MAX_BYTES }), null);
  });
  it('a refused file is never uploaded', async () => {
    let called = false;
    globalThis.fetch = (async () => { called = true; return new Response('{}'); }) as typeof fetch;
    await assert.rejects(readDenialLetter(letter('x.exe')), (e: LetterReadError) => e.kind === 'type');
    assert.equal(called, false);
  });
});

describe('what the API answers becomes a plain message', () => {
  it('a successful read returns the body as it is', async () => {
    const body = { status: 'read', facts: {}, requires_confirmation: true };
    reply(200, body);
    assert.deepEqual(await readDenialLetter(letter()), body);
  });
  it('posts a multipart file to the read endpoint', async () => {
    let seen: { url: string; init: RequestInit } | null = null;
    globalThis.fetch = (async (url: string, init: RequestInit) => { seen = { url, init }; return new Response('{}'); }) as typeof fetch;
    await readDenialLetter(letter());
    assert.ok(seen!.url.endsWith(LETTER_PATH));
    assert.equal(seen!.init.method, 'POST');
    assert.ok(seen!.init.body instanceof FormData && (seen!.init.body as FormData).get('file') instanceof File);
    assert.ok(!('Content-Type' in ((seen!.init.headers as Record<string, string>) ?? {})), 'the browser sets the multipart boundary');
  });
  const cases: Array<[number, string]> = [[400, 'empty'], [401, 'signed_out'], [413, 'too_large'], [415, 'type'], [429, 'busy'], [503, 'busy'], [500, 'other'], [404, 'other']];
  for (const [status, kind] of cases) {
    it(`HTTP ${status} is "${kind}" and shows no server text`, async () => {
      reply(status, { detail: 'internal: traceback with POL-123' });
      await assert.rejects(readDenialLetter(letter()), (e: LetterReadError) => e.kind === kind && !e.message.includes('POL-123') && !e.message.includes('traceback'));
    });
  }
  it('a busy answer carries its Retry-After seconds', async () => {
    reply(503, {}, { 'Retry-After': '10' });
    await assert.rejects(readDenialLetter(letter()), (e: LetterReadError) => e.kind === 'busy' && e.retryAfter === 10);
  });
  it('a dropped connection is "offline"', async () => {
    globalThis.fetch = (async () => { throw new TypeError('fetch failed'); }) as typeof fetch;
    await assert.rejects(readDenialLetter(letter()), (e: LetterReadError) => e.kind === 'offline');
  });
  it('only problems another attempt can fix are retryable', () => {
    assert.deepEqual([...RETRYABLE].sort(), ['busy', 'offline', 'other']);
    assert.equal(toLetterError(new Error('x')).kind, 'other');
  });
});

describe('the BimaNyay tab', () => {
  const view = viewSource('BimaNyayView');

  it('offers the upload and keeps the hand-typed form', () => {
    assert.match(view, /<LetterUpload\s+key=\{uploadKey\}/);
    for (const id of ['bm-policy', 'bm-insurer', 'bm-claimed', 'bm-denied', 'bm-reason', 'bm-claim-number']) assert.ok(view.includes(id), id);
  });
  it('says it is optional and that the letter is not kept', () => {
    assert.ok(view.includes('Start from your rejection letter (optional)'));
    assert.ok(view.includes('We do not keep your letter. It is read and then discarded.'));
  });
  it('a proposed value reaches the form only through the confirm screen', () => {
    const dir = join(process.cwd(), 'app', 'components', 'modules', 'bimanyay');
    const setters = /setPolicyNumber|setInsurerName|setClaimedAmount|setDeniedAmount|setDenialReason|setClaimNumber|setReplyDate|setDenialCategory|setClauseCited|setPaidAmount|setClauseText|setFraudAlleged|setRejection/;
    // Neither the upload step nor the confirm screen can touch the form; they hand a patch back to the view.
    assert.doesNotMatch(readFileSync(join(dir, 'LetterUpload.tsx'), 'utf-8'), setters);
    assert.doesNotMatch(readFileSync(join(dir, 'ConfirmFacts.tsx'), 'utf-8'), setters);
    // The view applies a patch in one function, and that function is only ever given to the confirm screen.
    assert.equal((view.match(/const applyLetterValues = /g) ?? []).length, 1);
    assert.equal((view.match(/applyLetterValues/g) ?? []).length, 3, 'definition, one use as onApply, nothing else');
    assert.match(view, /onApply=\{applyLetterValues\}/);
    // The read result is shown only on the confirm screen, never copied field by field.
    assert.doesNotMatch(view, /letterRead\.facts/);
  });
  it('the file input is labelled, announces progress politely, and is the focus target after a reset', () => {
    const upload = readFileSync(join(process.cwd(), 'app', 'components', 'modules', 'bimanyay', 'LetterUpload.tsx'), 'utf-8');
    assert.match(upload, /<label className="input-label" htmlFor="bm-letter-file">/);
    assert.match(upload, /aria-live="polite"/);
    assert.match(upload, /inputRef\.current\?\.focus\(\)/);
    assert.match(upload, /accept=\{LETTER_EXTENSIONS\.join\(","\)\}/);
  });
});

describe('the claim number and letter date reach the appeal drafts (task 3.5)', () => {
  it('the analyze request carries both, as typed or confirmed, and null when empty', () => {
    const view = viewSource('BimaNyayView');
    assert.match(view, /\.\.\.letterFacts\(\{ paidAmount, clauseText, clauseCited \}\),\s+claim_number: claimNumber\.trim\(\) \|\| null,\s+insurer_letter_date: replyDate \|\| null,/);
    // The policy number is never sent as the claim number (week plan 1.5).
    assert.doesNotMatch(view, /claim_number: policyNumber/);
  });
});

// Task 3.7: "None of these" reveals a text box, and focus must move into it (docs/design/denial-letter-confirm.md, 7).
import { readFileSync as readSrc } from 'node:fs';
import { join as joinPath } from 'node:path';
describe('the check screen moves focus to the box that "None of these" reveals', () => {
  const src = readSrc(joinPath(__dirname, '..', 'app', 'components', 'modules', 'bimanyay', 'ConfirmFacts.tsx'), 'utf8');
  it('focuses the text input after choosing to type it', () => {
    assert.match(src, /update\(chooseCandidate\(row, TYPED\)\); focusWhenShown\(id\)/);
    assert.match(src, /setTimeout\(\(\) => document\.getElementById\(id\)\?\.focus\(\), 0\)/);
  });
});
