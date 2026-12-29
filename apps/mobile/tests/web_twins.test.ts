import { test } from 'node:test';
import assert from 'node:assert';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';

/** Rules with sentences in them cannot live in the shared packages, so the phone holds a copy of the web's file.
 *  Everything from the first export on must be the same; the quotes may differ. */
const TWINS = [
  ['lib/medicineBill.ts', 'services/medicineBill.ts'],
];

const body = (path: string) => {
  const text = readFileSync(path, 'utf8').replace(/\r\n/g, '\n');
  return text.slice(text.search(/^export /m)).replace(/"/g, "'");
};

for (const [web, phone] of TWINS) {
  test(`${phone} is still the web's ${web}`, () => {
    const original = body(join(__dirname, '..', '..', 'web', 'app', web));
    assert.ok(original.length > 1000);
    assert.strictEqual(body(join(__dirname, '..', 'src', phone)), original);
  });
}
