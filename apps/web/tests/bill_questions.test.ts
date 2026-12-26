import { describe, it } from 'node:test';
import assert from 'node:assert';
import { createElement } from 'react';
import { renderToString } from 'react-dom/server';
import { AskList } from '../app/components/modules/billnyay/AskList';
import { AuditResults } from '../app/components/modules/billnyay/AuditResults';
import { viewSource } from './viewSource';
import type { AuditResponse, AuditResultItem } from '../app/components/modules/billnyay/types';
import type { BillQuestion, Ticks } from '../app/shared/api-client';

const line = (item_name: string, charged: number) => ({ line_id: item_name, item_name, charged });
const item = (p: Partial<AuditResultItem>): AuditResultItem => ({
  item_name: 'x', charged: 0, cghs_benchmark: null, deviation_percentage: 0, is_deviation: false, benchmarked: false, status: 'not_benchmarked', ...p,
});
const question = (about: BillQuestion['about'], index: number, amount: number, suggested = true): BillQuestion => ({ id: `${about}:${index}`, about, index, amount, suggested });

const audit = {
  case_id: 'c', total_charged: 0, total_benchmark: 0, benchmarked_charged: 0, potential_savings: 0, deviations_count: 0, benchmarked_count: 0, unmatched_count: 0, unmatched_amount: 0,
  audit_items: [
    item({ item_name: 'Sundries', charged: 50000 }),
    item({ item_name: 'MRI Brain', charged: 12000, cghs_benchmark: 2750, benchmarked: true, status: 'overcharged', is_deviation: true }),
    item({ item_name: 'Ward', charged: 4000, cghs_benchmark: 4500, benchmarked: true, status: 'within_benchmark' }),
    item({ item_name: 'Nursing', charged: 800, cghs_benchmark: 0, benchmarked: true, status: 'bundled', is_deviation: true }),
  ],
  bill_checks: {
    findings: [
      { kind: 'repeated_line', document: 'Document 2 (.pdf)', lines: [line('CBC', 500), line('CBC', 500)], lines_total: 1000 },
      { kind: 'total_differs', lines: [], lines_total: 82000, stated_total: 85000, difference: 3000 },
      { kind: 'more_days_than_stay', lines: [line('Room Rent 5 days', 22500)], lines_total: 22500, days_billed: 5, days_possible: 4, admission: '2026-09-03', discharge: '2026-09-06' },
      { kind: 'beside_package', lines: [line('OT Charges', 9000)], lines_total: 9000, package: line('Appendectomy Package', 65000) },
    ],
    not_checked: [],
  },
  packages: [{ operations: [{ item_name: 'Knee Replacement', charged: 40000, code: 'OR1', name: 'Knee', reference: 35000 }], groups: [], billed: 63000, reference: 35000, difference: 28000, days_covered: 7 }],
  questions: [
    question('package', 0, 28000), question('finding', 2, 22500), question('line', 1, 9250), question('finding', 3, 9000), question('finding', 1, 3000),
    question('line', 3, 800), question('finding', 0, 500), question('line', 0, 50000, false),
  ],
} as unknown as AuditResponse;

const letter = (ticks: Ticks = {}, writing = false) => ({ ticks, onTick: () => {}, onWrite: () => {}, writing });
const list = (a: AuditResponse, l = letter()) => renderToString(createElement(AskList, { audit: a, letter: l, startOpen: true })).replace(/<!-- -->/g, '');
const result = (a: AuditResponse, l?: ReturnType<typeof letter>) => renderToString(createElement(AuditResults, { currentLang: 'en', audit: a, letter: l })).replace(/<!-- -->/g, '');

