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
    assert.match(screen, /setAuditResult\(await api\.billnyay\.chooseCghsRow\(caseId, lineId, code\)\)/);
    assert.match(screen, /setAppealResult\(null\);\s+setLetterOutdated\(true\)/);
  });
});
