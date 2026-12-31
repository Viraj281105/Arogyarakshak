import { describe, it } from 'node:test';
import assert from 'node:assert';
import { readFileSync, readdirSync } from 'node:fs';
import { join } from 'node:path';
import { format, type Translate } from '../app/i18n/format';
import hi from '../app/i18n/locales/hi';
import mr from '../app/i18n/locales/mr';
import { JAN_AUSHADHI, janAushadhiText, searchFor } from '../app/lib/janAushadhi';

const WORDS: Record<'en' | 'hi' | 'mr', Record<string, string>> = { en: {}, hi, mr };
const say = (lang: 'en' | 'hi' | 'mr'): Translate => (key, vars) => format(WORDS[lang][key] ?? key, vars);
const all = (lang: 'en' | 'hi' | 'mr', medicine?: string) => Object.values(janAushadhiText(say(lang), medicine)).join(' ');

const sources = (folder: string): string[] =>
  readdirSync(folder, { withFileTypes: true }).flatMap((entry) => {
    const path = join(folder, entry.name);
    return entry.isDirectory() ? sources(path) : /\.(ts|tsx)$/.test(entry.name) ? [path] : [];
  });

describe('where to look for a cheaper generic (ADR-081)', () => {
  it('names the medicine of the last check, and works without one', () => {
    assert.match(all('en', 'Paracetamol 500 mg'), /Search for the ingredient, not the brand: Paracetamol 500 mg\./);
    assert.match(all('en'), /Search for the ingredient, not the brand\./);
    assert.doesNotMatch(all('en'), /undefined|\{/);
  });

  it('does not name a medicine that was only matched by similar spelling', () => {
    assert.equal(searchFor({ active_ingredient: 'Paracetamol 650mg', match_method: 'exact_or_alias' }), 'Paracetamol 650mg');
    assert.equal(searchFor({ active_ingredient: 'Paracetamol 650mg', match_method: 'fuzzy_phonetic' }), undefined);
    assert.equal(searchFor(null), undefined);
  });

  it('says that prices and stock are not known here, and whom to ask before a change', () => {
    assert.match(all('en'), /does not know their prices or stock/);
    assert.match(all('en'), /doctor or pharmacist/);
  });

  it('gives the saving only as the government’s own words, with their date', () => {
    const { what } = janAushadhiText(say('en'));
    assert.match(what, /The government says .*50% to 80%.*31 July 2026/);
    assert.doesNotMatch(all('en', 'X').replace(what, ''), /%|₹/);
  });

  for (const lang of ['hi', 'mr'] as const) {
    it(`${lang}: every sentence is translated`, () => {
      const english = janAushadhiText(say('en'), 'X');
      const here = janAushadhiText(say(lang), 'X');
      for (const part of Object.keys(english) as (keyof typeof english)[]) assert.notEqual(here[part], english[part], part);
    });
  }

  it('opens only the app stores, the helpline and the press release', () => {
    assert.deepEqual(
      Object.values(JAN_AUSHADHI).map((link) => new URL(link).host || new URL(link).protocol),
      ['play.google.com', 'apps.apple.com', 'tel:', 'www.pib.gov.in'],
    );
  });

  it('nowhere links to janaushadhi.gov.in, which asks for permission first', () => {
    for (const root of [join(__dirname, '..', 'app'), join(__dirname, '..', '..', 'mobile', 'src')])
      for (const file of sources(root)) assert.doesNotMatch(readFileSync(file, 'utf8'), /https?:\/\/[^"'\s]*janaushadhi\.gov\.in/i, file);
  });
});
