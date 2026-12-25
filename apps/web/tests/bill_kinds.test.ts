import { describe, it } from 'node:test';
import assert from 'node:assert';
import { createElement } from 'react';
import { renderToString } from 'react-dom/server';
import { MoneyByKind, KIND_LABELS } from '../app/components/modules/billnyay/MoneyByKind';
import hi from '../app/i18n/locales/hi';
import mr from '../app/i18n/locales/mr';
import type { KindTotal } from '../app/shared/api-client';

const groups: KindTotal[] = [
  { kind: 'room', lines: 2, amount: 18000 },
  { kind: 'tests', lines: 3, amount: 4500 },
  { kind: 'unsorted', lines: 1, amount: 75 },
];
const show = (g?: KindTotal[]) => renderToString(createElement(MoneyByKind, { groups: g })).replace(/<!-- -->/g, '');

describe('where the money went', () => {
  it('shows each kind with its amount, and says the sorting can be wrong', () => {
    const html = show(groups);
    for (const text of ['Where the money went', 'Room, nursing and food', '₹18,000', 'Tests and scans', '₹4,500', 'Not sorted', 'can be in the wrong group'])
      assert.ok(html.includes(text), text);
  });

  it('stays out of the way when there is nothing to split', () => {
    assert.equal(show(undefined), '');
    assert.equal(show([groups[0]]), '');
  });

  it('has every kind in Hindi and Marathi', () => {
    for (const label of Object.values(KIND_LABELS)) assert.ok(hi[label] && mr[label], label);
  });
});
