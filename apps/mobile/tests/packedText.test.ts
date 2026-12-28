import { describe, it } from 'node:test';
import assert from 'node:assert';
import { createRequire } from 'node:module';
import { deflateRawSync, constants } from 'node:zlib';
import { UI } from '../src/translations/ui';
import { translations } from '../src/translations/strings';
import { inflate, once, texts } from '../src/translations/packed';
import { buildFile, buildText, runBuilt } from './buildFile';

// The build compresses the Hindi and Marathi wording (docs/development/performance-budgets.md). These tests build the real
// files as a release does and compare what comes out with the sources.

const require = createRequire(import.meta.url);
const { compress } = require('../scripts/pack-translations.js') as { compress: (texts: string[]) => [string, number, string] };
/** Hindi and Marathi characters in the built code, written as they are or as escapes. */
const devanagari = (code: string) => (code.match(/[ऀ-ॿ]|\\u09[0-7][0-9a-f]/gi) ?? []).length;

describe('packed translations: the built app shows what the sources say', () => {
  it('gives back the whole dictionary, in the same order', () => {
    const built = runBuilt('src/translations/ui.ts').UI as typeof UI;
    assert.deepEqual(built, UI);
    assert.deepEqual(Object.keys(built), Object.keys(UI));
  });

  it('gives back every block in every language, and the same object each time', () => {
    const built = runBuilt('src/translations/strings.ts').translations as typeof translations;
    for (const language of ['en', 'hi', 'mr'] as const) {
      assert.deepEqual(built[language], translations[language]);
      assert.equal(built[language], built[language]);
    }
    assert.deepEqual(Object.keys(built), ['en', 'hi', 'mr']);
  });

  it('translates in every language from the first text on, and falls back to English', () => {
    const [key] = Object.keys(UI);
    for (const [language, expected] of [['hi', UI[key][0]], ['mr', UI[key][1]], ['en', key]] as const) {
      const loaded = new Map<string, Record<string, unknown>>();
      loaded.set(require('node:path').resolve('src/services/languageStore.ts'), { getLanguage: () => language, subscribeLanguage: () => () => {} });
      const { tr } = runBuilt('src/translations/tr.ts', loaded) as { tr: (key: string, vars?: object) => string };
      assert.equal(tr(key), expected);
      assert.equal(tr('A sentence nobody translated {n}', { n: 2 }), 'A sentence nobody translated 2');
      // An English reader never waits for the dictionary to be unpacked.
      assert.equal([...loaded.keys()].some((file) => /ui\.ts$/.test(file)), language !== 'en');
    }
  });

  it('leaves no Hindi or Marathi uncompressed, and compresses to less than half a byte a character', () => {
    for (const file of ['src/translations/ui.ts', 'src/translations/strings.ts', 'src/shared/i18n/common.ts']) {
      // Only the list of the characters in use is left.
      assert.ok(devanagari(buildFile(file)) < 128, file);
    }
    const all = Object.values(UI).flat();
    assert.ok(compress(all)[2].length < all.join('').length / 2);
  });
});

describe('packed translations: the format', () => {
  const back = (list: string[]) => texts(...compress(list));

  it('gives back unusual texts exactly', () => {
    for (const list of [[''], ['', ''], ['क'], ['क😀ख', 'कॲ漢', 'क\u200dष', 'é\n\t“ख”'], ['ab'.repeat(5000)], ['कमरा '.repeat(9000), 'x']]) {
      assert.deepEqual(back(list), list);
    }
  });

  it('reads all three kinds of block, at every length', () => {
    const alphabet = String.fromCharCode(...Array.from({ length: 256 }, (_, i) => i + 0x900));
    const ascii = (bytes: Uint8Array) => {
      const bits = [...bytes].flatMap((b) => Array.from({ length: 8 }, (_, i) => (b >> i) & 1));
      let text = '';
      for (let i = 0; i < bits.length; i += 7) text += String.fromCharCode(bits.slice(i, i + 7).reduce((n, bit, k) => n | (bit << k), 0));
      return text;
    };
    let seed = 7;
    const next = () => (seed = (seed * 1103515245 + 12345) % 2147483648);
    for (const [name, settings] of [
      ['stored', { level: 0 }],
      ['fixed', { level: 9, strategy: constants.Z_FIXED }],
      ['dynamic', { level: 9, strategy: constants.Z_HUFFMAN_ONLY }],
      ['default', { level: 9 }],
    ] as const) {
      for (const length of [0, 1, 2, 3, 6, 7, 8, 100, 4096, 4097, 70000]) {
        const bytes = Uint8Array.from({ length }, () => (next() >> 8) % (length > 100 ? 256 : 12));
        // Long repeats reach the longest lengths and distances.
        if (length > 40000) bytes.copyWithin(35000, 0, 30000);
        const expected = [...bytes].map((b) => alphabet[b]).join('');
        assert.equal(inflate(alphabet, length, ascii(deflateRawSync(bytes, settings))) === expected, true, `${name}, ${length}`);
      }
    }
  });

  it('stays inside ASCII, so Hermes keeps it in one byte a character', () => {
    assert.match(compress(Object.values(UI).flat())[2], /^[\x00-\x7f]*$/);
  });

  it('makes a value once', () => {
    let made = 0;
    const get = once(() => (made++, undefined));
    get();
    get();
    assert.equal(made, 1);
  });

  it('stops the build on what it cannot store', () => {
    assert.throws(() => compress(['क\0ख']), /control character/);
    assert.throws(() => compress([Array.from({ length: 257 }, (_, i) => String.fromCharCode(0x4e00 + i)).join('')]), /257 different characters/);
  });

  it('stops the build on a wording file it cannot read, instead of leaving it uncompressed', () => {
    const ui = (code: string) => () => buildText(code, 'src/translations/ui.ts');
    assert.throws(ui('export const UI = { "Room": ["कमरा", word()] };'), /Write each row as/);
    assert.throws(ui('export const UI = { "Room": ["कमरा"] };'), /Write each row as/);
    assert.throws(ui('export const UI = { ...more };'), /Write each row as/);
    assert.throws(ui('export const UI = build();'), /no longer recognises/);
    assert.throws(() => buildText('export const translations = { en: {} };', 'src/translations/strings.ts'), /no longer recognises/);
  });

  it('changes no other file', () => {
    assert.match(buildText('export const X = { hi: "कमरा", mr: ["खोली", "y"] };', 'src/services/deductions.ts'), /hi: ?"कमरा"/);
  });
});
