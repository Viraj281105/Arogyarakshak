import { afterEach, describe, it } from 'node:test';
import assert from 'node:assert';
import { createElement } from 'react';
import { renderToString } from 'react-dom/server';
import { PaperCheck } from '../app/components/workspace/PaperReader';
import {
  checkPaperFile, DIFFERENCE, FIELD_LABEL, paperFacts, paperPath, paperRows, readPaper, shownValue,
  type PaperField, type PaperKind, type PaperLine, type PaperRead,
} from '../app/lib/casePaper';
import type { LetterReadError } from '../app/lib/denialLetter';

// Plan item K4 (ADR-077): what the person sees of a paper, and what is kept. All papers are invented.

const realFetch = globalThis.fetch;
afterEach(() => { globalThis.fetch = realFetch; });

const field = (name: PaperField['name'], kind: PaperField['kind'], value: string | null, more: object = {}, fact: object = {}): PaperField =>
  ({ name, kind, page: value ? 2 : null, fact_key: null, fact: { state: value ? 'found' : 'not_found', value, quote: value && `As printed: ${value}`, candidates: [], ...fact }, ...more }) as unknown as PaperField;
const line = (text: string, more: object = {}): PaperLine =>
  ({ kind: 'medicine', text, page: 1, name: null, strength: null, form: null, dose: null, limit: null, ...more }) as unknown as PaperLine;
const answer = (type: PaperKind, fields: PaperField[], lines: PaperLine[] = [], more: object = {}) =>
  ({ status: 'read', note: null, pages_total: 3, pages_read: 3, requires_confirmation: true, notice: '', disagreements: [], reading: { document_type: type, fields, lines, more_lines: 0 }, ...more }) as unknown as PaperRead;
const show = (kind: PaperKind, read: PaperRead, keepsDetails = true) =>
  renderToString(createElement(PaperCheck, { kind, read, keepsDetails, onKeep: async () => {} })).replace(/<!-- -->/g, '');

const POLICY = [
  field('policy_number', 'text', 'AB/12', { fact_key: 'policy_number' }),
  field('sum_insured', 'amount', null, { fact_key: 'sum_insured' }, { state: 'unclear', candidates: ['300000', '500000'] }),
  field('period_end', 'date', '2027-03-31', { fact_key: 'policy_end' }),
  field('room_rent_limit', 'text', '1% of the sum insured'),
  field('co_payment', 'text', null),
];

describe('the upload', () => {
  it('sends the file and the type of paper to the open case', async () => {
    let seen: { url: string; init: RequestInit } | null = null;
    globalThis.fetch = (async (url: string, init: RequestInit) => { seen = { url, init }; return new Response('{"status":"unreadable"}'); }) as typeof fetch;
    await readPaper('CASE-1', 'prescription', new File(['a'], 'p.pdf'));
    assert.ok(seen!.url.endsWith(paperPath('CASE-1')));
    const body = seen!.init.body as FormData;
    assert.equal(body.get('document_type'), 'prescription');
    assert.ok(body.get('file') instanceof File);
  });
  it('turns every refusal into a sentence about a paper', async () => {
    for (const [status, kind] of [[400, 'empty'], [401, 'signed_out'], [413, 'too_large'], [415, 'type'], [429, 'busy'], [503, 'busy'], [500, 'other']] as const) {
      globalThis.fetch = (async () => new Response('{"detail":"internal words"}', { status })) as typeof fetch;
      await assert.rejects(readPaper('C', 'policy_schedule', new File(['a'], 'p.pdf')), (e: LetterReadError) => e.kind === kind && !/letter|internal/i.test(e.message), String(status));
    }
    assert.equal(checkPaperFile({ name: 'p.docx', size: 5 })?.kind, 'type');
  });
});

describe('what is kept', () => {
  it('nothing until it is ticked, and then with the paper it came from', () => {
    const rows = paperRows(answer('policy_schedule', POLICY));
    assert.deepEqual(rows.map((r) => r.field.name), ['policy_number', 'sum_insured', 'period_end', 'room_rent_limit']);
    assert.deepEqual(paperFacts('policy_schedule', rows), []);
    const all = rows.map((r) => ({ ...r, ticked: true }));
    assert.deepEqual(paperFacts('policy_schedule', all), [
      { key: 'policy_number', value: 'AB/12', source: 'policy_schedule' },
      { key: 'policy_end', value: '2027-03-31', source: 'policy_schedule' },
    ]);
  });
  it('nothing of a prescription', () => {
    const rows = paperRows(answer('prescription', [field('prescriber', 'text', 'Dr. A')])).map((r) => ({ ...r, ticked: true }));
    assert.deepEqual(paperFacts('prescription', rows), []);
  });
});

