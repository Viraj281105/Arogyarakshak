import { describe, it } from 'node:test';
import assert from 'node:assert';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { UI } from '../src/translations/ui';

const read = (...p: string[]) => readFileSync(join(__dirname, '..', 'src', ...p), 'utf8');

describe('mobile: where the money went', () => {
  const view = read('screens', 'billnyay', 'MoneyByKind.tsx');

  it('has a name for every kind, in Hindi and Marathi too', () => {
    const labels = [...view.matchAll(/^ {2}(\w+): msg\('([^']+)'\)/gm)];
    assert.deepEqual(labels.map((m) => m[1]), ['room', 'doctor', 'treatment', 'tests', 'medicines', 'supplies', 'implants', 'fees', 'unsorted']);
    for (const [, , label] of labels) assert.ok(UI[label]?.[0] && UI[label]?.[1], label);
  });

  it('says that a line can be in the wrong group', () => {
    assert.ok(view.includes('can be in the wrong group'));
  });

  it('is shown with the audit, and each line names its kind', () => {
    const card = read('screens', 'billnyay', 'AuditResultsCard.tsx');
    assert.match(card, /<MoneyByKind groups=\{auditResult\.by_kind\} \/>/);
    assert.match(card, /KIND_LABELS\[item\.kind\]/);
  });
});
