import { describe, it } from 'node:test';
import assert from 'node:assert';
import type { GrievanceTimelineEvent } from '../src/api/types';
import type { BimaNyayAnalysisRequest } from '../src/api/types';
import { daysBetween, nextStep } from '../src/services/nextStep';
import { buildFollowUpBody, followUpProblem, initialEdits } from '../src/services/followUp';

const ev = (tier: string, deadline_date: string, status = 'ACTIVE'): GrievanceTimelineEvent => ({ tier, title: 't', deadline_date, status, instructions: 'i' });
const EVENTS = [ev('LEVEL_1_GRO', '2026-12-20'), ev('LEVEL_2_BIMA_BHAROSA', '2027-01-20', 'PENDING'), ev('LEVEL_3_OMBUDSMAN', '2027-12-01', 'PENDING')];

describe('what to do today (mobile)', () => {
  it('counts whole calendar days with no time-zone drift', () => {
    assert.equal(daysBetween('2026-12-14', '2026-12-20'), 6);
    assert.equal(daysBetween('2026-12-31', '2027-01-01'), 1);
    assert.equal(daysBetween('2027-03-27', '2027-03-28'), 1);
  });
  it('points at the first window that has not ended', () => {
    assert.deepEqual(nextStep(EVENTS, '2026-12-14'), { kind: 'APPEAL_TO_INSURER', date: '2026-12-20', daysLeft: 6 });
    assert.equal(nextStep(EVENTS, '2026-12-21')?.kind, 'BIMA_BHAROSA');
    assert.equal(nextStep(EVENTS, '2027-01-21')?.kind, 'OMBUDSMAN');
  });
  it('says the limit has passed once the one-year limit is behind today, and never earlier steps', () => {
    const s = nextStep(EVENTS, '2027-12-05');
    assert.equal(s?.kind, 'LIMIT_PASSED');
    assert.equal(s?.daysLeft, -4);
  });
  it('skips completed steps and ignores malformed dates', () => {
    assert.equal(nextStep([ev('LEVEL_1_GRO', '2026-12-20', 'COMPLETED'), ev('LEVEL_2_BIMA_BHAROSA', '2027-01-20')], '2026-12-14')?.kind, 'BIMA_BHAROSA');
    assert.equal(nextStep([ev('LEVEL_1_GRO', 'soon')], '2026-12-14'), null);
    assert.equal(nextStep([], '2026-12-14'), null);
  });
});

const FIRST: BimaNyayAnalysisRequest = {
  policy_number: 'P-1', insurer_name: 'Example Insurer', policy_age_years: 5, claimed_amount: 100000, denied_or_deducted_amount: 60000,
  denial_category: 'PED_NON_DISCLOSURE', denial_reason_raw: 'Not disclosed.', diagnosis: 'x', fraud_alleged: null, policy_clause_cited: true, claim_number: 'C-1',
};

describe('follow-up letter request (mobile)', () => {
  it('starts from the first facts so only what changed needs touching', () => {
    const e = initialEdits(FIRST);
    assert.equal(e.reason, 'Not disclosed.');
    assert.equal(e.denied, '60000');
    assert.equal(e.fraud, 'unknown');
    assert.equal(e.clause, 'yes');
  });
  it('sends the earlier facts untouched and the new facts with the edits applied', () => {
    const body = buildFollowUpBody(FIRST, { ...initialEdits(FIRST), replyKind: 'NEW_REASON', reason: ' Fraud alleged. ', denied: '45000', fraud: 'yes', replyDate: '2026-12-10' });
    assert.deepEqual(body.earlier, FIRST);
    assert.equal(body.now.denial_reason_raw, 'Fraud alleged.');
    assert.equal(body.now.denied_or_deducted_amount, 45000);
    assert.equal(body.now.fraud_alleged, true);
    assert.equal(body.reply_date, '2026-12-10');
    assert.equal(body.first_appeal_date, null);
  });
  it('a new reason can change the type of rejection, and only that type\'s answers are sent', () => {
    const first: BimaNyayAnalysisRequest = { ...FIRST, denial_category: 'WAITING_PERIOD', waiting_period_kind: 'INITIAL', treatment_after_accident: true };
    const start = initialEdits(first);
    assert.equal(buildFollowUpBody(first, start).now.treatment_after_accident, true);
    const now = buildFollowUpBody(first, { ...start, category: 'MISSING_DOCUMENTS', rejection: { ...start.rejection, hospitalPapers: 'yes' } }).now;
    assert.equal(now.denial_category, 'MISSING_DOCUMENTS');
    assert.equal(now.missing_papers_from_hospital, true);
    assert.equal(now.waiting_period_kind, null);
  });
  it('the paid amount and the clause belong to the letter they were confirmed on (ADR-059)', () => {
    const first: BimaNyayAnalysisRequest = { ...FIRST, paid_amount: 40000, policy_clause_text: 'Clause 4.2' };
    const start = initialEdits(first);
    const now = (edits: object) => buildFollowUpBody(first, { ...start, ...edits }).now;
    assert.deepEqual([now({}).paid_amount, now({}).policy_clause_text], [40000, 'Clause 4.2']);
    assert.equal(now({ denied: '20000' }).paid_amount, null);
    assert.equal(now({ reason: 'Another reason.' }).policy_clause_text, null);
    assert.equal(now({ clause: 'no' }).policy_clause_text, null);
  });
  it('an amount with commas is read whole', () => {
    assert.equal(buildFollowUpBody(FIRST, { ...initialEdits(FIRST), denied: '45,000' }).now.denied_or_deducted_amount, 45000);
  });
  it('a no-reply follow-up repeats the first facts and carries no reply date', () => {
    const body = buildFollowUpBody(FIRST, { ...initialEdits(FIRST), replyKind: 'NO_REPLY', reason: 'ignored', replyDate: '2026-12-10', firstAppealDate: '2026-11-01' });
    assert.deepEqual(body.now, FIRST);
    assert.equal(body.reply_date, null);
    assert.equal(body.first_appeal_date, '2026-11-01');
  });
  it('refuses bad dates, an empty reason and a bad amount before sending', () => {
    const base = initialEdits(FIRST);
    assert.equal(followUpProblem(base), null);
    assert.equal(followUpProblem({ ...base, firstAppealDate: '4 Nov' }), 'DATE_INVALID');
    assert.equal(followUpProblem({ ...base, reason: '  ' }), 'REASON_REQUIRED');
    assert.equal(followUpProblem({ ...base, denied: 'abc' }), 'AMOUNT_INVALID');
    assert.equal(followUpProblem({ ...base, replyKind: 'NO_REPLY', reason: '', denied: '' }), null);
  });
});
