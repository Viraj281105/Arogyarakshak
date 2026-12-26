import { describe, it } from 'node:test';
import assert from 'node:assert';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';

const read = (...p: string[]) => readFileSync(join(__dirname, '..', 'src', ...p), 'utf8');

describe('mobile: choosing which CGHS row a bill line means', () => {
  const picker = read('screens', 'billnyay', 'CghsRowPicker.tsx');
  const card = read('screens', 'billnyay', 'AuditResultsCard.tsx');
  const screen = read('screens', 'BillNyayScreen.tsx');

  it('offers the rows, a way to say none fits, and a way to take the answer back', () => {
    for (const text of ['None of these fits', 'Remove my answer', 'Could not save your choice: {error}']) assert.ok(picker.includes(text), text);
    assert.match(picker, /accessibilityState=\{\{ selected, busy: saving \}\}/);
  });

  it('names the row a line was compared with', () => {
    assert.match(card, /CGHS row \{code\}: \{name\}/);
    assert.match(card, /<CghsRowPicker line=\{item\} onChoose=\{onChoose\} \/>/);
  });

  it('shows the new audit and drops a letter written before the choice', () => {
    assert.match(screen, /showNewAudit\(await api\.billnyay\.chooseCghsRow\(caseId, lineId, code\)\)/);
    assert.match(screen, /showNewAudit = [\s\S]{0,160}changeLetters\(\{ type: 'audit' \}\)/);
  });
});

describe('mobile: saying how many visits or days a bill line covers', () => {
  const form = read('screens', 'billnyay', 'LineCount.tsx');

  it('asks below the line, checks the number and lets the person take it back', () => {
    assert.match(read('screens', 'billnyay', 'AuditResultsCard.tsx'), /<LineCountForm key=\{item\.count\.unit\} line=\{item\} onCount=\{onCount\} \/>/);
    assert.match(form, /readCount\(value, most\)/);
    for (const text of ['Enter a whole number from 1 to {most}.', 'Remove the number', 'Could not save the number: {error}']) assert.ok(form.includes(text), text);
    assert.match(form, /accessibilityLabel=\{question\}/);
  });

  it('shows the new audit through the same path, so an earlier letter is dropped too', () => {
    assert.match(read('screens', 'BillNyayScreen.tsx'), /showNewAudit\(await api\.billnyay\.setLineCount\(caseId, lineId, count\)\)/);
  });
});

describe('mobile: saying whose CGHS rates apply', () => {
  const form = read('screens', 'billnyay', 'HospitalDetails.tsx');
  const screen = read('screens', 'BillNyayScreen.tsx');

  it('says what is assumed and lets every question be answered with "I don\'t know"', () => {
    for (const text of ['(Tier I) are assumed', 'NABH-accredited hospital is assumed', 'semi-private ward is assumed', "I don't know"]) assert.ok(form.includes(text), text);
    for (const list of ['...shown, ...places', '...ACCREDITATIONS', '...WARDS']) assert.ok(form.includes(`[${list}, '']`), list);
  });

  it('is shown with the audit and saves to the shared claim record', () => {
    assert.match(read('screens', 'billnyay', 'AuditResultsCard.tsx'), /<HospitalDetails hospital=\{auditResult\.hospital\} onSave=\{onHospital\} \/>/);
    assert.match(screen, /await saveClaimFacts\(caseId, save\)/);
    assert.match(screen, /showNewAudit\(await api\.billnyay\.audit\(caseId\)\)/);
  });
});
