import { describe, it } from 'node:test';
import assert from 'node:assert';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { LOCALE, format, type Translate } from '../app/i18n/format';
import hi from '../app/i18n/locales/hi';
import mr from '../app/i18n/locales/mr';
import { dawacheckPlan } from '../app/lib/actionPlan';
import { buildMedicineSummary } from '../app/lib/listenSummaries';
import { outdatedNote, priceListNote } from '../app/lib/priceList';

const WORDS: Record<'en' | 'hi' | 'mr', Record<string, string>> = { en: {}, hi, mr };
const say = (lang: 'en' | 'hi' | 'mr'): Translate => (key, vars) => format(WORDS[lang][key] ?? key, vars);
const list = { prices_from: '2027-04-01', latest_order: '2027-06-10', reference_entry_count: 920, reference_outdated: false };

describe('the note about the price list (ADR-080)', () => {
  it('takes its dates and its count from the answer', () => {
    const note = priceListNote(list, say('en'), LOCALE.en);
    assert.ok(note.startsWith('The list has 920 ceilings, in force from 1 April 2027. Some were changed by later orders, the last of 10 June 2027.'), note);
  });

  it('says nothing about later orders when there is none', () => {
    const note = priceListNote({ ...list, latest_order: null }, say('en'), LOCALE.en);
    assert.doesNotMatch(note, /later orders/);
  });

  for (const lang of ['hi', 'mr'] as const) {
    it(`${lang}: is translated, with the dates in that language`, () => {
      const note = priceListNote(list, say(lang), LOCALE[lang]);
      assert.match(note, /920/);
      assert.match(note, lang === 'hi' ? /1 अप्रैल 2027/ : /1 एप्रिल,? 2027/);
      assert.doesNotMatch(note, /ceiling|April/);
      assert.notEqual(outdatedNote(say(lang)), outdatedNote(say('en')));
    });
  }

  it('no sentence of the app itself has the date of a price list typed in', () => {
    // The public pages describe the list of this build; reference_snapshot.test.ts compares those with the list.
    const files = ['translations.ts', 'lib/listenCopy.ts', 'lib/priceList.ts', 'components/modules/DawaCheckView.tsx', 'components/modules/dawacheck/BillCheckResult.tsx', 'components/clinical/CaseMedicineTrustPanel.tsx'];
    for (const file of files) assert.doesNotMatch(readFileSync(join(__dirname, '..', 'app', file), 'utf8'), /1 (April|अप्रैल|एप्रिल) 20\d\d/, file);
  });
});

describe('prices that are out of date', () => {
  const summary = { brandName: 'Inventol 500', activeIngredient: 'Inventol', verdict: 'above', billedUnitPrice: 3.5, ceilingUnitPrice: 2.3 } as const;

  it('are said aloud too, in both registers and all languages', () => {
    for (const lang of ['en', 'hi', 'mr'] as const) {
      const now = buildMedicineSummary(summary, lang);
      const late = buildMedicineSummary({ ...summary, pricesOutdated: true }, lang);
      assert.ok(late.standard.length > now.standard.length && late.simple.length > now.simple.length, lang);
    }
  });

  it('come first among the open points of the plan', () => {
    const result = { brand_name: 'Inventol 500', active_ingredient: 'Inventol', reference_entry_count: 920, reference_outdated: true };
    const price = { verdict: 'above', billed: 'a', ceiling: 'b', reason: null, basisNote: null } as unknown as Parameters<typeof dawacheckPlan>[1];
    assert.equal(dawacheckPlan(result, price, say('en')).uncertainties[0], outdatedNote(say('en')));
    assert.ok(!dawacheckPlan({ ...result, reference_outdated: false }, price, say('en')).uncertainties.includes(outdatedNote(say('en'))));
  });
});
