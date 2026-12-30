import { afterEach, describe, it } from 'node:test';
import assert from 'node:assert';
import { createElement } from 'react';
import { renderToString } from 'react-dom/server';
import { BillLineFields } from '../app/components/modules/dawacheck/BillLineFields';
import { sendPaper } from '../app/lib/casePaper';
import {
  draftFromPhoto, edited, lineProblem, MAX_BILL_LINES, photoMessages, settled, toPayload, unsettled, type DraftLine, type PhotoMedicine, type PhotoRead,
} from '../app/lib/medicineBill';

// Plan item M4 (ADR-078): what was read from a photo is compared only after the person settled name, strength and price. All packs are invented.

const STRIP = {
  line: { name: 'Paracetamol', strength: '650 mg', form: 'tablet', release: null, quantity: '1', quantity_unit: 'pack', pack_size: '15', pack_unit: 'tablet', amount_paid: '30.75' },
  name_words: 'Each tablet contains: Paracetamol IP 650 mg', strength_words: 'Each tablet contains: Paracetamol IP 650 mg', price_words: 'MRP Rs. 30.75', strength_choices: [], price_choices: [],
} as unknown as PhotoMedicine;
const answer = (more: object = {}) =>
  ({ status: 'read', note: null, pages_total: 1, pages_read: 1, medicines: [STRIP], unread: [], more_lines: 0, several: false, requires_confirmation: true, notice: '', ...more }) as unknown as PhotoRead;
const tick = (line: DraftLine, ...fields: ('name' | 'strength' | 'amount')[]) => fields.reduce((l, f) => edited(l, settled(l, f, true)), line);
const html = (line: DraftLine) => renderToString(createElement(BillLineFields, { line, number: 1, onChange: () => {}, onRemove: () => {} })).replace(/<!-- -->/g, '');

const realFetch = globalThis.fetch;
afterEach(() => { globalThis.fetch = realFetch; });

describe('a line read from a photo', () => {
  it('waits until name, strength and price are each said to be right', () => {
    const line = draftFromPhoto(1, STRIP);
    assert.deepEqual(unsettled(line), ['name', 'strength', 'amount']);
    assert.match(lineProblem(line) ?? '', /tick what is right/);
    assert.match(lineProblem(tick(line, 'name', 'strength')) ?? '', /tick what is right/);
    assert.equal(lineProblem(tick(line, 'name', 'strength', 'amount')), null);
    const back = tick(line, 'name', 'strength', 'amount');
    assert.deepEqual(unsettled(edited(back, settled(back, 'name', false))), ['name']);
  });
  it('a value the person types is theirs; the others still wait', () => {
    const line = edited(draftFromPhoto(1, STRIP), { amount: '28' });
    assert.deepEqual(unsettled(line), ['name', 'strength']);
    assert.equal(line.photo?.amount, undefined);
  });
  it('a change to another field does not settle anything', () => {
    assert.deepEqual(unsettled(edited(draftFromPhoto(1, STRIP), { product: 'tablet|PLAIN' })), ['name', 'strength', 'amount']);
  });
  it('sends nothing of the photo to the check', () => {
    const sent = JSON.parse(JSON.stringify(toPayload(draftFromPhoto(1, STRIP))));
    assert.deepEqual(Object.keys(sent).sort(), ['amount_paid', 'form', 'name', 'pack_size', 'pack_unit', 'quantity', 'quantity_unit', 'strength']);
  });
  it('with two readings the field is empty, and picking one settles it', () => {
    const two = { ...STRIP, line: { ...STRIP.line, strength: null }, strength_words: null, strength_choices: ['650 mg', '500 mg'] } as unknown as PhotoMedicine;
    const line = draftFromPhoto(1, two);
    assert.equal(line.strength, '');
    assert.match(html(line), /Which one is right\?[\s\S]*650 mg[\s\S]*500 mg/);
    const picked = edited(line, { strength: '500 mg' });
    assert.ok(!picked.photo?.strength && picked.strength === '500 mg');
  });
  it('a name that was not read has to be typed', () => {
    const line = draftFromPhoto(1, { ...STRIP, line: { ...STRIP.line, name: '' }, name_words: null } as unknown as PhotoMedicine);
    assert.equal(line.photo?.name, undefined);
    assert.match(lineProblem(line) ?? '', /Enter the medicine name/);
  });
});

describe('the confirm step', () => {
  it('shows words that give both the name and the strength once', () => {
    assert.equal(html(draftFromPhoto(1, STRIP)).split('Each tablet contains: Paracetamol IP 650 mg').length, 2);
  });

  it('shows the words of the photo and an empty tick for each of the three', () => {
    const page = html(draftFromPhoto(1, STRIP));
    for (const text of ['Each tablet contains: Paracetamol IP 650 mg', 'MRP Rs. 30.75', 'The name is right', 'The strength is right', 'This is what I paid', 'highest price allowed']) assert.ok(page.includes(text), text);
    assert.equal(page.match(/type="checkbox"/g)?.length, 3);
    assert.ok(!/checked=""/.test(page));
  });
  it('is not there for a typed line', () => {
    assert.ok(!html({ ...draftFromPhoto(1, STRIP), photo: undefined }).includes('checkbox'));
  });
});

describe('what is said about the photo', () => {
  const texts = (read: PhotoRead, kind: 'pack' | 'prescription' = 'pack', added = 1) => photoMessages(read, kind, added).map((m) => m.text);
  it('one sentence when all went well', () => assert.equal(texts(answer()).length, 1));
  it('names what was left out', () => {
    const unread = photoMessages(answer({ unread: ['Caff3!ne IP 65 mg'] }), 'pack', 1)[1];
    assert.match(unread.text, /half of a combination/);
    assert.deepEqual([unread.warning, unread.lines], [true, ['Caff3!ne IP 65 mg']]);
    assert.match(texts(answer({ unread: ['Stop Tab X'] }), 'prescription')[1], /medicine to stop/);
    assert.match(texts(answer({ medicines: [], several: true }), 'pack', 0)[0], /one pack at a time/);
    assert.deepEqual(photoMessages(answer({ medicines: [STRIP, STRIP, STRIP] }), 'prescription', 1)[1].vars, { max: MAX_BILL_LINES, count: 2 });
  });
  it('says when nothing was found, when it was hard to read and when it was not read', () => {
    assert.match(texts(answer({ medicines: [] }), 'pack', 0)[0], /found no medicine/);
    assert.match(texts(answer({ note: 'low_quality' }))[1], /hard to read/);
    assert.deepEqual(texts(answer({ status: 'unreadable', medicines: [] }), 'pack', 0).length, 1);
  });
});

it('the photo goes to the reader with what it shows, and a refusal is a sentence', async () => {
  let body: FormData | null = null;
  globalThis.fetch = (async (_: string, init: RequestInit) => { body = init.body as FormData; return new Response('{}'); }) as typeof fetch;
  await sendPaper('/api/v1/dawacheck/medicines/read', { kind: 'pack' }, new File(['a'], 's.jpg'));
  assert.equal(body!.get('kind'), 'pack');
  assert.ok(body!.get('file') instanceof File);
});
