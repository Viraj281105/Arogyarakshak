import { afterEach, describe, it } from 'node:test';
import assert from 'node:assert';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import {
  CLAUSE_FIELD_CHARS, POLICY_CLAUSE_PATH, checkPolicyFile, clauseFieldValue, findPolicyClause, insurersClause, resultSentence,
  type PolicyClause, type PolicyClauseResult,
} from '../app/lib/policyClause';
import type { LetterReadError } from '../app/lib/denialLetter';

// Plan item I5 (ADR-066): the insurer's clause beside the person's own policy. All clauses are invented.

const realFetch = globalThis.fetch;
afterEach(() => { globalThis.fetch = realFetch; });

const policy = (name = 'policy.pdf') => new File([new Uint8Array(10).fill(65)], name);
const clause = (text: string, more: Partial<PolicyClause> = {}): PolicyClause =>
  ({ number: '7.1', heading: '7.1 Disclosure', under: null, passages: [{ page: 4, text }], matched_by: ['number'], end_unsure: false, cut_short: false, ...more });
const REF = 'Clause 7.1 (Disclosure)';

describe('the upload', () => {
  it('sends the file and the reference as a form', async () => {
    let seen: { url: string; init: RequestInit } | null = null;
    globalThis.fetch = (async (url: string, init: RequestInit) => { seen = { url, init }; return new Response('{"status":"unreadable"}'); }) as typeof fetch;
    await findPolicyClause(policy(), REF);
    assert.ok(seen!.url.endsWith(POLICY_CLAUSE_PATH) && !seen!.url.includes('7.1'));
    const body = seen!.init.body as FormData;
    assert.ok(body.get('file') instanceof File);
    assert.equal(body.get('clause_reference'), REF);
  });
  it('turns every refusal into a sentence about a policy, not a letter', async () => {
    for (const [status, kind] of [[400, 'empty'], [401, 'signed_out'], [413, 'too_large'], [415, 'type'], [429, 'busy'], [503, 'busy'], [500, 'other']] as const) {
      globalThis.fetch = (async () => new Response('{"detail":"internal words"}', { status })) as typeof fetch;
      await assert.rejects(findPolicyClause(policy(), REF), (e: LetterReadError) => e.kind === kind && !/letter|internal/i.test(e.message), String(status));
    }
    globalThis.fetch = (async () => { throw new TypeError('x'); }) as typeof fetch;
    await assert.rejects(findPolicyClause(policy(), REF), (e: LetterReadError) => e.kind === 'offline');
  });
  it('refuses a wrong file before sending it', () => {
    assert.equal(checkPolicyFile({ name: 'p.docx', size: 5 })?.kind, 'type');
    assert.equal(checkPolicyFile({ name: 'p.pdf', size: 0 })?.kind, 'empty');
    assert.equal(checkPolicyFile({ name: 'p.pdf', size: 5 }), null);
  });
});

describe('what goes into the clause field', () => {
  it("keeps the insurer's reference apart from the policy's words", () => {
    const value = clauseFieldValue(REF, clause('7.1 Disclosure\nTell us all.'), 'in my policy, page 4 of the file');
    assert.equal(value, 'Clause 7.1 (Disclosure) – in my policy, page 4 of the file: "7.1 Disclosure Tell us all."');
    assert.equal(insurersClause(value!), REF);
    assert.equal(insurersClause(REF), REF);
  });
  it('gives whole sentences of a long clause and marks the rest', () => {
    const text = `7.1 Disclosure Tell us all. ${'More words here. '.repeat(40)}`;
    const value = clauseFieldValue(REF, clause(text), 'in my policy')!;
    assert.ok(value.length <= CLAUSE_FIELD_CHARS && value.endsWith('More words here. [...]"'), value);
  });
  it('gives the heading when no sentence fits, and nothing when the heading does not', () => {
    assert.equal(clauseFieldValue(REF, clause(`7.1 Disclosure ${'word '.repeat(100)}`), 'in my policy'), `${REF} – in my policy: "7.1 Disclosure"`);
    assert.equal(clauseFieldValue('x'.repeat(295), clause('7.1 Disclosure'), 'in my policy'), null);
  });
  it('never passes a shortened clause off as the whole', () => {
    const value = clauseFieldValue(REF, clause('7.1 Disclosure Tell us all.', { cut_short: true }), 'in my policy')!;
    assert.ok(!value.includes('Tell us all."'), value);
  });
  it('leaves out words that name the code of another exclusion, because the rules read codes in this field', () => {
    const other = clauseFieldValue(REF, clause('7.1 Disclosure See also Code-Excl01.'), 'in my policy');
    assert.equal(other, `${REF} – in my policy: "7.1 Disclosure"`);
    const own = clauseFieldValue('Excl01', clause('4.1 Early illness (Code-Excl01) Not paid.', { heading: '4.1 Early illness (Code-Excl01)' }), 'in my policy');
    assert.ok(own!.includes('Not paid.'));
  });
});

describe('the panel', () => {
  const view = readFileSync(join(__dirname, '..', 'app', 'components', 'modules', 'BimaNyayView.tsx'), 'utf8');
  const panel = readFileSync(join(__dirname, '..', 'app', 'components', 'modules', 'bimanyay', 'PolicyClauseCheck.tsx'), 'utf8');

  it('has a sentence for every answer', () => {
    const reasons = ['reference_not_understood', 'not_there', 'only_mentioned', 'part_not_found', 'columns_mixed'] as const;
    const answers = [
      ...(['found', 'several', 'mismatch'] as const).map((status) => ({ status })),
      ...reasons.map((reason) => ({ status: 'not_found' as const, reason })),
    ];
    const sentences = answers.map((a) => resultSentence(a as PolicyClauseResult));
    assert.equal(new Set(sentences).size, answers.length);
  });
  it('is loaded only when needed, and only after the letter was checked', () => {
    assert.match(view, /dynamic\(\(\) => import\("\.\/bimanyay\/PolicyClauseCheck"\)/);
    assert.ok(!/^import[^;]*PolicyClauseCheck/m.test(view));
    assert.match(view, /!letterRead && clauseCited !== "no" && clauseText\.trim\(\) !== ""/);
  });
  it('uses a clause only after the person ticked it', () => {
    assert.match(panel, /disabled=\{!checked \|\| used === value\} onClick=\{\(\) => onUse\(value\)\}/);
    assert.equal(panel.match(/onUse\(/g)?.length, 1);
  });
  it('has a label, moves the focus to the answer and tells a screen reader', () => {
    assert.match(panel, /htmlFor="bm-policy-file"/);
    assert.match(panel, /headingRef\.current\?\.focus\(\)/);
    assert.match(panel, /aria-live="polite"/);
    assert.match(panel, /role="status"/);
  });
});
