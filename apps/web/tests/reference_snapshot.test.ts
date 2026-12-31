import { describe, it } from 'node:test';
import assert from 'node:assert';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { publicCopy } from '../app/components/public/publicCopy';
import {
  CGHS_CATEGORY_COUNTS,
  CGHS_FULL_LIST_ROWS,
  CGHS_EXAMPLE_RATES,
  CGHS_TOTAL_ROWS,
  CGHS_VERSION,
  LAW_LIBRARY,
  NPPA_CEILINGS,
  NPPA_COMPARABLE_CEILINGS,
} from '../app/lib/referenceSnapshot';
import { ILLUSTRATIVE_LINES, composeBill } from '../app/lib/illustrativeBill';

// The landing page shows these figures as facts about the build, so they must match the data.
const repo = join(process.cwd(), '..', '..');
const readJson = (...p: string[]) => JSON.parse(readFileSync(join(repo, ...p), 'utf-8'));

describe('Landing-page reference figures match the shipped reference data', () => {
  const cghs = readJson('packages', 'billnyay', 'billnyay', 'data', 'cghs_rates.json');
  const rates = cghs.rates as Record<string, { name: string; benchmark_rate: number; category: string; bundled: boolean; billing_unit: string }>;

  it('CGHS version and row counts per category', () => {
    assert.strictEqual(cghs.version, CGHS_VERSION);
    assert.strictEqual(Object.keys(rates).length, CGHS_TOTAL_ROWS);
    const counts: Record<string, number> = {};
    for (const r of Object.values(rates)) counts[r.category] = (counts[r.category] ?? 0) + 1;
    assert.deepStrictEqual(
      Object.fromEntries(CGHS_CATEGORY_COUNTS.map((c) => [c.category, c.rows])),
      counts,
    );
  });

  it('the full list has the stated number of rows', () => {
    assert.strictEqual(readJson('packages', 'billnyay', 'billnyay', 'data', 'cghs_full_tier1.json').rows.length, CGHS_FULL_LIST_ROWS);
  });

  it('the illustrative bill uses the real CGHS rows', () => {
    for (const r of Object.values(CGHS_EXAMPLE_RATES)) {
      const row = rates[r.key];
      assert.ok(row, r.key);
      assert.strictEqual(row.name, r.name);
      assert.strictEqual(row.benchmark_rate, r.rate);
      assert.strictEqual(row.billing_unit, r.unit);
      assert.strictEqual(row.bundled, r.bundled);
    }
  });

  it('law library size and verified count', () => {
    const law = readJson('packages', 'billnyay', 'billnyay', 'data', 'law_library.json') as { verification_status: string }[];
    assert.strictEqual(law.length, LAW_LIBRARY.total);
    assert.strictEqual(law.filter((l) => l.verification_status === 'verified').length, LAW_LIBRARY.verified);
  });

  it('the illustrative bill follows the BillNyay status rule and adds up', () => {
    assert.deepStrictEqual(
      Object.fromEntries(ILLUSTRATIVE_LINES.map((l) => [l.id, l.status])),
      { ward: 'overcharged', nursing: 'bundled', cbc: 'overcharged', xray: 'within_benchmark', kit: 'not_benchmarked' },
    );
    const c = composeBill(ILLUSTRATIVE_LINES);
    assert.strictEqual(c.withinReference + c.aboveReference + c.bundled + c.notCompared, c.billed);
    assert.deepStrictEqual(c, { billed: 11020, withinReference: 5020, aboveReference: 3000, bundled: 1800, notCompared: 1200 });
  });

  it('NPPA ceilings, and how many of them can be compared with a bill', () => {
    const list = readJson('packages', 'dawacheck', 'dawacheck', 'data', 'nppa_ceilings.json');
    assert.strictEqual(list.rows.length + list.hand_read.length, NPPA_CEILINGS);
    // The dates on the public pages, in words, are those of the list.
    const words = (iso: string) => new Date(`${iso}T12:00:00`).toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric' });
    const orders = list.orders as { date: string; effective_from: string | null }[];
    const days = orders.map((o) => o.date).sort();
    const dates = [words(orders[0].effective_from as string), words(days[days.length - 1])];
    const { limitations, references } = publicCopy().modules.dawacheck;
    const reference = references.find((r) => r.name.startsWith('NPPA ceiling prices'));
    for (const day of dates) {
      assert.ok(limitations.some((l) => l.includes(day)), `${day} is not in the limitations`);
      assert.ok(reference?.date?.includes(day), `${day} is not in the sources`);
    }
    assert.ok(reference?.date?.includes(words(days[0])) && reference.date.includes(words(list.read_on)));
    // The scorecard is made from the same code that compares, and a test keeps it current.
    const scorecard = readFileSync(join(repo, 'docs', 'evaluation', 'scorecard.md'), 'utf-8');
    assert.match(scorecard, new RegExp(`\\| Of these, rows a bill can be compared with \\| ${NPPA_COMPARABLE_CEILINGS} \\|`));
  });
});
