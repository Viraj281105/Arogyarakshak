import { describe, it } from 'node:test';
import assert from 'node:assert';
import { createRequire } from 'node:module';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { UI } from '../src/translations/ui';
import { unpack } from '../src/translations/packed';

// The build stores Hindi and Marathi in one byte a character (docs/development/performance-budgets.md).
// Hermes needs two bytes for every character of a string that holds one character outside ASCII.

const require = createRequire(import.meta.url);
const { pack, packTranslations } = require('../scripts/pack-translations.js') as {
  pack: (text: string) => string;
  packTranslations: (babel: unknown) => { visitor: { ArrayExpression: (path: unknown, state: unknown) => void } };
};
const all = Object.values(UI).flat();

describe('packed translations', () => {
  it('gives back every translation exactly', () => {
    for (const text of all) assert.equal(unpack(pack(text)), text);
  });
  it('needs no more than one byte a character, and saves at least a third overall', () => {
    const packed = all.filter((t) => /[^\x00-\x7f]/.test(t)).map(pack);
    assert.deepEqual(packed.filter((t) => /[^\x00-\x7f]/.test(t)), []);
    const before = all.filter((t) => /[^\x00-\x7f]/.test(t)).reduce((n, t) => n + 2 * t.length, 0);
    assert.ok(packed.reduce((n, t) => n + t.length, 0) < before * 0.66);
  });
  it('leaves plain text alone, and text it was never given', () => {
    assert.equal(pack('Total {count}'), 'Total {count}');
    for (const text of ['Total {count}', '', 'यह डिवाइस']) assert.equal(unpack(text), text);
  });
  it('gives back characters it has no short form for', () => {
    for (const text of ['क😀ख', 'कॲ漢', 'क ABC xyz {n} ₹1,200 “ख”', 'क\u200dष', 'é क']) assert.equal(unpack(pack(text)), text, JSON.stringify(text));
  });
  it('stops the build on text that holds its own signs', () => {
    for (const text of ['क\x01ख', '\x02क', '\x02a']) assert.throws(() => pack(text), /control character/);
  });
  it('changes only the translations, never the English keys, and only in the wording file', () => {
    const literal = (value: string) => ({ type: 'StringLiteral', value });
    const run = (filename: string) => {
      const node = { elements: [literal('कमरा'), literal('Room')] };
      packTranslations({ types: { stringLiteral: literal } }).visitor.ArrayExpression({ node }, { filename });
      return node.elements.map((e) => e.value);
    };
    assert.deepEqual(run('C:\\app\\src\\translations\\ui.ts'), [pack('कमरा'), 'Room']);
    assert.deepEqual(run('/app/src/translations/ui.ts'), [pack('कमरा'), 'Room']);
    assert.deepEqual(run('/app/src/services/deductions.ts'), ['कमरा', 'Room']);
  });
  it('is switched on in the build and undone where text is looked up', () => {
    const read = (p: string) => readFileSync(join(process.cwd(), p), 'utf-8');
    assert.match(read('babel.config.js'), /packTranslations/);
    assert.match(read('src/translations/tr.ts'), /unpack\(/);
  });
});