describe('the check screen', () => {
  it('shows each value with its words and page, unticked, and the button off', () => {
    const html = show('policy_schedule', answer('policy_schedule', POLICY));
    for (const text of ['AB/12', 'As printed: AB/12', 'Page 2 of the file', '31 Mar 2027', '1% of the sum insured', 'Not found on this paper: Share you pay (co-payment), Limits for single treatments.']) {
      assert.ok(html.includes(text), text);
    }
    assert.ok(!/checked=""/.test(html));
    assert.match(html, /<button[^>]*disabled=""[^>]*>Save the ticked values \(0\)/);
    assert.equal(html.match(/type="checkbox"/g)?.length, 2);
  });
  it('lets the person choose between two readings and chooses none', () => {
    const html = show('policy_schedule', answer('policy_schedule', POLICY));
    assert.equal(html.match(/type="radio"/g)?.length, 2);
    assert.ok(html.includes('₹3,00,000') && html.includes('₹5,00,000') && html.includes('Which one is right?'));
  });
  it('offers nothing to save when the case does not keep details', () => {
    const html = show('policy_schedule', answer('policy_schedule', POLICY), false);
    assert.ok(!html.includes('checkbox') && !html.includes('Save the ticked') && html.includes('AB/12') && html.includes('₹3,00,000 / ₹5,00,000'));
  });
  it('shows medicines as printed, and the unread lines apart from them', () => {
    const lines = [line('Tab A 5 mg', { name: 'A', strength: '5 mg', form: 'Tab', dose: '1-0-1' }), line('Stop B', { kind: 'unread' })];
    const html = show('prescription', answer('prescription', [field('prescriber', 'text', 'Dr. A')], lines, { reading: { document_type: 'prescription', fields: [], lines, more_lines: 4 } }));
    const [table, rest] = [html.slice(html.indexOf('<table'), html.indexOf('</table>')), html.slice(html.indexOf('</table>'))];
    assert.ok(table.includes('5 mg') && table.includes('1-0-1') && !table.includes('Stop B'));
    assert.ok(rest.includes('Stop B') && rest.includes('4 more lines') && html.includes('Nothing of a prescription is saved.'));
  });
  it('shows a medicine in the letters of the paper, not in the capitals of the table', () => {
    const lines = [line('Tab A 5 mg', { name: 'A 5 mg + B 10 mg' })];
    assert.match(show('prescription', answer('prescription', [], lines)), /<th scope="row" style="text-transform:none[^"]*">A 5 mg \+ B 10 mg</);
  });
  it('shows the limits of a policy, and then does not call them missing', () => {
    const limits = [line('Cataract limit : Rs. 40,000 per eye', { kind: 'sub_limit', name: 'Cataract limit', limit: 'Rs. 40,000 per eye' })];
    const html = show('policy_schedule', answer('policy_schedule', POLICY, limits));
    assert.ok(html.includes('<li>Cataract limit: Rs. 40,000 per eye</li>') && !html.includes('co-payment), Limits'));
  });
  it('names what does not match and calls neither side wrong', () => {
    const disagreements = [
      { kind: 'differs_from_case', field: 'policy_number', document_value: 'AB/12', other_value: 'AB/13' },
      { kind: 'stay_outside_policy_period', field: 'period_start', document_value: '2026-04-01 / 2027-03-31', other_value: '2026-03-20' },
    ];
    const html = show('policy_schedule', answer('policy_schedule', [...POLICY, field('period_start', 'date', '2026-04-01')], [], { disagreements }));
    assert.ok(html.includes('Policy number: this paper says AB/12, and your case says AB/13.'));
    assert.ok(html.includes('1 Apr 2026 – 31 Mar 2027 on this paper, 20 Mar 2026 in your case'));
    assert.ok(Object.values(DIFFERENCE).every((s) => !/\bwrong\b/.test(s)));
  });
  it('says when the paper was not read, or only in part, or is another kind', () => {
    assert.ok(show('prescription', answer('prescription', [], [], { status: 'unreadable', reading: null })).includes('could not read this file'));
    assert.ok(show('policy_schedule', answer('policy_schedule', POLICY, [], { note: 'partial', pages_read: 1 })).includes('1 of 3 pages'));
    assert.ok(show('policy_schedule', answer('policy_schedule', POLICY, [], { note: 'low_quality' })).includes('hard to read'));
    assert.ok(show('policy_schedule', answer('policy_schedule', [field('co_payment', 'text', null)])).includes('right kind of paper'));
  });
  it('has a name for every value, and keeps a date on its day', () => {
    assert.ok(Object.values(FIELD_LABEL).every(Boolean));
    assert.equal(shownValue('2026-01-01', 'date', 'en-IN'), '1 Jan 2026');
    assert.equal(shownValue('1% of the sum insured', 'text', 'en-IN'), '1% of the sum insured');
  });
});
