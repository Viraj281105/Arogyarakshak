import { describe, it } from 'node:test';
import assert from 'node:assert';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { createElement } from 'react';
import { renderToStaticMarkup } from 'react-dom/server';
import { DeskSheet } from '../app/components/modules/schemesetu/DeskSheet';
import { OneQuestion } from '../app/components/modules/schemesetu/OneQuestion';
import { checkBody, nextQuestion, QUESTION_ORDER, sameAnswers, stateToKeep, withAnswer, type Household, type HouseholdCheckResult } from '../app/components/modules/schemesetu/household';
import { translator } from '../app/i18n/format';
import hi from '../app/i18n/locales/hi';

// The household check on the web (ADR-068): one question at a time, a page for the help desk, nothing that names a person.
const DIR = join(process.cwd(), 'app', 'components', 'modules');
const read = (...p: string[]) => readFileSync(join(DIR, ...p), 'utf8');
const NOTHING: Household = {
  location_state: '', has_maharashtra_ration_card: 'unknown', has_antyodaya_ration_card: 'unknown', in_maharashtra_special_group: 'unknown', has_member_aged_70_or_above: 'unknown',
  is_asha_or_anganwadi_family: 'unknown', on_pmjay_list: 'unknown',
};
const SOURCE = { url: 'https://www.pib.gov.in/PressReleasePage.aspx?PRID=2053883', document: 'd', publisher: 'p', date: null, retrieved_on: '2026-09-13', supports: 's' };
const RESULT: HouseholdCheckResult = {
  schemes: [
    { key: 'PMJAY_FAMILY', scheme_name: 'PMJAY', outcome: 'ONE_STEP', because: 'LIST_NOT_CHECKED', step: 'CHECK_OFFICIAL_LIST', step_link: { ...SOURCE, url: 'https://beneficiary.nha.gov.in' }, sources: [SOURCE] },
    { key: 'PMJAY_AGED_70', scheme_name: 'PMJAY', outcome: 'QUALIFIES', because: 'MEMBER_AGED_70', sources: [SOURCE] },
  ],
  open_questions: ['on_pmjay_list'],
  carry: [{ key: 'PMJAY_CARD_AGED_70', source: SOURCE }],
  ask_at_desk: ['ARE_WE_LISTED', 'OTHER_PAPERS'],
  if_refused: { ask_in_writing: ['REASON', 'DATE'], rules_to_show: [], where_to_go: [] },
  rules_read_on: '2026-09-13',
};

describe('SchemeSetu household check: the answers', () => {
  it('leaves out what the person does not know, and never turns it into a "no"', () => {
    assert.deepEqual(checkBody(NOTHING), {});
    assert.deepEqual(checkBody({ ...NOTHING, location_state: 'Goa', on_pmjay_list: 'no', has_member_aged_70_or_above: 'yes' }), {
      location_state: 'Goa', has_member_aged_70_or_above: true, on_pmjay_list: false,
    });
  });

  it('asks the first open question that was neither answered nor skipped', () => {
    assert.equal(nextQuestion(undefined, NOTHING, []), 'location_state');
    assert.equal(nextQuestion(['location_state', 'on_pmjay_list'], NOTHING, ['location_state']), 'on_pmjay_list');
    assert.equal(nextQuestion(['on_pmjay_list'], { ...NOTHING, on_pmjay_list: 'yes' }, []), null);
    assert.equal(nextQuestion([], NOTHING, []), null);
  });

  it('skipping everything ends the questions', () => {
    const skipped: (typeof QUESTION_ORDER)[number][] = [];
    for (let next = nextQuestion(QUESTION_ORDER, NOTHING, skipped); next; next = nextQuestion(QUESTION_ORDER, NOTHING, skipped)) skipped.push(next);
    assert.deepEqual(skipped, [...QUESTION_ORDER]);
  });

  it('forgets the kind of ration card when there is no such card any more', () => {
    const said: Household = { ...NOTHING, has_maharashtra_ration_card: 'yes', has_antyodaya_ration_card: 'yes' };
    assert.equal(withAnswer(said, 'has_maharashtra_ration_card', 'no').has_antyodaya_ration_card, 'unknown');
    assert.equal(withAnswer(said, 'has_maharashtra_ration_card', 'yes').has_antyodaya_ration_card, 'yes');
    assert.equal(withAnswer(said, 'on_pmjay_list', 'no').has_antyodaya_ration_card, 'yes');
  });

  it('notices when the form below changed an answer', () => {
    assert.ok(sameAnswers(NOTHING, { ...NOTHING }));
    for (const key of QUESTION_ORDER) assert.ok(!sameAnswers(NOTHING, { ...NOTHING, [key]: 'yes' }), key);
  });
});

