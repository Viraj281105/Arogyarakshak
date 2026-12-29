import { describe, it } from 'node:test';
import assert from 'node:assert';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';

const read = (...p: string[]) => readFileSync(join(__dirname, '..', 'src', ...p), 'utf8');

describe('mobile: what is worth asking the hospital', () => {
  const view = read('screens', 'billnyay', 'AskList.tsx');
  const card = read('screens', 'billnyay', 'AuditResultsCard.tsx');
  const screen = read('screens', 'BillNyayScreen.tsx');

  it('has a sentence and an amount for every kind of point, and says it is not proof', () => {
    for (const kind of ['overcharged', 'bundled', 'not_benchmarked', 'package', 'repeated_line', 'total_differs', 'more_days_than_stay', 'beside_package']) {
      assert.ok(view.split(new RegExp(`\\b${kind}: (?:msg\\(|RESULTS)`)).length >= (kind === 'not_benchmarked' ? 2 : 3), kind);
    }
    assert.ok(view.includes('not proof of a mistake') && view.includes('do not cap what a private hospital may charge'));
  });

  it('lists the lines of a finding, and says which check could not be made', () => {
    assert.match(view, /lines\.map\(/);
    assert.match(view, /uncheckedParts\(audit\.bill_checks\)/);
    assert.ok(view.includes('nothing that stands out'));
  });

  it('is the first thing in the result, when the bill has lines', () => {
    const at = card.indexOf('auditResult.audit_items.length > 0 && <AskList');
    assert.ok(at > 0 && at < card.indexOf('styles.statsRow}'));
    assert.match(card, /groupLines\(auditResult\.audit_items\)/);
  });

  it('gives each tick box a name and a state', () => {
    const tickRow = readFileSync(join(process.cwd(), 'src', 'components', 'TickRow.tsx'), 'utf-8');
    assert.match(view, /<TickRow/);
    assert.match(tickRow, /accessibilityRole="checkbox"/);
    assert.match(tickRow, /accessibilityState=\{\{ checked/);
  });

  it('writes the letter with the ticked points only, and drops it when a tick changes', () => {
    assert.match(screen, /tickedIds\(auditResult\??\.questions, ticks\)/);
    assert.match(screen, /api\.billnyay\.appeal\(caseId, language, include\)/);
    assert.match(screen, /handleTick = [\s\S]{0,200}changeLetters\(\{ type: 'points' \}\)/);
  });
});

describe('mobile: the letter to the hospital', () => {
  it('never outlives the audit it was written from', () => {
    const screen = read('screens', 'BillNyayScreen.tsx');
    assert.match(screen, /handleRunAudit = [\s\S]{0,260}changeLetters\(\{ type: 'audit' \}\)/);
    assert.match(screen, /const \{ audits \} = letters;[\s\S]{0,200}\{ type: 'written', letter, audits \}/);
  });

  it('names the line in the tick box, so that two boxes never sound the same', () => {
    assert.match(read('screens', 'billnyay', 'AuditResultsCard.tsx'), /about=\{item\.item_name\}/);
  });

  const card = read('screens', 'billnyay', 'AppealCard.tsx');

  it('is not called a letter that says nothing about the bill, or a clinical one', () => {
    assert.match(card, /kind === 'hospital_bill_query'/);
    assert.ok(card.includes('Letter to the hospital'));
  });
});
