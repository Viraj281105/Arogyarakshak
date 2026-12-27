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

  it('confirmed facts are kept with the case, and never the name of the patient (ADR-041)', () => {
    const dispute = read('screens/BimaNyayScreen.tsx');
    assert.match(dispute, /const applyLetterValues = \(patch: ConfirmedLetter, facts: ClaimFactInput\[\]\) => \{[^}]*\}, patch\);\s+void keep\(facts, outdatedFacts\(saved, outdated\)\);/);
    assert.match(dispute, /void keep\(\s*\[\.\.\.factsFromForm\([^\n]*\), \.\.\.answers\.save\]/);
    const preauth = read('screens/DaaviSetuScreen.tsx');
    const kept = preauth.slice(preauth.indexOf('const typed: ClaimFactInput[]'), preauth.indexOf('void keep('));
    assert.match(kept, /policy_number/);
    assert.doesNotMatch(kept, /patient/i);
  });

  it('the scan consent says the policy number and the illness are kept, in every language', () => {
    const consents = read('translations/strings.ts').match(/consentText: '[^']+'/g) ?? [];
    for (const word of [/policy number and the illness/, /पॉलिसी नंबर और बीमारी/, /पॉलिसी क्रमांक आणि आजार/]) {
      assert.equal(consents.filter((c) => word.test(c)).length, 1);
    }
  });

  it('the scan consent names Groq and the 90 days in every language', () => {
    const consents = read('translations/strings.ts').match(/consentText: '[^']+'/g) ?? [];
    assert.equal(consents.length, 3);
    for (const c of consents) assert.ok(/Groq/.test(c) && /90/.test(c), c);
  });
});
