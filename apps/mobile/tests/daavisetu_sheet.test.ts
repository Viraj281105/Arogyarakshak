import { describe, it } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import {
  NOTHING_ENTERED, SHEET_FIELDS, claimBody, confirmedBefore, costOf, enteredFrom, fieldState, refusedFields, sheetCounts, withoutOverwriting,
  type FieldProgress, type Proposal,
} from '../src/services/sheetFields';
import { refusalBody } from '../src/services/cashlessRefusal';

const read = (p: string) => readFileSync(join(process.cwd(), 'src', p), 'utf-8');
const found: Proposal[] = [{ value: 'Acute appendicitis', source: 'document', document: null }];
const progress = (fields: Partial<FieldProgress>[]) => fields.map((f) => ({ who_fills: 'you', proposals: [], value: null, ...f })) as FieldProgress[];

describe('DaaviSetu sheet on the phone: a proposal is not a value (ADR-069)', () => {
  it('waits for a yes, and is never sent', () => {
    assert.equal(fieldState('diagnosis', NOTHING_ENTERED, [], found), 'waiting');
    assert.equal(fieldState('diagnosis', NOTHING_ENTERED, [], []), 'missing');
    assert.deepEqual(claimBody(NOTHING_ENTERED, []), {});
  });

  it('only what was confirmed for the sheet before comes back into the boxes', () => {
    const fields = progress([
      { field: 'policy_number', state: 'filled', value: 'P-1' },
      { field: 'diagnosis', state: 'waiting', proposals: found },
      { field: 'estimated_cost', state: 'left_for_hospital' },
    ]);
    assert.deepEqual(confirmedBefore(fields), { entered: { policy_number: 'P-1' }, left: ['estimated_cost'] });
  });

  it('what was typed while loading stays', () => {
    const typed = { ...NOTHING_ENTERED, policy_number: 'NEW' };
    assert.equal(withoutOverwriting(typed, { policy_number: 'OLD', hospital_name: 'City' }).policy_number, 'NEW');
    assert.equal(withoutOverwriting(typed, { hospital_name: 'City' }).hospital_name, 'City');
  });

  it('only the hospital boxes can be left, and a typed value wins', () => {
    assert.equal(fieldState('patient_name', NOTHING_ENTERED, ['patient_name'], []), 'missing');
    assert.equal(fieldState('diagnosis', NOTHING_ENTERED, ['diagnosis'], found), 'left_for_hospital');
    const typed = { ...NOTHING_ENTERED, diagnosis: 'Fever', patient_name: '  ' };
    assert.deepEqual(claimBody(typed, ['diagnosis', 'patient_name', 'estimated_cost']), { diagnosis: 'Fever', left_for_hospital: ['estimated_cost'] });
  });

  it('reads the cost as typed and refuses what is no amount', () => {
    assert.equal(costOf(' 1,45,030.50 '), 145030.5);
    for (const bad of ['', '0', '-5', '1e9', 'about 5000', '45,030/-', 'NaN', '1000000001']) assert.equal(costOf(bad), null, bad);
    assert.equal(fieldState('estimated_cost', { ...NOTHING_ENTERED, estimated_cost: 'about 5000' }, [], []), 'missing');
  });

  it('counts every box once', () => {
    const counts = sheetCounts({ ...NOTHING_ENTERED, policy_number: 'P' }, ['treatment_plan'], (f) => (f === 'diagnosis' ? found : []));
    assert.deepEqual(counts, { filled: 1, waiting: 1, missing: 3, left_for_hospital: 1 });
    assert.equal(Object.values(counts).reduce((a, b) => a + b), SHEET_FIELDS.length);
  });

  it('gives back what was typed for a sheet that waited on the phone, of the old version or the new one', () => {
    assert.deepEqual(enteredFrom({ policy_number: 'P-1', patient_name: 'Test', hospital_name: 'City', treatment_plan: '' }), {
      entered: { policy_number: 'P-1', patient_name: 'Test', hospital_name: 'City', treatment_plan: '' }, left: [],
    });
    assert.deepEqual(enteredFrom({ estimated_cost: 45030.5, left_for_hospital: ['diagnosis', 'other'] }), { entered: { estimated_cost: '45030.5' }, left: ['diagnosis'] });
    for (const odd of [undefined, null, 'x', { policy_number: { a: 1 } }]) assert.deepEqual(enteredFrom(odd), { entered: {}, left: [] });
  });
});

