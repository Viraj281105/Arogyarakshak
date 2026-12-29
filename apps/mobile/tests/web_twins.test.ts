import { test } from 'node:test';
import assert from 'node:assert';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';

/** Rules with sentences in them cannot live in the shared packages, so the phone holds a copy of the web's file.
 *  Everything from the start named here on must be the same (or that one block); the quotes may differ. */
const TWINS = [
  ['lib/medicineBill.ts', 'services/medicineBill.ts', /^export /m],
  ['lib/policyClause.ts', 'services/policyClause.ts', /^const PROBLEMS[^]*?^};/m],
  ['lib/policyClause.ts', 'services/policyClause.ts', /^const FOUND/m],
] as const;

const body = (path: string, part: RegExp) => {
  const text = readFileSync(path, 'utf8').replace(/\r\n/g, '\n');
  const [found] = text.match(part) ?? [''];
  return (found.endsWith('};') ? found : text.slice(text.search(part))).replace(/"/g, "'");
};

for (const [web, phone, part] of TWINS) {
  test(`${phone} is still the web's ${web}, from ${part.source.slice(0, 20)}`, () => {
    const original = body(join(__dirname, '..', '..', 'web', 'app', web), part);
    assert.ok(original.length > 300);
    assert.strictEqual(body(join(__dirname, '..', 'src', phone), part), original);
  });
}
