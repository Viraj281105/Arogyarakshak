import { afterEach, describe, it } from 'node:test';
import assert from 'node:assert';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { checkCoverage, COVERAGE_PATH, NOTHING_PLANNED, readPlan } from '../src/services/coverage';

// Plan item P5 (ADR-083). The rules and sentences are the web's (web_twins.test.ts); this is what the phone adds.

const real = globalThis.fetch;
afterEach(() => { globalThis.fetch = real; });
const source = (...path: string[]) => readFileSync(join(__dirname, '..', 'src', ...path), 'utf8');
const BODY = { policy: [{ field: 'co_payment' as const, value: '10%', quote: 'Co-pay : 10%', page: 1 }], plan: {} };

describe('the limits of the policy on the phone', () => {
  it('sends the ticked words, and never shows the text of a server error', async () => {
    let sent: { url: string; body: string } | null = null;
    globalThis.fetch = (async (url: string, init: { body: string }) => {
      sent = { url, body: init.body };
      return new Response('{"findings":[],"not_checked":[]}', { status: 200, headers: { 'content-type': 'application/json' } });
    }) as never;
    await checkCoverage(BODY);
    assert.ok(sent!.url.endsWith(COVERAGE_PATH));
    assert.deepStrictEqual(JSON.parse(sent!.body), BODY);
    globalThis.fetch = (async () => new Response('{"detail":"internal words"}', { status: 422 })) as never;
    await assert.rejects(checkCoverage(BODY), (e: Error) => !/internal/.test(e.message));
  });
  it('takes a date only as the hint says', () => {
    assert.deepStrictEqual(readPlan({ ...NOTHING_PLANNED, admission_date: '2027-01-31' }).plan, { admission_date: '2027-01-31' });
    assert.deepStrictEqual(readPlan({ ...NOTHING_PLANNED, admission_date: '31-01-2027' }).wrong, ['admission_date']);
  });
  it('sends only ticked rows, saves nothing, and starts anew for another case', () => {
    const view = source('screens', 'daavisetu', 'PolicyLimits.tsx');
    assert.match(view, /policy: rows\.filter\(\(r\) => ticked\.includes\(r\.id\)\)/);
    assert.match(view, /useState<readonly string\[\]>\(\[\]\)/);
    assert.ok(!/saveClaimFacts|AsyncStorage|enqueueAction/.test(view));
    assert.match(source('screens', 'DaaviSetuScreen.tsx'), /<PolicyLimits key=\{`limits-\$\{caseId\}`\} caseId=\{caseId\} cost=\{entered\.estimated_cost\} \/>/);
  });
});
