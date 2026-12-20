import { describe, it } from 'node:test';
import assert from 'node:assert';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';

const read = (p: string) => readFileSync(join(process.cwd(), 'src', p), 'utf-8');

describe('The dispute belongs to the open case (audit 2026-12-19, D10)', () => {
  it('the deadlines are requested with the case and its token', () => {
    const endpoints = read('api/endpoints.ts');
    assert.match(endpoints, /\/api\/v1\/bimanyay\/timeline\$\{caseId \? `\?case_id=\$\{enc\(caseId\)\}` : ''\}/);
    const screen = read('screens/BimaNyayScreen.tsx');
    const call = screen.slice(screen.indexOf('api.bimanyay.getTimeline('), screen.indexOf('setTimeline(timelineResult)'));
    assert.match(call, /caseId \?\? undefined/);
    assert.match(call, /getCaseAccessToken\(caseId\)/);
  });

  it('the scan consent names Groq and the 90 days in every language', () => {
    const consents = read('translations/strings.ts').match(/consentText: '[^']+'/g) ?? [];
    assert.equal(consents.length, 3);
    for (const c of consents) assert.ok(/Groq/.test(c) && /90/.test(c), c);
  });
});
