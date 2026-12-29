import { describe, it } from 'node:test';
import assert from 'node:assert';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { disputeBody, hearingText, phoneGap, startForm, type DisputeForm } from '../src/services/dispute';
import type { AppealFacts, FollowUpBase } from '../src/shared/api-client';

// The rules themselves are the web's (web_twins.test.ts, apps/web/tests/dispute.test.ts); this is what the phone adds.

const FACTS = {
  policy_number: 'P-1', insurer_name: 'Ins', policy_age_years: 6, claimed_amount: 100000, denied_or_deducted_amount: 60000,
  denial_category: 'PED_NON_DISCLOSURE', denial_reason_raw: 'Not disclosed.', diagnosis: 'd', fraud_alleged: false, policy_clause_cited: true,
} as AppealFacts;
const BASE: FollowUpBase = { earlier: FACTS, current: FACTS, needsFirstDate: false, fromSaved: false };
const TODAY = '2026-12-29';
const refused = (over: Partial<DisputeForm> = {}): DisputeForm => ({ ...startForm(FACTS, FACTS, '2026-11-10'), answer: 'REFUSED', answerOn: '2026-12-10', ...over });

describe('a typed date', () => {
  it('that is no day of the calendar is refused before anything is sent', () => {
    assert.equal(phoneGap(BASE, refused(), TODAY), null);
    assert.equal(phoneGap(BASE, refused({ answerOn: '10/12/2026' }), TODAY), 'DATE');
    assert.equal(phoneGap(BASE, refused({ sentOn: '2026-02-30' }), TODAY), 'DATE');
    assert.equal(phoneGap(BASE, refused({ letterDate: '9 Dec' }), TODAY), 'DATE');
    assert.equal(phoneGap(BASE, refused({ answer: 'ASKED_FOR_PAPERS', wantedBy: 'soon' }), TODAY), 'DATE');
  });
  it('left in a field that is no longer shown does not stop the person, and is not sent', () => {
    const f = refused({ answer: 'NOTHING_YET', answerOn: 'x', letterDate: 'x', wantedBy: 'x' });
    assert.equal(phoneGap(BASE, f, TODAY), null);
    const body = disputeBody(BASE, f);
    assert.deepEqual([body.answer_on, body.papers_wanted_by, body.now], [null, null, body.earlier]);
  });
  it('and every other gap is still the web\'s', () => {
    assert.equal(phoneGap(BASE, refused({ answerOn: '2026-11-09' }), TODAY), 'ANSWER_TOO_EARLY');
    assert.equal(phoneGap(BASE, refused({ denied: 'abc' }), TODAY), 'AMOUNT');
  });
});

describe('the dispute screen', () => {
  const read = (...p: string[]) => readFileSync(join(__dirname, '..', 'src', ...p), 'utf8');
  const view = read('screens', 'bimanyay', 'DisputePath.tsx');
  const form = read('screens', 'BimaNyayScreen.tsx');

  it('shares the hearing notes whole', () => {
    const text = hearingText({ title: 'T', about: 'A', sections: [{ heading: 'H', lines: ['one', 'two'] }], footer: 'F' });
    assert.equal(text, 'T\n\nA\n\nH\none\ntwo\n\nF');
  });
  it('works from the saved facts on a later visit, and starts anew for another case', () => {
    assert.match(form, /\(\(result && analysedFacts\) \|\| appealFacts\(saved\)\) && \(\s*<DisputePath\s*key=\{`\$\{caseId \?\? ''\}:/);
  });
  it('asks one question at a time and picks no office', () => {
    assert.match(view, /plan\?\.questions\?\.\[0\]/);
    assert.match(view, /\(plan\.office\.offices \?\? \[\]\)\.map/);
  });
  it('shows a plan only for the answers and the language it was made for, and a failed request takes it away', () => {
    assert.match(view, /shown\?\.lang === language && sameAnswers\(shown\.answers, form\) \? shown\.plan : null/);
    assert.match(view, /if \(missing\) return;[^;]*setShown\(\(old\) => old && \{ \.\.\.old, answers: now \}\);/);
    assert.match(view, /setShown\(\{ plan: result, lang: language, answers: now \}\)/);
    assert.match(view, /catch \(e\) \{\s*setShown\(null\);\s*setError\(/);
  });
  it('keeps nothing of it on the phone and queues nothing', () => {
    assert.doesNotMatch(view + read('services', 'dispute.ts'), /AsyncStorage|SecureStore|enqueueAction|console\./);
  });
  it('asks what a rejection type needs, as the form does', () => {
    assert.match(view, /<RejectionQuestions type=\{form\.category\}/);
  });
});
