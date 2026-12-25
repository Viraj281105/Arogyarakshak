import { describe, it } from 'node:test';
import assert from 'node:assert';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';

const read = (...p: string[]) => readFileSync(join(__dirname, '..', 'src', ...p), 'utf8');

describe('mobile: questions about a bill that need no rate', () => {
  const view = read('screens', 'billnyay', 'BillQuestions.tsx');

  it('has a sentence for every kind of finding and says it is not proof', () => {
    for (const kind of ['repeated_line', 'total_differs', 'more_days_than_stay', 'beside_package']) assert.ok(view.includes(`${kind}: msg(`), kind);
    assert.ok(view.includes('not proof of a mistake'));
  });

  it('lists the lines with their amounts, and says which check could not be made', () => {
    assert.match(view, /finding\.lines/);
    assert.match(view, /uncheckedParts\(checks\)/);
    assert.ok(view.includes('found nothing to ask'));
  });

  it('is shown with the audit when the bill has lines', () => {
    assert.match(read('screens', 'billnyay', 'AuditResultsCard.tsx'), /auditResult\.audit_items\.length > 0 && <BillQuestions checks=\{auditResult\.bill_checks\} \/>/);
  });
});
