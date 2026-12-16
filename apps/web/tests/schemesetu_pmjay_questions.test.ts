import { describe, it } from 'node:test';
import assert from 'node:assert';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';

// PM-JAY can be decided by two facts, so the screen asks them and sends only what was answered.
describe('web SchemeSetu asks the two PM-JAY questions', () => {
  const screen = readFileSync(join(__dirname, '..', 'app', 'components', 'modules', 'SchemeSetuView.tsx'), 'utf8');

  it('asks about age 70 or above and ASHA or Anganwadi, with "Not sure"', () => {
    assert.ok(screen.includes('Is anyone in your family aged 70 or above?'));
    assert.ok(screen.includes('Is anyone in your family an ASHA, Anganwadi worker or helper?'));
    assert.ok(screen.includes('Not sure'));
  });

  it('sends an answer only when one was given, to both routes', () => {
    assert.match(screen, /has_member_aged_70_or_above: senior === "yes"/);
    assert.match(screen, /is_asha_or_anganwadi_family: healthWorker === "yes"/);
    assert.strictEqual(screen.match(/\.\.\.pmjayAnswers/g)?.length, 2);
  });

  it('no longer says PM-JAY cannot be decided here', () => {
    assert.doesNotMatch(screen, /Cannot be decided here|Only your state changes the result/);
  });
});
