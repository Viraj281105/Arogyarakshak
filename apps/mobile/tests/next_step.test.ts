import { describe, it } from 'node:test';
import assert from 'node:assert';
import type { GrievanceTimelineEvent } from '../src/api/types';
import { daysBetween, nextStep } from '../src/services/nextStep';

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