describe('DaaviSetu: what the server says when it refuses a sheet', () => {
  const refused = (detail: unknown) => ({ statusCode: 422, detail: typeof detail === 'string' ? detail : JSON.stringify(detail) });

  it('names the boxes, whichever reason they have', () => {
    assert.deepEqual(refusedFields(refused({ message: 'm', missing_fields: ['patient_name'], unconfirmed_fields: ['diagnosis', 'estimated_cost'] })), {
      missing: ['patient_name'], unconfirmed: ['diagnosis', 'estimated_cost'], failed: [],
    });
    assert.deepEqual(refusedFields(refused({ message: 'm', failed_fields: [{ field: 'hospital_name', reason: 'too_long' }] })), {
      missing: [], unconfirmed: [], failed: [{ field: 'hospital_name', reason: 'too_long' }],
    });
  });

  it('is null for any other answer, so a general message is shown instead of an empty list', () => {
    for (const error of [refused('patient_name: Field required'), refused({ message: 'm' }), refused('{'), refused('null'), refused({ missing_fields: 'x' }), { statusCode: 500, detail: '{"missing_fields":["diagnosis"]}' }, null, undefined])
      assert.equal(refusedFields(error), null);
    assert.equal(refusedFields(refused({ missing_fields: ['something_new'] })), null);
  });
});

describe('DaaviSetu: a refused request goes to BimaNyay as the person said it', () => {
  const nothing = { insurer: '', reason: ' ', date: '', whole: 'unknown' as const };
  it('sends what is not known as null, never as no', () => {
    assert.deepEqual(refusalBody(nothing), { insurer_name: null, reason: null, letter_date: null, whole_amount_refused: null });
    assert.equal(refusalBody({ ...nothing, whole: 'no' })?.whole_amount_refused, false);
    assert.deepEqual(refusalBody({ insurer: ' Star ', reason: 'Not payable', date: '2026-12-20', whole: 'yes' }), {
      insurer_name: 'Star', reason: 'Not payable', letter_date: '2026-12-20', whole_amount_refused: true,
    });
  });
  it('does not send a date that is no day', () => {
    for (const date of ['20-12-2026', '2026-13-01', '2026-02-30', 'yesterday']) assert.equal(refusalBody({ ...nothing, date }), null, date);
  });
});

describe('DaaviSetu screen', () => {
  const screen = read('screens/DaaviSetuScreen.tsx');

  it('does not fill boxes from the case by itself', () => {
    assert.doesNotMatch(screen, /useClaimFacts|loadClaimFacts/);
    assert.match(read('hooks/useCashlessSheet.ts'), /confirmedBefore/);
  });

  it('never puts a refused sheet in the queue, and drops older ones of the case', () => {
    const send = screen.slice(screen.indexOf('const handleGenerate'), screen.indexOf('const download ='));
    assert.ok(send.indexOf('mayWait(') > 0 && send.indexOf('mayWait(') < send.indexOf('enqueueAction('));
    assert.match(send, /await dropSheets\(caseId\)/);
  });

  it('says that nothing is sent and that a doctor must answer', () => {
    const question = read('screens/daavisetu/InsurerQuestion.tsx');
    assert.match(question, /It is not saved, and nothing is sent/);
    assert.match(question, /Only the treating doctor can answer this/);
    assert.doesNotMatch(question, /enqueueAction|SecureStore|console\./);
  });

  it('no language calls the sheet an IRDAI form or says it fills itself', () => {
    const strings = read('translations/strings.ts');
    assert.doesNotMatch(strings, /IRDAI Pre-Auth|Auto-Fill|इरडा मानक|आयआरडीएआय दावा/);
  });
});
