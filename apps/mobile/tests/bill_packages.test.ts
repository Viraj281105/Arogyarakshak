import { describe, it } from 'node:test';
import assert from 'node:assert';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { UI } from '../src/translations/ui';

const read = (...p: string[]) => readFileSync(join(__dirname, '..', 'src', ...p), 'utf8');

describe('mobile: the operation and what was billed with it', () => {
  const view = read('screens', 'billnyay', 'OperationPackage.tsx');
  const web = readFileSync(join(__dirname, '..', '..', 'web', 'app', 'components', 'modules', 'billnyay', 'OperationPackage.tsx'), 'utf8');
  const said = [...view.matchAll(/msg\('([^']+)'\)/g)].map((m) => m[1]);

  it('says the same as the web app, in Hindi and Marathi too', () => {
    assert.deepEqual(said, [...web.matchAll(/msg\("([^"]+)"\)/g)].map((m) => m[1]));
    assert.equal(said.length, 16);
    for (const text of said) assert.ok(UI[text]?.[0] && UI[text]?.[1], text);
  });

  it('keeps the figures in every translation', () => {
    const names = (t: string) => [...t.matchAll(/\{(\w+)\}/g)].map((m) => m[1]).sort();
    for (const text of said) for (const other of UI[text]) assert.deepEqual(names(other), names(text), text);
  });

  it('is shown with the audit', () => {
    assert.match(read('screens', 'billnyay', 'AuditResultsCard.tsx'), /<OperationPackage views=\{auditResult\.packages\} \/>/);
  });
});
