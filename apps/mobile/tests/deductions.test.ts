import { describe, it, afterEach } from 'node:test';
import assert from 'node:assert';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { api } from '../src/api/endpoints';
import {
  MAX_BILL_LINES,
  caseBill,
  linesAsText,
  outcomeText,
  parseAmount,
  parseBillLines,
  readBill,
} from '../src/services/deductions';

// Roadmap 4.4 on mobile (the web app has the same panel): which lines of the person's own bill add up to what
// the insurer deducted. The arithmetic is the API's; this covers reading the pasted bill, taking the lines from
// the case, asking the API and saying the answer.

const realFetch = globalThis.fetch;
afterEach(() => { globalThis.fetch = realFetch; });

type Seen = { url: string; init: RequestInit };
function answerWith(body: unknown, status = 200): Seen[] {
  const seen: Seen[] = [];
  globalThis.fetch = (async (url: string, init: RequestInit) => {
    seen.push({ url, init });
    return new Response(JSON.stringify(body), { status });
  }) as typeof fetch;
  return seen;
}

describe('an amount as people type it (mobile)', () => {
  it('reads rupee signs, Indian grouping, paise and Devanagari digits', () => {
    for (const [text, value] of [['500', 500], ['1,37,900', 137900], ['₹ 2,500.50', 2500.5], ['Rs. 450/-', 450], ['INR 900', 900], ['१२००', 1200]] as const) {
      assert.equal(parseAmount(text), value, text);
    }
  });
  it('refuses what is not one amount', () => {
    for (const text of ['', 'abc', '-5', '12.345', '5 6', '1e3']) assert.equal(parseAmount(text), null, text);
  });
});

describe('a pasted bill (mobile)', () => {
  it('takes the amount at the end of each line and the rest as the description', () => {
    const { lines, unread } = parseBillLines('Gloves x 2   100\nRoom rent (3 days) - ₹9,000\nMRI scan: Rs. 6,500.00\n\nPharmacy\t1200');
    assert.deepEqual(lines, [
      { description: 'Gloves x 2', amount: 100 },
      { description: 'Room rent (3 days)', amount: 9000 },
      { description: 'MRI scan', amount: 6500 },
      { description: 'Pharmacy', amount: 1200 },
    ]);
    assert.deepEqual(unread, []);
  });
  it('names the lines it could not read by number, and never drops them silently', () => {
    const { lines, unread } = parseBillLines('Total as below\nGloves 100\n500\nNursing');
    assert.equal(lines.length, 1);
    assert.deepEqual(unread, [1, 3, 4]);
  });
  it('cuts a very long description to what the API accepts', () => {
    assert.equal(parseBillLines(`${'a'.repeat(300)} 5`).lines[0].description.length, 200);
  });
  it('totals what it read and stops at the API limit of 500 lines', () => {
    assert.equal(MAX_BILL_LINES, 500);
    assert.equal(readBill('Gloves 100\nNursing 250.50\nnothing').total, 350.5);
    assert.equal(readBill('Gloves 1\n'.repeat(500)).tooMany, false);
    assert.equal(readBill('Gloves 1\n'.repeat(501)).tooMany, true);
  });
  it('writes case lines back in a form it can read again', () => {
    const text = linesAsText([{ description: 'MRI scan', amount: 6500 }, { description: 'Gloves', amount: 99.5 }]);
    assert.deepEqual(parseBillLines(text).lines, [{ description: 'MRI scan', amount: 6500 }, { description: 'Gloves', amount: 99.5 }]);
  });
});

describe('the bill lines in the case (mobile)', () => {
  it('asks the case audit and offers its lines as text', async () => {
    const seen = answerWith({ audit_items: [{ item_name: 'MRI\nscan', charged: 6500, kind: 'tests' }, { item_name: 'Room 3 days', charged: 100, kind: 'room' }] });
    assert.deepEqual(await caseBill('CASE 1'), { text: 'MRI scan: 6500\nRoom 3 days: 100', kinds: { 'MRI scan': 'tests', 'Room 3 days': 'room' }, facts: {}, roomDays: '3' });
    assert.ok(seen[0].url.endsWith('/api/v1/billnyay/cases/CASE%201/audit') || seen[0].url.endsWith('/api/v1/billnyay/cases/CASE 1/audit'), seen[0].url);
    assert.equal(seen[0].init.method, 'POST');
  });
  it('says there are none with null, and lets a failure through', async () => {
    answerWith({ audit_items: [] });
    assert.equal(await caseBill('C'), null);
    answerWith({ detail: 'no' }, 404);
    await assert.rejects(caseBill('C'));
  });
});

