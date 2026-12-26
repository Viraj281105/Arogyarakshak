import { describe, it } from 'node:test';
import assert from 'node:assert';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import hi from '../app/i18n/locales/hi';
import mr from '../app/i18n/locales/mr';

describe('how a Hindi or Marathi bill line was read', () => {
  const said = 'We read this line as “{text}” in English. If that is wrong, do not rely on what we say about this line.';
  const notCompared = 'Some Hindi or Marathi words on this line are not in our list, so it was not compared.';

  it('is shown under the line, with a warning not to rely on a wrong reading', () => {
    const card = readFileSync(join(__dirname, '..', 'app', 'components', 'modules', 'billnyay', 'AuditResults.tsx'), 'utf8');
    assert.match(card, /row\.read_as/);
    assert.ok(card.includes(said));
  });

  it('is there in Hindi and Marathi', () => {
    for (const text of [said, notCompared]) assert.ok(hi[text] && mr[text], text);
  });
});
