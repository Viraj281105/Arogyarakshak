import { describe, it } from 'node:test';
import assert from 'node:assert';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { createElement } from 'react';
import { renderToString } from 'react-dom/server';
import { OperationPackage, PLACE_LABELS, RESULTS, NOTES } from '../app/components/modules/billnyay/OperationPackage';
import hi from '../app/i18n/locales/hi';
import mr from '../app/i18n/locales/mr';
import type { PackageView } from '../app/shared/api-client';

const line = (item_name: string, charged: number, clause: string | null) => ({ line_id: item_name, item_name, charged, clause });
const view: PackageView = {
  document: 'Document 1 (.pdf)',
  operations: [{ line_id: 'o', item_name: 'Appendicectomy', charged: 40000, code: 'AG045', name: 'Appendicectomy', reference: 20900 }],
  groups: [
    { place: 'included', amount: 23000, lines: [line('OT Charges', 23000, 'Operation theatre charges (Annexure II)')] },
    { place: 'separate', amount: 9000, lines: [line('Mesh', 9000, 'Implants (Annexure II)')] },
  ],
  billed: 63000, reference: 20900, difference: 42100, days_covered: 7,
};
const show = (views?: PackageView[]) => renderToString(createElement(OperationPackage, { views })).replace(/<!-- -->/g, '');

describe('the operation and what was billed with it', () => {
  it('shows the sum, the CGHS rate, and each group with the words of the document', () => {
    const html = show([view]);
    for (const text of ['Appendicectomy', '₹63,000', '₹20,900', '₹42,100', 'up to 7 days', 'OT Charges', 'Operation theatre charges (Annexure II)', 'Mesh', 'Document 1 (.pdf)'])
      assert.ok(html.includes(text), text);
  });

  it('says that it is not binding and fits only a stay for this operation', () => {
    assert.match(show([view]), /only if you were admitted for this operation/);
    assert.match(show([view]), /does not bind a private hospital/);
  });

  it('gives no figure when the two cannot be compared', () => {
    const html = show([{ ...view, reference: null, difference: null, no_comparison: 'longer_stay', days_stayed: 9 }]);
    assert.match(html, /the stay was 9 days/);
    assert.ok(!html.includes('₹63,000') && !html.includes('₹0'));
  });

  it('keeps each amount in one piece, apart from its label', () => {
    assert.match(show([view]), /<summary><span>Counted in the CGHS price: <span class="code-tabular">₹23,000<\/span><\/span><\/summary>/);
    const css = readFileSync(join(__dirname, '..', 'app', 'globals.css'), 'utf8');
    assert.match(css, /\.bn-questions \.code-tabular \{ white-space: nowrap; \}/);
  });

  it('marks only the words of the document as English', () => {
    const named = { ...view, groups: [{ place: 'separate' as const, amount: 9000, lines: [line('Mesh', 9000, NOTES.named)] }] };
    assert.ok(show([view]).includes('lang="en"'));
    assert.ok(show([named]).includes(NOTES.named) && !show([named]).includes('lang="en"'));
    const rules = readFileSync(join(__dirname, '..', '..', '..', 'packages', 'billnyay', 'billnyay', 'package_view.py'), 'utf8');
    for (const text of [NOTES.named, NOTES.namedIn]) assert.ok(rules.includes(`"${text}"`), text);
  });

  it('stays out of the way without an operation', () => {
    assert.equal(show(undefined), '');
    assert.equal(show([]), '');
  });

  it('is there in Hindi and Marathi', () => {
    for (const text of [...Object.values(PLACE_LABELS), ...Object.values(RESULTS), ...Object.values(NOTES)]) assert.ok(hi[text] && mr[text], text);
  });
});
