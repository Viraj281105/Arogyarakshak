import { describe, it } from 'node:test';
import assert from 'node:assert';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { draftFromPhoto, edited, lineProblem, settled, type PhotoMedicine } from '../src/services/medicineBill';

// Plan item M4 on the phone (ADR-078). The rules are the web's, held by web_twins.test.ts and tested there; here: that this form uses them.

const read = (...path: string[]) => readFileSync(join(__dirname, '..', 'src', ...path), 'utf8');
const STRIP = {
  line: { name: 'Paracetamol', strength: '650 mg', amount_paid: '30.75' },
  name_words: 'Paracetamol IP 650 mg', strength_words: 'Paracetamol IP 650 mg', price_words: 'MRP Rs. 30.75', strength_choices: [], price_choices: [],
} as unknown as PhotoMedicine;

describe('a medicine photo on the phone', () => {
  it('blocks the comparison until name, strength and price are ticked', () => {
    let line = draftFromPhoto(1, STRIP);
    for (const field of ['name', 'strength', 'amount'] as const) {
      assert.match(lineProblem(line) ?? '', /tick what is right/);
      line = edited(line, settled(line, field, true));
    }
    assert.strictEqual(lineProblem(line), null);
  });

  it('every change goes through the rule that keeps the other ticks waiting', () => {
    assert.match(read('screens', 'dawacheck', 'BillCheck.tsx'), /edited\(l, c\)/);
    const line = read('screens', 'dawacheck', 'BillLine.tsx');
    for (const key of ['name', 'strength', 'amount']) assert.ok(line.includes(`{fromPhoto('${key}'`), key);
  });

  it('is read by the reader that keeps nothing, and makes no case', () => {
    const reader = read('screens', 'dawacheck', 'PhotoReader.tsx');
    assert.match(reader, /\/api\/v1\/dawacheck\/medicines\/read/);
    assert.doesNotMatch(reader, /enqueueAction|setStored|SecureStore|console\./);
    assert.doesNotMatch(read('screens', 'DawaCheckScreen.tsx'), /CameraScan/);
  });
});
