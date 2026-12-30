import { describe, it } from 'node:test';
import assert from 'node:assert';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { api, apiClient } from '../src/api';
import { emptyLine, toPayload } from '../src/services/medicineBill';

const read = (...path: string[]) => readFileSync(join(__dirname, '..', 'src', ...path), 'utf8');

// The whole medicine bill on the phone (ADR-067). The rules are the web's, held by web_twins.test.ts.
describe('mobile DawaCheck whole bill', () => {
  it('asks the bill route, with only what was typed', async () => {
    const real = apiClient.post;
    let asked: unknown[] = [];
    apiClient.post = (async (...args: unknown[]) => { asked = args; return {}; }) as never;
    try {
      await api.dawacheck.checkBill([toPayload({ ...emptyLine(1), name: ' Paracetamol ', strength: '500 mg', product: 'tablet|PLAIN', quantity: '10', quantityUnit: 'tablet', amount: '12.50' })]);
    } finally {
      apiClient.post = real;
    }
    assert.strictEqual(asked[0], '/api/v1/dawacheck/check-bill');
    assert.deepStrictEqual(JSON.parse(JSON.stringify(asked[1])), {
      lines: [{ name: 'Paracetamol', strength: '500 mg', form: 'tablet', release: 'PLAIN', quantity: '10', quantity_unit: 'tablet', amount_paid: '12.50' }],
    });
  });

  it('keeps no typed line: no storage, no waiting queue, no log', () => {
    const screen = read('screens', 'dawacheck', 'BillCheck.tsx');
    assert.doesNotMatch(screen, /enqueueAction|setStored|SecureStore|console\./);
  });

  it('says which salt was read past, on a compared line and on one that was not', () => {
    assert.strictEqual(read('screens', 'dawacheck', 'BillAnswer.tsx').split('{saltNote(line, tr)}').length - 1, 2);
  });

  it('starts anew for another case', () => {
    assert.match(read('screens', 'DawaCheckScreen.tsx'), /<BillCheck key=\{caseId/);
  });
});
