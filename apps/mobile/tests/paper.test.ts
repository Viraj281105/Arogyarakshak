import { afterEach, describe, it } from 'node:test';
import assert from 'node:assert';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { LetterReadError } from '../src/services/denialLetter';
import { chosenPaper, MAX_PAPER_BYTES, paperProblem, photoPaper } from '../src/services/paper';
import { findPolicyClause, POLICY_CLAUSE_PATH } from '../src/services/policyClause';

const source = (...path: string[]) => readFileSync(join(__dirname, '..', 'src', ...path), 'utf8');
const real = globalThis.fetch;
afterEach(() => { globalThis.fetch = real; });

const picked = { uri: 'content://docs/12', type: 'application/pdf', extension: '', size: 2000 };

describe('a paper chosen on the phone', () => {
  it('is named after its kind, never after the person\'s file', () => {
    assert.strictEqual(chosenPaper({ ...picked, uri: 'file:///Sharma%20cancer.pdf' }, true).name, 'paper.pdf');
    assert.strictEqual(chosenPaper({ ...picked, type: null, extension: '.JPG' }, true).name, 'paper.jpg');
    assert.strictEqual(photoPaper({ uri: 'file:///a.jpg', mimeType: 'image/jpeg' }).name, 'paper.jpg');
  });
  it('is refused before it is sent when it cannot be read or is too large', () => {
    assert.strictEqual(paperProblem(chosenPaper({ ...picked, type: 'application/msword', extension: '.doc' }, false)), 'type');
    assert.strictEqual(paperProblem(chosenPaper({ ...picked, size: MAX_PAPER_BYTES + 1 }, false)), 'too_large');
    assert.strictEqual(paperProblem(chosenPaper(picked, false)), null);
  });
  it('is not called empty when the phone only cannot tell its size', () => {
    assert.strictEqual(paperProblem(chosenPaper({ ...picked, size: 0 }, false)), null);
  });
  it('is only deleted when it is the app\'s own copy', () => {
    assert.match(source('services', 'paper.ts'), /if \(!paper\.ours\) return;/);
    assert.match(source('services', 'pickPaper.ts'), /chosenPaper\(result, Platform\.OS === 'ios'\)/);
    assert.match(source('hooks', 'usePaper.ts'), /return \(\) => \{\s*left\.current = true;\s*running\.current\?\.abort\(\);\s*drop\(\);/);
  });
});

describe('looking up the clause in the person\'s policy', () => {
  const paper = chosenPaper(picked, false);
  it('asks with the clause and the file', async () => {
    let sent: FormData | null = null;
    globalThis.fetch = (async (url: string, init: { body: FormData }) => {
      assert.ok(url.endsWith(POLICY_CLAUSE_PATH));
      sent = init.body;
      return new Response('{"status":"read"}', { status: 200 });
    }) as never;
    await findPolicyClause(paper, `Clause 4.2 ${'x'.repeat(400)}`);
    assert.strictEqual(String(sent!.get('clause_reference')).length, 300);
    assert.ok(sent!.get('file'));
  });
  it('says in its own words what went wrong, and waits only for a busy reader', async () => {
    let calls = 0;
    const answer = (status: number) => { globalThis.fetch = (async () => { calls++; return new Response('{"detail":"server words"}', { status }); }) as never; };
    const slept: number[] = [];
    const sleep = async (ms: number) => { slept.push(ms); };
    answer(413);
    await assert.rejects(findPolicyClause(paper, 'Clause 4.2', { sleep }), (e: LetterReadError) => e.kind === 'too_large' && /policy wording on its own/.test(e.message) && e.vars.limit === 10);
    assert.deepStrictEqual([calls, slept.length], [1, 0]);
    answer(503);
    await assert.rejects(findPolicyClause(paper, 'Clause 4.2', { sleep }), (e: LetterReadError) => e.kind === 'busy');
    assert.deepStrictEqual([calls, slept.length], [4, 2]);
  });
  it('a clause reaches the form only from the button behind the tick', () => {
    const view = source('screens', 'bimanyay', 'PolicyClauseCheck.tsx');
    assert.strictEqual(view.match(/onUse\(/g)?.length, 1);
    assert.match(view, /disabled=\{!checked \|\| used === value\} onPress=\{\(\) => onUse\(value\)\}/);
    assert.match(source('screens', 'BimaNyayScreen.tsx'), /<PolicyClauseCheck key=\{caseId \?\? ''\} clause=\{clauseText\} reason=\{denialReason\}[^>]*onUse=\{setClauseText\}/);
  });
  it('a chooser that fails says so, and a value cannot be switched while it is being saved', () => {
    assert.match(source('hooks', 'usePaper.ts'), /pickPaper\(\)\.then\(\s*\(paper\) => [^\n]*\n\s*\(\) => setPhase\(\{ name: 'error'/);
    assert.match(source('screens', 'tracking', 'PaperReader.tsx'), /onPick=\{\(value\) => saving !== 'busy' && change\(/);
  });
});