describe('saying the answer (mobile)', () => {
  const t = (outcome: string, count = 0) => outcomeText({ outcome, match_count: count } as never)!;
  it('names each outcome without calling the insurer wrong', () => {
    assert.match(t('one_match', 1).key, /One set of lines/);
    assert.match(t('several_matches', 3).key, /cannot say which/);
    assert.equal(t('several_matches', 3).vars.count, 3);
    assert.match(t('no_match').key, /No lines add up/);
    assert.match(t('too_many', 40).key, /too many/);
    for (const o of ['one_match', 'several_matches', 'no_match', 'too_many']) assert.doesNotMatch(t(o).key, /wrong|unfair|illegal/i);
  });
});

describe('the lines and the policy together (mobile)', () => {
  const said = (part: object) => outcomeText({ outcome: 'no_match', match_count: 0, ...part } as never);
  it('does not say that nothing adds up right after a calculation that fits', () => {
    assert.equal(said({ calculations: [{ fit: 'less' }, { fit: 'exact' }] }), null);
    assert.match(said({ calculations: [{ fit: 'less' }] })?.key ?? '', /No lines add up/);
    assert.match(said({ outcome: 'one_match', calculations: [{ fit: 'exact' }] })?.key ?? '', /One set of lines/, 'both can fit, so both are shown');
  });
});

describe('asking the API (mobile)', () => {
  const body = { deducted_amount: 500, lines: [{ description: 'Gloves', amount: 500 }] };
  it('posts the amount and lines and returns the answer', async () => {
    const seen = answerWith({ outcome: 'one_match' });
    assert.equal((await api.bimanyay.matchDeduction(body)).outcome, 'one_match');
    assert.ok(seen[0].url.endsWith('/api/v1/bimanyay/deductions/match'), seen[0].url);
    assert.equal(seen[0].init.method, 'POST');
    assert.deepEqual(JSON.parse(String(seen[0].init.body)), body);
  });
  it('rejects on a refusal, with the status', async () => {
    answerWith({ detail: 'sign in' }, 401);
    await assert.rejects(api.bimanyay.matchDeduction(body), (e: { statusCode: number }) => e.statusCode === 401);
  });
});

describe('the panel on the BimaNyay screen (mobile)', () => {
  const read = (p: string) => readFileSync(join(process.cwd(), 'src', ...p.split('/')), 'utf-8');
  const panel = () => read('screens/bimanyay/DeductionMatch.tsx');

  it('is on the screen with the case, the refused amount and the policy limit given for the rejection', () => {
    assert.match(read('screens/BimaNyayScreen.tsx'), /<DeductionMatch caseId=\{caseId\} deniedAmount=\{deniedAmount\} knownPolicy=\{policyFromAnswers\(rejectionFields\(denialCategory, rejection\)\)\} \/>/);
  });
  it('always shows the arithmetic-only notice with a result, and names the lines it did not read', () => {
    assert.match(panel(), /This is arithmetic on the amounts you entered, not a finding about the insurer\./);
    assert.match(panel(), /Not read \(no amount or no name\): line \{lines\}\./);
    assert.match(panel(), /short word list of this project/);
  });
  it('sends the kinds, the choices and the policy facts, and shows the calculations', () => {
    assert.match(panel(), /linesToSend\(lines, kinds, chosen, written\), policy: readPolicy\(policy\)/);
    assert.match(panel(), /<PolicyCalculations result=\{result\} lines=\{lines\} facts=\{facts\} onGroup=\{regroup\} onFact=\{writeFact\} \/>/);
  });
  it('keeps the bill in component state only', () => {
    assert.doesNotMatch(panel() + read('screens/bimanyay/PolicyCalculations.tsx'), /SecureStore|AsyncStorage|useOfflineQueue|useOfflineStorage|enqueueAction|console\./);
  });
});
