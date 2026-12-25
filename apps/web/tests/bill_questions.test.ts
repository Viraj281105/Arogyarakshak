import { describe, it } from 'node:test';
import assert from 'node:assert';
import { createElement } from 'react';
import { renderToString } from 'react-dom/server';
import { BillQuestions } from '../app/components/modules/billnyay/BillQuestions';
import { AuditResults } from '../app/components/modules/billnyay/AuditResults';
import type { BillChecks } from '../app/shared/api-client';

const line = (item_name: string, charged: number) => ({ line_id: item_name, item_name, charged });
const checks = {
  findings: [
    { kind: 'repeated_line', document: 'Document 2 (.pdf)', lines: [line('CBC', 500), line('CBC', 500)], lines_total: 1000 },
    { kind: 'total_differs', lines: [], lines_total: 82000, stated_total: 85000, difference: 3000 },
    { kind: 'more_days_than_stay', lines: [line('Room Rent 5 days', 22500)], lines_total: 22500, days_billed: 5, days_possible: 4, admission: '2026-09-03', discharge: '2026-09-06' },
    { kind: 'beside_package', lines: [line('OT Charges', 9000)], lines_total: 9000, package: line('Appendectomy Package', 65000) },
  ],
  not_checked: [],
} as unknown as BillChecks;
const show = (c: BillChecks | undefined) => renderToString(createElement(BillQuestions, { checks: c })).replace(/<!-- -->/g, '');

describe('questions about a bill that need no rate', () => {
  it('shows each question with its lines and figures, and says it is not proof', () => {
    const html = show(checks);
    for (const text of ['Questions to ask the hospital', 'not proof of a mistake', 'CBC', '2 times', '₹82,000', '₹85,000', '₹3,000', '5 days', '03/09/2026', 'Room Rent 5 days', '₹22,500', 'Appendectomy Package', 'OT Charges', 'Document 2 (.pdf)'])
      assert.ok(html.includes(text), text);
  });

  it('says which check could not be made', () => {
    const html = show({ findings: [], not_checked: [{ check: 'total', reason: 'no_total' }, { check: 'days', reason: 'no_dates' }] } as BillChecks);
    assert.ok(html.includes('could not check whether the lines add up') && html.includes('could not check the number of days'));
    assert.ok(!html.includes('found nothing to ask'));
  });

  it('says so when nothing was found, and shows nothing for an audit without these checks', () => {
    assert.ok(show({ findings: [], not_checked: [] }).includes('found nothing to ask'));
    assert.strictEqual(show(undefined), '');
  });

  it('is part of the audit result only when the bill has lines', () => {
    const audit = { case_id: 'c', total_charged: 0, total_benchmark: 0, benchmarked_charged: 0, potential_savings: 0, deviations_count: 0, benchmarked_count: 0, unmatched_count: 0, unmatched_amount: 0, audit_items: [], bill_checks: { findings: [], not_checked: [] } };
    assert.ok(!renderToString(createElement(AuditResults, { currentLang: 'en', audit })).includes('found nothing to ask'));
    const item = { item_name: 'x', charged: 1, cghs_benchmark: null, deviation_percentage: 0, is_deviation: false, benchmarked: false, status: 'not_benchmarked' as const };
    assert.ok(renderToString(createElement(AuditResults, { currentLang: 'en', audit: { ...audit, audit_items: [item], bill_checks: checks } })).includes('Questions to ask the hospital'));
  });
});
