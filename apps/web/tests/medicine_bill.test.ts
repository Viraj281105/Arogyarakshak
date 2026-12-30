import { describe, it } from 'node:test';
import assert from 'node:assert';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import hi from '../app/i18n/locales/hi';
import { translator } from '../app/i18n/format';
import {
  asksPackSize, draftFromDocument, emptyLine, isBlank, lineProblem, PRODUCTS, REASON, reasonText, rupeeText, saltNote, toPayload,
  type BillLineResult,
} from '../app/lib/medicineBill';

const read = (...p: string[]) => readFileSync(join(process.cwd(), ...p), 'utf-8');
const dolo = { ...emptyLine(1), name: ' Dolo 650 ', product: 'tablet|PLAIN', quantity: '15', quantityUnit: 'tablet' as const, amount: '40.00' };
const refused = (r: Partial<BillLineResult>): BillLineResult => ({ line: 1, name: 'x', status: 'NOT_COMPARED', ...r });

describe('DawaCheck whole bill: the lines', () => {
  it('sends amounts as the text the person typed, never through a float', () => {
    assert.deepEqual(JSON.parse(JSON.stringify(toPayload(dolo))), {
      name: 'Dolo 650', form: 'tablet', release: 'PLAIN', quantity: '15', quantity_unit: 'tablet', amount_paid: '40.00',
    });
  });

  it('leaves an unknown fact out instead of sending a default', () => {
    assert.deepEqual(JSON.parse(JSON.stringify(toPayload({ ...emptyLine(1), name: 'Dolo', product: 'tablet|' }))), { name: 'Dolo', form: 'tablet' });
  });

  it('does not send a pack size that is no longer on screen', () => {
    const line = { ...dolo, packSize: '10', packUnit: 'tablet' as const };
    assert.equal(toPayload(line).pack_size, undefined);
    assert.equal(toPayload({ ...line, quantityUnit: 'strip' }).pack_size, '10');
    assert.ok(asksPackSize('vial') && !asksPackSize('tablet') && !asksPackSize('ml'));
  });

  it('refuses a comma, a sign, a word or a third decimal in an amount', () => {
    for (const amount of ['1,5', '1,500', '-4', '12.345', '1e3', 'ten', '₹40']) assert.ok(lineProblem({ ...dolo, amount }), amount);
    assert.equal(lineProblem(dolo), null);
    assert.equal(lineProblem({ ...dolo, amount: '' }), null);
    assert.ok(lineProblem({ ...dolo, name: ' ' }));
  });

  it('a line from a document leaves the release form for the person to choose', () => {
    const line = draftFromDocument(4, { name: 'Azithral 500', strength: '500mg', form: 'tablet', release: null, quantity: '1', quantity_unit: 'strip', pack_size: '3', pack_unit: 'tablet', amount_paid: '90.00' });
    assert.equal(line.product, 'tablet|');
    assert.ok(PRODUCTS.some((p) => p.value === line.product));
    assert.deepEqual([line.quantity, line.packSize, line.amount], ['1', '3', '90.00']);
    assert.ok(isBlank(emptyLine(9)) && !isBlank(line));
  });
});

describe('DawaCheck whole bill: the answer', () => {
  it('has words for every reason code of the package', () => {
    const python = read('..', '..', 'packages', 'dawacheck', 'dawacheck', 'matching.py') + read('..', '..', 'packages', 'dawacheck', 'dawacheck', 'reasons.py');
    const codes = [...python.matchAll(/"([A-Z]+(?:_[A-Z]+)+)"/g)].map((m) => m[1]);
    assert.ok(codes.length >= 20);
    assert.deepEqual([...new Set(codes)].filter((c) => !REASON[c]), []);
  });

  it('names every missing fact, in the chosen language', () => {
    const r = refused({ reason_code: 'STRENGTH_MISSING', missing: ['STRENGTH_MISSING', 'RELEASE_MISSING'] });
    assert.match(reasonText(r), /strength is not stated.*plain tablet/);
    assert.match(reasonText(r, translator(hi)), /ताक़त/);
  });

  it('says which part differs, and the word that stopped the match', () => {
    assert.match(reasonText(refused({ reason_code: 'FACTS_DIFFER', differs: ['strength', 'release'] })), /the strength, the release form differs/);
    assert.match(reasonText(refused({ reason_code: 'UNKNOWN_WORD', unknown_word: 'gp' })), /“gp”/);
  });

  it('shows the server sentence for a code it does not know', () => {
    assert.equal(reasonText(refused({ reason_code: 'NEW_CODE', reason: 'Because.' })), 'Because.');
  });

  it('says which salt in the name was read past, and nothing when there was none', () => {
    assert.match(saltNote(refused({ salt_in_name: 'besylate' })) ?? '', /without “besylate”.*“equivalent to”/);
    assert.equal(saltNote(refused({})), null);
    assert.equal(saltNote(refused({ salt_in_name: null })), null);
  });

  it('shows amounts as the server wrote them', () => {
    assert.equal(rupeeText('7.10'), '₹7.10');
    assert.equal(rupeeText(null), '—');
  });
});

describe('DawaCheck whole bill: the screen', () => {
  const panel = read('app', 'components', 'modules', 'dawacheck', 'BillCheckPanel.tsx');
  const result = read('app', 'components', 'modules', 'dawacheck', 'BillCheckResult.tsx');
  const view = read('app', 'components', 'modules', 'DawaCheckView.tsx');

  it('loads on demand', () => {
    assert.ok(/dynamic\(\(\) => import\("\.\/dawacheck\/BillCheckPanel"\)/.test(view));
    assert.ok(!/^import[^;]*BillCheckPanel/m.test(view));
  });

  it('any change to a line clears the confirmation and the old answer', () => {
    assert.match(panel, /setLines\(update\);\s+setConfirmed\(false\);\s+api\.reset\(\);/);
    assert.match(panel, /disabled=\{busy \|\| !ready \|\| !confirmed\}/);
  });

  it('the total comes from the server and the count left out stands beside it', () => {
    assert.ok(!/reduce\(|parseFloat|Number\(/.test(result + panel));
    assert.match(result, /result\.total_above[\s\S]*result\.lines_not_compared/);
  });

  it('never calls a price illegal', () => {
    assert.ok(!/illegal|offence|overcharg/i.test(result + panel + read('app', 'lib', 'medicineBill.ts')));
  });
});
