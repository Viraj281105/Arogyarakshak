import { afterEach, describe, it } from 'node:test';
import assert from 'node:assert';
import { createElement } from 'react';
import { renderToString } from 'react-dom/server';
import { Findings, PolicyCheck } from '../app/components/modules/daavisetu/PolicyLimits';
import { translator } from '../app/i18n/format';
import hi from '../app/i18n/locales/hi';
import mr from '../app/i18n/locales/mr';
import type { PaperRead } from '../app/lib/casePaper';
import type { ClaimFact } from '../app/shared/api-client';
import {
  checkCoverage, COVERAGE_PATH, findingText, knownPlan, NOTHING_PLANNED, notOnPaper, policyRows, readPlan, severalValues, wordsOf, type CoverageCheck, type Finding, type TypedPlan,
} from '../app/lib/coverage';

// Plan item P5 (ADR-083): only ticked values are compared, and each warning shows the policy's words. The policy is invented.

const realFetch = globalThis.fetch;
afterEach(() => { globalThis.fetch = realFetch; });

const field = (name: string, kind: string, value: string | null, fact: object = {}) =>
  ({ name, kind, page: value ? 2 : null, fact_key: null, fact: { state: value ? 'found' : 'not_found', value, quote: value && `Printed: ${value}`, candidates: [], ...fact } });
const line = (more: object) => ({ kind: 'sub_limit', text: 'Cataract : Rs. 40,000 per eye', name: 'Cataract', limit: 'Rs. 40,000 per eye', page: 2, ...more });
const READ = {
  status: 'read', note: null, disagreements: [],
  reading: {
    document_type: 'policy_schedule',
    fields: [
      field('insurer_name', 'text', 'Invented Insurer'),
      field('sum_insured', 'amount', '500000'),
      field('room_rent_limit', 'text', '1% of Sum Insured per day'),
      field('co_payment', 'text', null, { state: 'unclear', candidates: ['10%', '20%'] }),
      field('waiting_initial', 'text', null),
    ],
    lines: [line({}), line({ limit: null })],
    more_lines: 0,
  },
} as unknown as PaperRead;
const plan = (typed: Partial<TypedPlan>) => readPlan({ ...NOTHING_PLANNED, ...typed });
const finding = (more: object): Finding => ({ topic: 'room', outcome: 'warning', because: 'ABOVE_ROOM_LIMIT', figures: {}, needs: [], words: [{ field: 'room_rent_limit', value: '1%', quote: 'Room Rent : 1%', page: 2 }], ...more }) as unknown as Finding;
const english = translator(undefined);
const render = (element: Parameters<typeof renderToString>[0]) => renderToString(element).replace(/<!-- -->/g, '');

describe('what can be ticked', () => {
  it('is what the policy gives once, with its words', () => {
    assert.deepStrictEqual(policyRows(READ).map((r) => [r.id, r.words.field, r.words.value, r.words.page]), [
      ['sum_insured', 'sum_insured', '500000', 2], ['room_rent_limit', 'room_rent_limit', '1% of Sum Insured per day', 2], ['limit-0', 'sub_limit', 'Rs. 40,000 per eye', 2],
    ]);
    assert.ok(policyRows(READ).every((r) => r.words.quote.includes(r.words.value === '500000' ? 'Printed' : r.words.value)));
    assert.deepStrictEqual(severalValues(READ).map((f) => f.name), ['co_payment']);
    assert.deepStrictEqual(notOnPaper(READ).map((f) => f.name), ['waiting_initial']);
  });
  it('starts with nothing ticked, so nothing can be sent', () => {
    const html = render(createElement(PolicyCheck, { read: READ, cost: '60000' }));
    assert.ok(!/type="checkbox"[^>]*checked/.test(html));
    assert.match(html, /<button[^>]*disabled=""[^>]*>Compare with my policy/);
    assert.match(html, /value="60000"/);
    assert.match(html, /The paper gives more than one: 10% \/ 20%\. Ask the insurer which one counts/);
    assert.match(html, /Not found on this paper: First waiting period/);
  });
  it('says so when the file could not be read or holds no limits', () => {
    assert.match(render(createElement(PolicyCheck, { read: { ...READ, reading: null } as unknown as PaperRead, cost: '' })), /We could not read this file/);
    const none = { ...READ, reading: { ...READ.reading!, fields: [], lines: [] } } as PaperRead;
    assert.match(render(createElement(PolicyCheck, { read: none, cost: '' })), /We found no limits on this paper/);
  });
});

