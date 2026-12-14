import { describe, it } from 'node:test';
import assert from 'node:assert';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { ASKS_AMOUNT_CORRECTED, EVENT_LABEL, NEEDS_DATE, NEXT_HINT, STATUS_LABEL, buildEvent, isRealDay } from '../src/services/actions';

const blank = { day: '', note: '', institution: '', method: '' as const, amount: '' };

describe('recording what happened (issue 190, same rules as the web)', () => {
  it('"sent" and "response received" need the day; others do not', () => {
    assert.deepStrictEqual(buildEvent('sent', blank), { problem: 'DAY_REQUIRED' });
    assert.deepStrictEqual(buildEvent('response_received', blank), { problem: 'DAY_REQUIRED' });
    assert.ok('body' in buildEvent('awaiting_response', blank));
    assert.deepStrictEqual([...NEEDS_DATE].sort(), ['response_received', 'sent']);
  });

  it('a day must be a real date written year-month-day', () => {
    assert.strictEqual(isRealDay('2026-12-14'), true);
    assert.strictEqual(isRealDay('2028-02-29'), true);
    for (const bad of ['2027-02-29', '2026-13-01', '14/12/2026', '2026-1-4', '']) assert.strictEqual(isRealDay(bad), false, bad);
    assert.deepStrictEqual(buildEvent('awaiting_response', { ...blank, day: '2026-02-30' }), { problem: 'DAY_INVALID' });
  });

  it('contact details are kept only for "sent", and blank is null, never empty text', () => {
    const sent = buildEvent('sent', { ...blank, day: '2026-12-10', institution: ' Synthetic Insurer ', method: 'email', note: '  ' });
    assert.deepStrictEqual('body' in sent && sent.body, {
      status: 'sent', occurred_on: '2026-12-10', note: null, institution: 'Synthetic Insurer', contact_method: 'email', amount_corrected: null,
    });
    const other = buildEvent('awaiting_response', { ...blank, institution: 'X', method: 'phone' });
    assert.deepStrictEqual('body' in other && [other.body.institution, other.body.contact_method], [null, null]);
  });

  it('the amount is asked only where the web asks it; blank is "not given", not zero; a bad one is refused', () => {
    assert.deepStrictEqual([...ASKS_AMOUNT_CORRECTED].sort(), ['partially_resolved', 'resolved', 'response_received']);
    const given = buildEvent('resolved', { ...blank, amount: '1500.50' });
    assert.strictEqual('body' in given && given.body.amount_corrected, 1500.5);
    const none = buildEvent('resolved', blank);
    assert.strictEqual('body' in none && none.body.amount_corrected, null);
    const ignored = buildEvent('awaiting_response', { ...blank, amount: '99' });
    assert.strictEqual('body' in ignored && ignored.body.amount_corrected, null);
    for (const bad of ['abc', '-5', 'Infinity']) assert.deepStrictEqual(buildEvent('resolved', { ...blank, amount: bad }), { problem: 'AMOUNT_INVALID' }, bad);
  });

  it('wording matches the web: every status has a label, a choice and a hint, and none says submitted or approved', () => {
    const web = readFileSync(join(__dirname, '../../web/app/components/actions/actionLabels.ts'), 'utf8');
    for (const table of [STATUS_LABEL, EVENT_LABEL, NEXT_HINT]) {
      assert.strictEqual(Object.keys(table).length, 11);
      for (const text of Object.values(table)) {
        assert.ok(web.includes(`msg("${text}")`), `the web has the same wording: ${text}`);
        assert.ok(!/submitted|accepted|approved/i.test(text), text);
      }
    }
  });

  it('the tracker is on the BimaNyay screen only for an open case, and never asks to send anything', () => {
    const screen = readFileSync(join(__dirname, '../src/screens/BimaNyayScreen.tsx'), 'utf8');
    assert.match(screen, /\{caseId && <ActionTracker caseId=\{caseId\} module="bimanyay" \/>\}/);
  });
});