describe('SchemeSetu household check: the page for the help desk', () => {
  const sheet = (tr = translator(undefined)) =>
    renderToStaticMarkup(createElement(DeskSheet, { household: { ...NOTHING, location_state: 'Goa', has_member_aged_70_or_above: 'yes' }, check: RESULT, date: '28 December 2026', rulesReadOn: '13 September 2026', tr }));

  it('has the result, the step, the answers, the questions, the papers and the date', () => {
    const html = sheet();
    for (const text of ['28 December 2026', '13 September 2026', 'You qualify, on your answers', 'One step can decide it', 'https://beneficiary.nha.gov.in',
      'PRID=2053883', 'Goa', 'Not known', 'Is our family on the PM-JAY list?', 'if it was already made', 'The reason for the refusal', 'This is not an official decision']) {
      assert.ok(html.includes(text), text);
    }
  });

  it("says so when two answers do not fit together", () => {
    const check = { ...RESULT, schemes: [{ ...RESULT.schemes[1], warning: "TOLD_NOT_LISTED" as const }] };
    const html = renderToStaticMarkup(createElement(DeskSheet, { household: NOTHING, check, date: "d", rulesReadOn: "r", tr: translator(undefined) }));
    assert.ok(html.includes("Your answers do not fit together"));
  });

  it('gives each warning its own words, not the words of another one', () => {
    const say = (warning: 'CHOOSE_ONE_SCHEME' | 'PMJAY_CHECKED_FIRST') =>
      renderToStaticMarkup(createElement(DeskSheet, { household: NOTHING, check: { ...RESULT, schemes: [{ ...RESULT.schemes[1], warning }] }, date: 'd', rulesReadOn: 'r', tr: translator(undefined) }));
    assert.match(say('CHOOSE_ONE_SCHEME'), /must choose one of the two, and giving up the other is for good/);
    assert.match(say('PMJAY_CHECKED_FIRST'), /can be in only one of them/);
    for (const w of ['CHOOSE_ONE_SCHEME', 'PMJAY_CHECKED_FIRST'] as const) assert.doesNotMatch(say(w), /do not fit together/);
  });

  it('is in the language of the reader', () => {
    const html = sheet(translator(hi));
    assert.match(html, /गोवा/);
    // Only names of schemes and web addresses stay in Latin letters.
    const words = html.replace(/<[^>]+>/g, ' ').replace(/https?:\S+/g, ' ').match(/[A-Za-z]{3,}/g) ?? [];
    assert.deepEqual(words.filter((w) => !['JAY', 'December', 'September'].includes(w)), []);
  });

  it('is what prints, in large type, while everything else on the page is hidden', () => {
    const css = read('schemesetu', 'schemesetu.css');
    assert.match(css, /@media print \{[\s\S]*body:has\(> \.ss-print-only\) > \*:not\(\.ss-print-only\) \{ display: none !important; \}/);
    assert.match(css, /\.ss-sheet \{[^}]*font-size: 14pt/);
  });
});

describe('SchemeSetu household check: the screen', () => {
  const files = ['HouseholdCheck.tsx', 'OneQuestion.tsx', 'SchemeAnswers.tsx', 'DeskVisit.tsx', 'DeskSheet.tsx'].map((f) => read('schemesetu', f));

  it('has nowhere to type anything, so no name or number can be given', () => {
    for (const src of files) assert.doesNotMatch(src, /<input|<textarea|contentEditable/);
  });

  it('keeps nothing in the browser', () => {
    for (const src of files) assert.doesNotMatch(src, /localStorage|sessionStorage|document\.cookie|indexedDB/);
  });

  it('offers "I don\'t know" outside the choice between question types', () => {
    const src = read('schemesetu', 'OneQuestion.tsx');
    assert.ok(src.indexOf('tr("I don\'t know")') > src.lastIndexOf(')}\n        <button'));
  });

  it('loads on demand, and the older check gets the same answers', () => {
    const view = read('SchemeSetuView.tsx');
    assert.match(view, /dynamic\(\(\) => import\("\.\/schemesetu\/HouseholdCheck"\)/);
    assert.match(view, /on_pmjay_list: onList === "unknown" \? "not_sure" : onList/);
    assert.match(view, /maharashtra_ration_card: rationCard === "unknown" \? "not_sure" : rationCard/);
    assert.match(view, /antyodaya_ration_card: antyodaya === "unknown" \? "not_sure" : antyodaya/);
    assert.match(view, /maharashtra_special_group: specialGroup === "unknown" \? "not_sure" : specialGroup/);
  });
});

// Plan item K6 (ADR-084).
describe('the state that the case already knows', () => {
  it('is saved when it differs from what the person chose last, so going back to the saved one is saved too', () => {
    assert.strictEqual(stateToKeep('Goa', '', 'Kerala'), 'Goa');
    assert.strictEqual(stateToKeep('Kerala', 'Goa', 'Kerala'), 'Kerala');
    assert.strictEqual(stateToKeep('Kerala', '', 'Kerala'), null);
    assert.strictEqual(stateToKeep('', 'Goa', 'Kerala'), null, '"I do not know" leaves the saved state alone');
  });
  it('stands in the question and in the form, and is marked as coming from the case', () => {
    const one = renderToStaticMarkup(createElement(OneQuestion, { question: 'location_state', knownState: 'Kerala', busy: false, onAnswer: () => undefined, onSkip: () => undefined }));
    assert.match(one, /<option value="Kerala" selected="">/);
    assert.match(one, /from your case/);
  });
});
