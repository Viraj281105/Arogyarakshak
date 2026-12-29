import { describe, it } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import {
  NOTHING_ENTERED, claimBody, confirmedBefore, costOf, fieldState, withoutOverwriting, type FieldProgress, type Proposal,
} from '../app/components/modules/daavisetu/sheetFields';

const read = (p: string) => readFileSync(join(process.cwd(), 'app', p), 'utf-8');
const found: Proposal[] = [{ value: 'Acute appendicitis', source: 'document', document: null }];

describe('DaaviSetu sheet: a proposal is not a value (ADR-069)', () => {
  it('waits for a yes, and is never sent', () => {
    assert.equal(fieldState('diagnosis', NOTHING_ENTERED, [], found), 'waiting');
    assert.equal(fieldState('diagnosis', NOTHING_ENTERED, [], []), 'missing');
    assert.deepEqual(claimBody(NOTHING_ENTERED, []), {});
  });

  it('only what was confirmed for the sheet before comes back into the boxes', () => {
    const fields: FieldProgress[] = [
      { field: 'policy_number', state: 'filled', value: 'P-1', proposals: [] },
      { field: 'diagnosis', state: 'waiting', value: null, proposals: found },
      { field: 'estimated_cost', state: 'left_for_hospital', value: null, proposals: [] },
    ];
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
    for (const bad of ['', '0', '-5', '1e9', 'about 5000', '45,030/-', 'NaN']) assert.equal(costOf(bad), null, bad);
    assert.equal(fieldState('estimated_cost', { ...NOTHING_ENTERED, estimated_cost: 'about 5000' }, [], []), 'missing');
  });
});

describe('DaaviSetu view', () => {
  it('does not fill boxes from the case by itself', () => {
    const view = read('components/modules/DaaviSetuView.tsx');
    assert.doesNotMatch(view, /loadClaimFacts/);
    assert.match(view, /dynamic\(\(\) => import\("\.\/daavisetu\/AfterRequest"\)/);
  });

  it('says that nothing is sent and that a doctor must answer', () => {
    const question = read('components/modules/daavisetu/InsurerQuestion.tsx');
    assert.match(question, /It is not saved, and nothing is sent/);
    assert.match(question, /Only the treating doctor can answer this/);
  });

  it('no language calls the sheet an IRDAI format', () => {
    assert.doesNotMatch(read('translations.ts'), /IRDAI मानकीकृत/);
  });
});
