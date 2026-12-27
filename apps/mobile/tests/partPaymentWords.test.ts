import assert from 'node:assert';
import { describe, it } from 'node:test';
import type { Calculation } from '../src/shared/api-client';
import { calculationTitle, fitText, GROUP_LABEL, POLICY_PROBLEM, policyNotes, STEP_LABEL } from '../src/services/partPaymentWords';

// ADR-061: a part payment worked out from the policy. These words compare two amounts and accuse nobody.

const calc = (part: Partial<Calculation>): Calculation => ({ room_method: 'room_only', steps: [], total: 100, difference: 0, fit: 'exact', item_sets: [], item_set_count: 0, ...part });
const set = { line_indexes: [1], descriptions: ['Gloves'], total: 5 };
const notes = (part: object) => policyNotes({ room_check: 'not_asked', outcome: 'no_match', whole_percent: null, policy: {}, ...part } as never).map((n) => n.key);

describe('a part payment in words (mobile)', () => {
  it('says how the total compares, with the size of the gap', () => {
    assert.match(fitText(calc({}))[0].key, /This fits the amount/);
    assert.deepEqual(fitText(calc({ fit: 'more', difference: -1200.5 }))[0].vars, { total: '₹100', difference: '₹1,200.50' });
    assert.match(fitText(calc({ fit: 'less', difference: 40 }))[0].key, /with no explanation/);
    assert.equal(fitText(calc({ fit: 'less', difference: 40 })).length, 1);
    assert.equal(fitText(calc({ fit: 'less', difference: 40, item_set_count: 9 }))[1].vars.count, 9);
  });
  it('says when it fits only with lines that were not covered', () => {
    assert.match(fitText(calc({ item_sets: [set], item_set_count: 1 }))[1].key, /only if these lines/);
    assert.equal(fitText(calc({ item_sets: [set, set], item_set_count: 2 }))[1].vars.count, 2);
  });
  it('explains a room limit that was not used and points to a round percentage', () => {
    assert.match(notes({ room_check: 'no_room_line', policy: { room_limit_per_day: 1 } })[0], /No line on this bill/);
    assert.match(notes({ room_check: 'within_limit', policy: { room_limit_per_day: 1 } })[0], /cuts nothing/);
    assert.match(notes({ whole_percent: 10 })[0], /co-payment of \{percent\}%/);
    assert.match(notes({})[0], /Look in your policy/);
    assert.deepEqual(notes({ outcome: 'one_match' }), []);
    assert.deepEqual(notes({ policy: { co_payment_percent: 0 } }), [], 'they said it has none');
  });
  it('never says the insurer was right or wrong', () => {
    const all = [
      ...Object.values(GROUP_LABEL), ...Object.values(POLICY_PROBLEM), ...Object.values(STEP_LABEL),
      ...(['room_only', 'related_charges', 'everything_but_medicines', null] as const).map((room_method) => calculationTitle({ room_method })),
      ...(['exact', 'less', 'more'] as const).flatMap((fit) => fitText(calc({ fit, item_set_count: 9 })).map((w) => w.key)),
      ...notes({ room_check: 'no_room_line', whole_percent: 10 }), ...notes({ room_check: 'within_limit' }),
    ];
    for (const text of all) assert.doesNotMatch(text, /wrong|unfair|illegal|correct|must pay|owe/i, text);
  });
});