describe('the plan', () => {
  it('sends only what was typed or answered', () => {
    assert.deepStrictEqual(plan({}), { plan: {}, wrong: [] });
    assert.deepStrictEqual(plan({ estimated_cost: '₹ 1,20,000', already_claimed: '0', days: '3', admission_date: '2027-01-31', after_accident: 'no', had_before: 'yes' }).plan,
      { estimated_cost: 120000, already_claimed: 0, days: 3, admission_date: '2027-01-31', after_accident: false, had_before: true });
  });
  it('names the boxes it cannot use', () => {
    for (const typed of [{ estimated_cost: 'about 5000' }, { days: '0' }, { days: '400' }, { admission_date: '2027-02-30' }, { admission_date: '31/01/2027' }, { admission_date: '1999-12-31' }, { insured_since: '0026-01-01' }, { already_claimed: '-5' }]) {
      const got = plan(typed);
      assert.deepStrictEqual(got.wrong, Object.keys(typed), JSON.stringify(typed));
      assert.deepStrictEqual(got.plan, {});
    }
    assert.deepStrictEqual(plan({ insured_since: '1998-06-01' }).wrong, []);
  });
});

describe('the sentences', () => {
  const FULL = { limit: 5000, charge: 8000, difference: 3000, total: 12000, percent: 62.5, since: '2026-04-01', until: '2028-04-01', per_day_assumed: true, each: true };
  const ALL = ['OUTSIDE_PERIOD', 'INSIDE_PERIOD', 'ADMISSION_DAY_NOT_KNOWN', 'ABOVE_SUM_INSURED', 'WITHIN_SUM_INSURED', 'WITHIN_IF_NOTHING_CLAIMED', 'COST_NOT_KNOWN', 'ABOVE_ROOM_LIMIT',
    'WITHIN_ROOM_LIMIT', 'ROOM_CHARGE_NOT_KNOWN', 'ROOM_TYPE', 'NO_ROOM_LIMIT', 'YOU_PAY_A_SHARE', 'SHARE_SOMETIMES', 'NO_SHARE', 'ABOVE_TREATMENT_LIMIT', 'WITHIN_TREATMENT_LIMIT', 'WAIT_RUNS', 'WAIT_OVER',
    'NO_WAIT', 'WAIT_NOT_FOR_THIS', 'WAIT_IF_LISTED', 'WAIT_IF_HAD_BEFORE', 'WAIT_NOT_AFTER_ACCIDENT', 'WAIT_LONGER_THAN_RULES', 'COVER_START_NOT_KNOWN', 'EARLIER_COVER_MAY_COUNT', 'NEEDS_SUM_INSURED', 'NOT_UNDERSTOOD'];
  it('fills every figure in, in three languages', () => {
    for (const tr of [english, translator(hi), translator(mr)])
      for (const because of ALL)
        for (const text of findingText(tr, finding({ because, figures: FULL, needs: ['insured_since', 'on_the_list'] }), (iso) => iso)) assert.ok(text && !/[{}]|undefined|null/.test(text), `${because}: ${text}`);
  });
  it('leaves out what is not known', () => {
    assert.strictEqual(findingText(english, finding({ because: 'YOU_PAY_A_SHARE', figures: { percent: 10 } }), String).length, 1);
    assert.deepStrictEqual(findingText(english, finding({ because: 'COVER_START_NOT_KNOWN' }), String).length, 1);
    assert.deepStrictEqual(findingText(english, finding({ figures: { limit: 5000, charge: 8000, difference: 3000, percent: 62.5 } }), String), [
      'The room costs ₹8,000 a day and the limit is ₹5,000. You may have to pay ₹3,000 a day yourself.',
      'Some policies then also pay only 62.5% of other charges. Read the wording of yours, or ask for a room within the limit.',
    ]);
  });
  it('never says that something is covered or will be paid', () => {
    const said = ALL.flatMap((because) => findingText(english, finding({ because, figures: FULL }), String)).join(' ');
    assert.ok(!/\bcovered\b|will pay|will be paid|approved\./i.test(said));
  });
});