describe('what is worth asking the hospital', () => {
  it('names each point, its amount and a plain question, in the order the server gave', () => {
    const html = list(audit);
    const order = ['₹28,000 above the CGHS package rate', '₹22,500 for these lines', '₹9,250 above the CGHS rate', '₹9,000 billed separately', '₹3,000 difference', '₹800 billed separately', '₹500 billed again'];
    const places = order.map((text) => html.indexOf(text));
    assert.ok(places.every((p, i) => p > (places[i - 1] ?? -1)), String(places));
    for (const text of [
      'Knee Replacement', '₹63,000', 'Room Rent 5 days', '03/09/2026', 'MRI Brain', '₹12,000', '₹2,750', 'Appendectomy Package', 'OT Charges', '₹85,000', 'The total on the bill', 'Nursing', 'CBC', '2 times', 'Document 2 (.pdf)',
    ]) assert.ok(html.includes(text), text);
  });

  it('does not repeat the one line a point is already named after', () => {
    assert.strictEqual(list(audit).split('Room Rent 5 days').length - 1, 1);
    assert.ok(list(audit).includes('OT Charges'));
  });

  it('marks only the first point as the biggest', () => {
    const html = list(audit);
    assert.strictEqual(html.split('>Biggest<').length, 2);
    assert.ok(html.indexOf('>Biggest<') < html.indexOf('Room Rent 5 days'));
  });

  it('says that these are questions and that CGHS rates do not cap a private hospital', () => {
    assert.match(list(audit), /not proof of a mistake[^<]*do not cap what a private hospital may charge/);
  });

  it('shows five points first, and says how many there are', () => {
    const html = renderToString(createElement(AskList, { audit, letter: letter() })).replace(/<!-- -->/g, '');
    assert.ok(html.includes('₹3,000 difference') && !html.includes('₹800 billed separately'));
    assert.ok(html.includes('Show all 7 points') && html.includes('aria-expanded="false"'));
  });

  it('does not list a line that was not compared as worth asking', () => {
    assert.ok(!list(audit).includes('Sundries'));
  });

  it('says so when nothing stands out, and which check could not be made', () => {
    const none = { ...audit, questions: [], bill_checks: { findings: [], not_checked: [{ check: 'total', reason: 'no_total' }, { check: 'days', reason: 'no_dates' }] } } as unknown as AuditResponse;
    const html = list(none);
    for (const text of ['nothing that stands out', 'could not check whether the lines add up', 'could not check the number of days']) assert.ok(html.includes(text), text);
  });
});

describe('the points in the letter', () => {
  it('ticks every point worth asking at first, and counts them on the button', () => {
    const html = list(audit);
    assert.strictEqual(html.split('checked=""').length - 1, 7);
    assert.ok(html.includes('Write the letter to the hospital (7)'));
  });

  it('follows what the person ticked, also a line that was not suggested', () => {
    const html = list(audit, letter({ 'package:0': false, 'line:0': true, 'finding:0': false }));
    assert.strictEqual(html.split('checked=""').length - 1, 5);
    assert.ok(html.includes('Write the letter to the hospital (6)'));
  });

  it('cannot be written without a point, or twice at once', () => {
    const none = Object.fromEntries((audit.questions ?? []).map((q) => [q.id, false]));
    assert.match(list(audit, letter(none)), /<button[^>]*disabled=""[^>]*>Write the letter to the hospital \(0\)/);
    assert.ok(list(audit, letter(none)).includes('Tick at least one point'));
    assert.match(list(audit, letter({}, true)), /<button[^>]*disabled=""/);
  });

  it('offers a question for a line that was not compared, unticked, and none for a line at the rate', () => {
    const html = result(audit, letter());
    assert.strictEqual(html.split('Put this question in the letter</label>').length - 1, 1);
    assert.ok(html.includes('aria-label="Put this question in the letter: Sundries"'));
    assert.ok(html.includes('Ask what this covers, how many were given, and the price of each.'));
  });
});

describe('the letter and the audit it was written from', () => {
  const view = viewSource('BillNyayView');
  it('drops a letter to the hospital when a tick changes, the audit runs again, or an answer lands while it is written', () => {
    assert.match(view, /handleTick = [\s\S]{0,200}changeLetters\(\{ type: "points" \}\)/);
    assert.match(view, /handleRunAudit = [\s\S]{0,260}changeLetters\(\{ type: "audit" \}\)/);
    assert.match(view, /showNewAudit = [\s\S]{0,120}changeLetters\(\{ type: "audit" \}\)/);
    assert.match(view, /const \{ audits \} = letters;[\s\S]{0,400}\{ type: "written", letter, audits \}/);
  });

  it('shows the letter to the hospital and the appeal side by side, each with its own PDF', () => {
    const card = viewSource('BillNyayView');
    assert.match(view, /appealData=\{letters\.hospital\}[\s\S]{0,200}appealData=\{letters\.appeal\}/);
    assert.match(card, /letterPath\(caseId, "pdf", kind\)/);
    assert.match(card, /aria-labelledby=\{titleId\}/);
  });
});

describe('the whole result', () => {
  it('starts with what to ask, then every line in one of three groups', () => {
    const html = result(audit, letter());
    const places = ['Worth asking the hospital', 'Every line on the bill', 'Above the CGHS rate, or counted in another charge (2)', 'Compared, and not above the CGHS rate (1)', 'Not compared with a rate (1)'].map((t) => html.indexOf(t));
    assert.ok(places.every((p, i) => p > (places[i - 1] ?? -1)), String(places));
  });

  it('shows nothing to ask for a bill without lines, and still loads an audit from before this list', () => {
    assert.ok(!result({ ...audit, audit_items: [], questions: [] }).includes('Worth asking'));
    assert.ok(result({ ...audit, questions: undefined }).includes('nothing that stands out'));
  });
});
