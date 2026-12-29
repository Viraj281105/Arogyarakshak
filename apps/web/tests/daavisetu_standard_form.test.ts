import { describe, it } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { FIELD_HELP, OPTION_WORDS, PART_HELP, REASON_WORDS, answersToSend, familyFields, othersFields, type FormField, type StandardFormData } from '../app/components/modules/daavisetu/standardForm';

const read = (...p: string[]) => readFileSync(join(process.cwd(), ...p), 'utf-8');
const field = (id: string, who: FormField['who'], part: number, more: Partial<FormField> = {}): FormField => ({
  id, part, ref: `${part}.${id}`, label: id, kind: 'text', who, hint: '', options: [], under: null, only_if_yes: null, ...more,
});
const form: StandardFormData = {
  source: { circular: 'X' },
  parts: [{ number: 1, heading: 'ONE' }, { number: 2, heading: 'TWO' }, { number: 3, heading: 'THREE' }],
  questions: {},
  fields: [
    field('patient_name', 'family', 2),
    field('other_insurance', 'family', 2, { kind: 'yes_no', options: ['Yes', 'No'] }),
    field('other_insurance_company', 'family', 2, { only_if_yes: 'other_insurance' }),
    field('occupation', 'family', 2),
    field('provisional_diagnosis', 'doctor', 3),
  ],
  from_sheet: { patient_name: 'Asha' },
  proposals: { occupation: [{ value: 'Teacher', source: 'case_fact', document: null }] },
};
const ids = (fields: FormField[]) => fields.map((f) => f.id);

describe('The full standard form on the web (ADR-074)', () => {
  it('asks the family only for its own part, and for details only after a yes', () => {
    assert.deepEqual(ids(familyFields(form, {})), ['other_insurance', 'occupation']);
    assert.deepEqual(ids(familyFields(form, { other_insurance: 'Yes' })), ['other_insurance', 'other_insurance_company', 'occupation']);
  });

  it('sends no proposal, no blank and no hidden answer', () => {
    assert.deepEqual(answersToSend(form, {}), {});
    assert.deepEqual(answersToSend(form, { occupation: '  ', other_insurance: 'No', other_insurance_company: 'Old', provisional_diagnosis: 'Fever' }), { other_insurance: 'No' });
  });

  it('lists what others fill in by part', () => {
    assert.deepEqual(othersFields(form).map((p) => [p.number, ids(p.fields)]), [[3, ['provisional_diagnosis']]]);
  });

  it('explains every family field, option, part and reason of the real form', () => {
    const source = read('..', '..', 'packages', 'daavisetu', 'daavisetu', 'standard_form.py');
    const from = source.indexOf('*_part(1, 3, "family"');
    const rows = source.slice(from, source.indexOf('*_part(3,')).split('\n').filter((l) => /\("\w+", "/.test(l) && !l.includes('_HOSPITAL'));
    const family = rows.map((l) => /\("(\w+)", "/.exec(l)![1]).filter((id) => !['hospital_name', 'patient_name', 'policy_number'].includes(id));
    assert.equal(family.length, 17);
    assert.deepEqual(Object.keys(FIELD_HELP).sort(), family.sort());
    for (const o of ['Yes', 'No', 'Male', 'Female', 'Third Gender']) assert.ok(OPTION_WORDS[o]);
    assert.deepEqual(Object.keys(PART_HELP), ['1', '3', '4', '5', '6', '7']);
    const answers = read('..', '..', 'packages', 'daavisetu', 'daavisetu', 'standard_form_answers.py');
    for (const reason of Object.keys(REASON_WORDS)) assert.match(answers, new RegExp(`"${reason}"`));
  });

  it('loads on demand and says what it is', () => {
    assert.match(read('app', 'components', 'modules', 'DaaviSetuView.tsx'), /dynamic\(\(\) => import\("\.\/daavisetu\/StandardForm"\)/);
    const panel = read('app', 'components', 'modules', 'daavisetu', 'StandardForm.tsx');
    assert.match(panel, /not an IRDAI form/);
    assert.match(panel, /still in force/);
    assert.match(panel, /Your answers are not saved/);
  });
});