describe('the answer', () => {
  const CHECK = { findings: [finding({ figures: { limit: 5000, charge: 8000, difference: 3000, percent: 62.5 } }), finding({ topic: 'co_payment', outcome: 'fits', because: 'NO_SHARE', words: [{ field: 'co_payment', value: 'Nil', quote: 'Co-pay : Nil', page: null }] })], not_checked: ['waiting_specific'] } as unknown as CoverageCheck;
  it('shows the words of the policy with each finding, and what was not compared', () => {
    const html = render(createElement(Findings, { check: CHECK, day: String }));
    assert.match(html, /Your policy may not pay all of this: 1/);
    assert.match(html, /<blockquote[^>]*>Room Rent : 1%<\/blockquote>/);
    assert.match(html, /<blockquote[^>]*>Co-pay : Nil<\/blockquote>/);
    assert.match(html, /Not compared, because no value was ticked for it: Waiting period for listed diseases/);
    assert.match(html, /It is not a promise that the insurer will pay/);
  });
  it('shows one line of the policy once', () => {
    const line = { field: 'period_start', value: '2026-04-01', quote: 'Period : 01/04/2026 to 31/03/2027', page: 1 };
    assert.strictEqual(wordsOf(finding({ words: [line, { ...line, field: 'period_end', value: '2027-03-31' }] })).length, 1);
    assert.strictEqual(wordsOf(finding({ words: [line, { ...line, page: 2 }] })).length, 2);
  });
  it('comes from the check route, whose own error text is not shown', async () => {
    let sent: { url: string; body: string } | null = null;
    globalThis.fetch = (async (url: string, init: RequestInit) => { sent = { url, body: String(init.body) }; return new Response(JSON.stringify(CHECK)); }) as typeof fetch;
    const policy = policyRows(READ).slice(0, 1).map((r) => r.words);
    assert.strictEqual((await checkCoverage({ policy, plan: {} })).findings.length, 2);
    assert.ok(sent!.url.endsWith(COVERAGE_PATH));
    assert.deepStrictEqual(JSON.parse(sent!.body), { policy, plan: {} });
    globalThis.fetch = (async () => new Response('{"detail":"internal words"}', { status: 500 })) as typeof fetch;
    await assert.rejects(checkCoverage({ policy, plan: {} }), (e: Error) => !/internal/.test(e.message));
  });
});

// Plan item K6 (ADR-084): what the case already holds is not asked again.
describe('a planned stay that the case already knows', () => {
  const held = (key: string, value: string) => ({ key, value, source: 'typed', quote: null, confirmed_at: '2026-12-01T10:00:00Z', earlier: [] }) as unknown as ClaimFact;
  const FACTS = [held('admission_date', '2027-01-20'), held('treatment_after_accident', 'NO'), held('policy_start', '2026-04-01')];

  it('takes the day of admission and the answer about an accident, and nothing that is only similar', () => {
    assert.deepStrictEqual(knownPlan(FACTS), { admission_date: '2027-01-20', after_accident: 'no' });
    assert.deepStrictEqual(knownPlan([]), {});
  });

  it('fills the fields and says where the values come from', () => {
    const html = render(createElement(PolicyCheck, { read: READ, cost: '60000', facts: FACTS }));
    assert.match(html, /value="2027-01-20"/);
    assert.match(html, /<option value="no" selected="">/);
    assert.strictEqual(html.match(/from your case/g)?.length, 2);
    assert.doesNotMatch(render(createElement(PolicyCheck, { read: READ, cost: '60000' })), /from your case/);
  });
});
