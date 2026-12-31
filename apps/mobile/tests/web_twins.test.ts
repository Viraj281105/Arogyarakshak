import { test } from 'node:test';
import assert from 'node:assert';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';

/** Rules with sentences in them cannot live in the shared packages, so the phone holds a copy of the web's file.
 *  The part named here must be the same; the quotes may differ. */
const TWINS = [
  ['lib/medicineBill.ts', 'services/medicineBill.ts', /^export [^]*/m],
  ['lib/janAushadhi.ts', 'services/janAushadhi.ts', /^export [^]*/m],
  ['lib/priceList.ts', 'services/priceList.ts', /^export [^]*/m],
  ['lib/policyClause.ts', 'services/policyClause.ts', /^const PROBLEMS[^]*?^};/m],
  ['lib/policyClause.ts', 'services/policyClause.ts', /^const FOUND[^]*/m],
  ['components/modules/bimanyay/dispute.ts', 'services/dispute.ts', /^export type DisputePlan[^]*?(?=\n\/\*\* The hearing notes)/m],
  ['lib/casePaper.ts', 'services/casePaper.ts', /^export type PaperRead[^]*?^};/m],
  ['lib/casePaper.ts', 'services/casePaper.ts', /^export const FIELD_LABEL[^]*/m],
  ['lib/coverage.ts', 'services/coverage.ts', /^export type CoverageCheck[^]*/m],
] as const;

const body = (path: string, part: RegExp) => {
  const text = readFileSync(path, 'utf8').replace(/\r\n/g, '\n');
  return (text.match(part)?.[0] ?? '').replace(/"/g, "'");
};

for (const [web, phone, part] of TWINS) {
  test(`${phone} is still the web's ${web}, from ${part.source.slice(0, 20)}`, () => {
    const original = body(join(__dirname, '..', '..', 'web', 'app', web), part);
    assert.ok(original.length > 300);
    assert.strictEqual(body(join(__dirname, '..', 'src', phone), part), original);
  });
}
