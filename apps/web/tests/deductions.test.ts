import { describe, it, afterEach } from 'node:test';
import assert from 'node:assert';
import { MAX_BILL_LINES, matchDeduction, outcomeText, parseAmount, parseBillLines, linesAsText } from '../app/lib/deductions';

// Roadmap 4.4: which lines of the person's own bill add up to what the insurer deducted. The arithmetic is the
// API's; this covers reading the pasted bill and saying the answer.

const realFetch = globalThis.fetch;
afterEach(() => { globalThis.fetch = realFetch; });

describe('an amount as people type it', () => {
  it('reads rupee signs, Indian grouping, paise and Devanagari digits', () => {
    for (const [text, value] of [['500', 500], ['1,37,900', 137900], ['₹ 2,500.50', 2500.5], ['Rs. 450/-', 450], ['INR 900', 900], ['१२००', 1200]] as const) {
      assert.equal(parseAmount(text), value, text);
    }
  });
  it('refuses what is not one amount', () => {
    for (const text of ['', 'abc', '-5', '12.345', '5 6', '1e3']) assert.equal(parseAmount(text), null, text);
  });
});

describe('a pasted bill', () => {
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
  it('reports the lines it could not read with their number, and never drops them silently', () => {
    const { lines, unread } = parseBillLines('Total as below\nGloves 100\n500\nNursing');
    assert.equal(lines.length, 1);
    assert.deepEqual(unread, [1, 3, 4]);
  });
  it('cuts a very long description to what the API accepts', () => {
    assert.equal(parseBillLines(`${'a'.repeat(300)} 5`).lines[0].description.length, 200);
  });
  it('writes case lines back in a form it can read again', () => {
    const text = linesAsText([{ description: 'MRI scan', amount: 6500 }, { description: 'Gloves', amount: 99.5 }]);
    assert.deepEqual(parseBillLines(text).lines, [{ description: 'MRI scan', amount: 6500 }, { description: 'Gloves', amount: 99.5 }]);
  });
  it('knows the API limit', () => assert.equal(MAX_BILL_LINES, 500));
});

describe('saying the answer', () => {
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

describe('the lines and the policy together', () => {
  const said = (part: object) => outcomeText({ outcome: 'no_match', match_count: 0, ...part } as never);
  it('does not say that nothing adds up right after a calculation that fits', () => {
    assert.equal(said({ calculations: [{ fit: 'less' }, { fit: 'exact' }] }), null);
    assert.match(said({ calculations: [{ fit: 'less' }] })?.key ?? '', /No lines add up/);
    assert.match(said({ outcome: 'one_match', calculations: [{ fit: 'exact' }] })?.key ?? '', /One set of lines/, 'both can fit, so both are shown');
  });
});

describe('asking the API', () => {
  const body = { deducted_amount: 500, lines: [{ description: 'Gloves', amount: 500 }] };
  it('posts the amount and lines and returns the answer', async () => {
    let seen: RequestInit | null = null;
    globalThis.fetch = (async (_: string, init: RequestInit) => { seen = init; return new Response(JSON.stringify({ outcome: 'one_match' })); }) as typeof fetch;
    assert.equal((await matchDeduction(body)).outcome, 'one_match');
    assert.equal(seen!.method, 'POST');
    assert.deepEqual(JSON.parse(String(seen!.body)), body);
  });
  it('throws on a refusal, with the status', async () => {
    globalThis.fetch = (async () => new Response('{}', { status: 401 })) as typeof fetch;
    await assert.rejects(matchDeduction(body), (e: { status: number }) => e.status === 401);
  });
});
