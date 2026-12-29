import { afterEach, describe, it } from 'node:test';
import assert from 'node:assert';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { paperFacts, paperPath, paperRows, readPaper, shownValue, type PaperRead } from '../src/services/casePaper';
import type { LetterReadError } from '../src/services/denialLetter';
import { chosenPaper } from '../src/services/paper';

// Plan item K4 (ADR-077). The rules are the web's (web_twins.test.ts); this is what the phone adds. All papers are invented.

const real = globalThis.fetch;
afterEach(() => { globalThis.fetch = real; });
const paper = chosenPaper({ uri: 'content://docs/7', type: 'application/pdf', extension: '', size: 900 }, false);
const source = (...path: string[]) => readFileSync(join(__dirname, '..', 'src', ...path), 'utf8');

describe('reading a paper on the phone', () => {
  it('sends the file and the kind of paper to the open case', async () => {
    let sent: { url: string; body: FormData } | null = null;
    globalThis.fetch = (async (url: string, init: { body: FormData }) => {
      sent = { url, body: init.body };
      return new Response('{"status":"unreadable"}', { status: 200 });
    }) as never;
    await readPaper('CASE/1', 'prescription', paper);
    assert.ok(sent!.url.endsWith(paperPath('CASE/1')) && sent!.url.includes('CASE%2F1'));
    assert.strictEqual(sent!.body.get('document_type'), 'prescription');
    assert.ok(sent!.body.get('file'));
  });
  it('speaks of a paper, not of a letter, when it goes wrong', async () => {
    for (const [status, kind] of [[400, 'empty'], [413, 'too_large'], [415, 'type'], [500, 'other']] as const) {
      globalThis.fetch = (async () => new Response('{"detail":"internal words"}', { status })) as never;
      await assert.rejects(readPaper('C', 'policy_schedule', paper), (e: LetterReadError) => e.kind === kind && !/letter|internal/i.test(e.message), String(status));
    }
  });
  it('keeps nothing until it is ticked, and nothing of a prescription', () => {
    const read = { reading: { fields: [{ name: 'policy_number', kind: 'text', fact_key: 'policy_number', fact: { state: 'found', value: 'AB/12' } }] } } as unknown as PaperRead;
    const rows = paperRows(read);
    assert.deepStrictEqual(paperFacts('policy_schedule', rows), []);
    const ticked = rows.map((r) => ({ ...r, ticked: true }));
    assert.deepStrictEqual(paperFacts('policy_schedule', ticked), [{ key: 'policy_number', value: 'AB/12', source: 'policy_schedule' }]);
    assert.deepStrictEqual(paperFacts('prescription', ticked), []);
    assert.strictEqual(shownValue('500000', 'amount', 'en-IN'), '₹5,00,000');
  });
});

describe('the papers screen', () => {
  const view = source('screens', 'tracking', 'PaperReader.tsx');
  const form = source('screens', 'BimaNyayScreen.tsx');
  it('saves only from the button behind the ticks', () => {
    assert.strictEqual(view.match(/saveClaimFacts\(/g)?.length, 1);
    assert.match(view, /const facts = paperFacts\(kind, keepable\)/);
    assert.match(view, /disabled=\{facts\.length === 0 \|\| saving !== 'no'\}/);
  });
  it('starts anew for another case, and puts only what was just ticked into the form above', () => {
    assert.match(form, /<PaperReader key=\{`paper-\$\{caseId\}`\} caseId=\{caseId\} onKept=\{paperKept\} \/>/);
    assert.match(form, /const kept = now\.filter\(\(fact\) => ticked\.some\(\(t\) => t\.key === fact\.key\)\);/);
  });
  it('says that a prescription is not saved, and copies it without advice', () => {
    assert.match(view, /Nothing of a prescription is saved\./);
    assert.match(view, /Ask your doctor or pharmacist what to take and how\./);
  });
});
