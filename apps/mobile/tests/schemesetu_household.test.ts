import { describe, it } from 'node:test';
import assert from 'node:assert';
import { readFileSync, readdirSync } from 'node:fs';
import { join } from 'node:path';
import {
  checkBody, deskText, nextQuestion, QUESTION_ORDER, sourceKey, sourceName, withAnswer, type HouseholdCheckResult,
} from '../src/services/household';
import { NEWER_THAN_APP, PAGE_WARNING, STATES, WARNING, wordFor } from '../src/services/schemeWords';
import { format } from '../src/translations/tr';

const SRC = join(__dirname, '..', 'src');
const read = (...path: string[]) => readFileSync(join(SRC, ...path), 'utf8');
const screens = [read('screens', 'SchemeSetuScreen.tsx'), ...readdirSync(join(SRC, 'screens', 'schemesetu')).map((f) => read('screens', 'schemesetu', f))].join('\n');

const ORDER = { url: 'https://gr.maharashtra.gov.in/a.pdf', document: 'GR', publisher: 'Government of Maharashtra, Public Health', date: null, pages: '1-3' };
const RESULT = {
  schemes: [{ key: 'MJPJAY_FAMILY', scheme_name: 'MJPJAY', outcome: 'QUALIFIES', because: 'MAHARASHTRA_FAMILY', sources: [ORDER], step: null, step_link: null, warning: 'PMJAY_CHECKED_FIRST' }],
  open_questions: [],
  carry: [{ key: 'RATION_CARD', source: ORDER }],
  ask_at_desk: ['OTHER_PAPERS'],
  if_refused: { ask_in_writing: ['REASON'], rules_to_show: [], where_to_go: [] },
  rules_read_on: '2026-09-13',
} as unknown as HouseholdCheckResult;

// The household check on the phone (ADR-068, ADR-073).
// Plan item S8 (ADR-085).
describe('the official pages behind an answer, on the phone', () => {
  it('marks a page that may be out of date in the text for the help desk', () => {
    const marked = { ...RESULT, schemes: [{ ...RESULT.schemes[0], sources: [{ ...ORDER, page_warning: 'CHANGED' }] }] } as unknown as HouseholdCheckResult;
    assert.match(deskText({}, marked, '2026-12-29', format), /a\.pdf \(page 1-3\) \(May be out of date\)/);
  });

  it('says it in full outside the folded part, and marks each link', () => {
    const card = read('screens', 'schemesetu', 'SchemeAnswers.tsx');
    assert.match(card, /<PageWarnings pages=\{\[\.\.\.s\.sources, s\.step_link\]\} \/>\s*<SourceTrace/);
    assert.match(read('screens', 'schemesetu', 'SourceLink.tsx'), /page_warning \? .*May be out of date/);
    for (const warning of ['CHANGED', 'GONE', 'LONG_AGO']) assert.match(wordFor(PAGE_WARNING, warning) ?? '', /\{date\}.*ask the desk/);
  });
});

describe('mobile SchemeSetu household check', () => {
  it('never sends "I don\'t know" as a no', () => {
    const said = withAnswer(withAnswer({}, 'location_state', 'Goa'), 'on_pmjay_list', 'no');
    assert.deepStrictEqual(checkBody(said), { location_state: 'Goa', on_pmjay_list: false });
    assert.deepStrictEqual(checkBody(withAnswer(said, 'on_pmjay_list', null)), { location_state: 'Goa' });
  });

  it('asks about the special groups of the Maharashtra order, and sends the answer', () => {
    assert.ok(QUESTION_ORDER.includes('in_maharashtra_special_group'));
    assert.deepStrictEqual(checkBody({ in_maharashtra_special_group: 'yes' }), { in_maharashtra_special_group: true });
  });

  it('forgets the kind of ration card when there is no such card any more', () => {
    const said = { has_maharashtra_ration_card: 'yes', has_antyodaya_ration_card: 'yes' };
    assert.deepStrictEqual(withAnswer(said, 'has_maharashtra_ration_card', 'no'), { has_maharashtra_ration_card: 'no' });
    assert.deepStrictEqual(withAnswer(said, 'has_maharashtra_ration_card', null), {});
    assert.deepStrictEqual(withAnswer(said, 'on_pmjay_list', 'no'), { ...said, on_pmjay_list: 'no' });
  });

  it('asks only what the server says is open, and passes over a question it has no words for', () => {
    assert.strictEqual(nextQuestion(undefined, {}, []), 'location_state');
    assert.strictEqual(nextQuestion(['on_pmjay_list'], {}, []), 'on_pmjay_list');
    assert.strictEqual(nextQuestion(['on_pmjay_list'], {}, ['on_pmjay_list']), null);
    assert.strictEqual(nextQuestion(['a_newer_question' as never], {}, []), null);
  });

  it('gives each warning its own words, and says so when the server is newer than the app', () => {
    assert.strictEqual(new Set(Object.values(WARNING)).size, 3);
    assert.match(deskText({}, RESULT, '2026-12-29', format), /can be in only one of them/);
    const newer = { ...RESULT, schemes: [{ ...RESULT.schemes[0], warning: 'A_NEW_ONE' }] } as unknown as HouseholdCheckResult;
    assert.ok(deskText({}, newer, '2026-12-29', format).includes(NEWER_THAN_APP));
    assert.strictEqual(wordFor(WARNING, 'toString'), null);
  });

  it('names the page of a long order, and keeps two parts of one order apart', () => {
    assert.strictEqual(sourceName(ORDER as never, format), 'Government of Maharashtra (gr.maharashtra.gov.in), page 1-3');
    assert.notStrictEqual(sourceKey(ORDER as never), sourceKey({ ...ORDER, pages: '9' } as never));
    assert.match(deskText({}, RESULT, '2026-12-29', format), /a\.pdf \(page 1-3\)/);
  });

  it('shares a page with no place for a name or a card number, and says it is not a decision', () => {
    const page = deskText({ location_state: 'Maharashtra' }, RESULT, '2026-12-29', format);
    assert.doesNotMatch(page, /Name:|Aadhaar number|Card number/i);
    assert.match(page, /not an official decision/);
    assert.match(page, /Family lives in: Maharashtra/);
    assert.match(page, /On the official PM-JAY list: Not known/);
  });

  it('keeps nothing: no storage, no waiting queue, no typed text', () => {
    assert.doesNotMatch(screens, /enqueueAction|setStored|SecureStore|AsyncStorage|TextInput|console\./);
    assert.doesNotMatch(read('hooks', 'useOfflineQueue.ts'), /case 'CHECK_SCHEME'/);
  });

  it('drops the last result when a check fails', () => {
    assert.match(screens, /setSaid\(\(now\) => \(\{ \.\.\.now, checked: null \}\)\)/);
  });

  it('offers the 36 states and union territories once each', () => {
    assert.strictEqual(new Set(STATES).size, 36);
  });
});
