import { describe, it } from 'node:test';
import assert from 'node:assert';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';

const shell = readFileSync(join(process.cwd(), 'app', 'shell', 'shellCopy.ts'), 'utf-8');
const rates = JSON.parse(readFileSync(join(process.cwd(), '..', '..', 'packages', 'billnyay', 'billnyay', 'data', 'cghs_rates.json'), 'utf-8'));

describe('Footer names the CGHS rate list the audit actually uses (demo defect: it said 2024)', () => {
  const refs = [...shell.matchAll(/cghsRef: "([^"]+)"/g)].map((m) => m[1]);

  it('has one entry per language', () => assert.strictEqual(refs.length, 3));

  it('every language gives the year of the loaded rate list, never an older one', () => {
    const year = /CGHS-(\d{4})-\d{2}-\d{2}/.exec(rates.version)?.[1];
    assert.ok(year, `unexpected version label ${rates.version}`);
    for (const r of refs) {
      assert.ok(r.includes(year), `${r} should name ${year}`);
      assert.ok(!/2024/.test(r), r);
    }
  });

  it('English gives the full date', () => {
    const [, y, m, d] = /CGHS-(\d{4})-(\d{2})-(\d{2})/.exec(rates.version)!;
    const month = new Date(Date.UTC(+y, +m - 1, +d)).toLocaleString('en-GB', { month: 'long', timeZone: 'UTC' });
    assert.ok(refs[0].includes(`${+d} ${month} ${y}`), refs[0]);
  });
});
