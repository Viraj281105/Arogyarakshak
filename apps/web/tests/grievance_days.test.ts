import { describe, test } from 'node:test';
import assert from 'node:assert';
import { translations } from '../app/translations';

// The tracker counts 14 days for both steps (packages/bimanyay/bimanyay/tracker.py, sources in data/legal_sources).
describe('The grievance steps shown before a date is entered', () => {
  for (const [language, copy] of Object.entries(translations)) {
    test(`${language}: both insurer steps say 14 days, as the calculated dates do`, () => {
      const t = copy.modules.bimanyay;
      for (const label of [t.tier1Label, t.tier2Label]) {
        assert.match(label, /14/);
        assert.doesNotMatch(label, /15/);
      }
    });
  }
});
