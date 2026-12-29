import { describe, it } from 'node:test';
import assert from 'node:assert';
import { createElement } from 'react';
import { renderToString } from 'react-dom/server';
import { Answer, PolicyClauseCheck } from '../app/components/modules/bimanyay/PolicyClauseCheck';
import type { PolicyClause, PolicyClauseAnswer } from '../app/lib/policyClause';

// Plan item I5 (ADR-066): what the person sees for each answer. All clauses are invented.

const REF = 'Clause 7.1 (Disclosure)';
const clause = (number: string, passages: PolicyClause['passages'], more: Partial<PolicyClause> = {}): PolicyClause =>
  ({ number, heading: `${number} Disclosure`, under: '7. Conditions', passages, matched_by: ['number'], end_unsure: false, cut_short: false, ...more });
const answer = (result: object | null, more: object = {}) =>
  ({ status: 'read', note: null, pages_total: 9, pages_read: 9, requires_confirmation: true, notice: '', result, ...more }) as unknown as PolicyClauseAnswer;
const show = (a: PolicyClauseAnswer, more: object = {}) =>
  renderToString(createElement(Answer, { answer: a, reference: REF, reason: 'Facts were hidden.', used: REF, savedWithCase: false, onUse: () => {}, ...more })).replace(/<!-- -->/g, '');

describe('the policy clause panel', () => {
  it("shows the insurer's words beside the policy's, with every page", () => {
    const html = show(answer({ status: 'found', clauses: [clause('7.1', [{ page: 4, text: '7.1 Disclosure\nTell us' }, { page: 5, text: 'all.' }])] }));
    for (const text of ['What the insurer says', 'Facts were hidden.', 'What your policy says', 'Tell us', 'Page 4 of the file', 'Page 5 of the file', '7. Conditions']) {
      assert.ok(html.includes(text), text);
    }
  });
  it('starts with the box unticked and the button off', () => {
    const html = show(answer({ status: 'found', clauses: [clause('7.1', [{ page: 4, text: '7.1 Disclosure' }])] }));
    assert.ok(!/checked=""/.test(html));
    assert.match(html, /<button[^>]*disabled=""[^>]*>Use this clause text/);
    assert.ok(!html.includes('saved with your case'));
  });
  it('says that the words are saved when a case is open', () => {
    const found = answer({ status: 'found', clauses: [clause('7.1', [{ page: 4, text: '7.1 Disclosure' }])] });
    assert.ok(show(found, { savedWithCase: true }).includes('saved with your case'));
  });
  it('gives each candidate its own tick and picks none', () => {
    const two = [clause('7.1', [{ page: 4, text: '7.1 Disclosure' }]), clause('7.2', [{ page: null, text: '7.2 Disclosure' }], { end_unsure: true })];
    const html = show(answer({ status: 'mismatch', clauses: two, more: 2 }));
    assert.equal(html.match(/type="checkbox"/g)?.length, 2);
    assert.ok(html.includes('do not lead to one clause') && html.includes('not sure where this clause ends') && html.includes('not shown: 2'));
  });
  it('says not found, where to read, and what to check by hand, and offers nothing to use', () => {
    const html = show(answer({ status: 'not_found', reason: 'only_mentioned', clauses: [], mentioned_on: [3, 8] }, { note: 'partial', pages_read: 6 }));
    assert.ok(html.includes('3, 8') && html.includes('6 of 9 pages') && html.includes('What to check by hand:'));
    assert.ok(!html.includes('Use this clause text') && !html.includes('checkbox'));
  });
  it('says when the file could not be read', () => {
    assert.ok(show(answer(null, { status: 'unreadable' })).includes('could not read this file'));
  });
  it('asks about the insurer\'s clause, not about words that were added to it', () => {
    const html = renderToString(createElement(PolicyClauseCheck, { clause: `${REF} – in my policy: "7.1 Disclosure"`, reason: '', savedWithCase: false, onUse: () => {} }));
    assert.ok(html.includes(`The letter names ${REF}.`));
    assert.match(html, /<label[^>]*for="bm-policy-file"/);
  });
});
