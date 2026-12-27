import { describe, it } from 'node:test';
import assert from 'node:assert';
import type { DenialLetterRead } from '../src/services/denialLetter';
import {
  FORM_CATEGORIES, TYPED, actionRows, amountWarnings, categoryState, chooseCandidate, collectPatch, confirmedCount,
  dateIsOverAYearOld, dateProblem, editRow, initialRows, isReady, letterCategory, collectFacts, letterRows, pendingCount, picksAnotherReason, rowStatus, tickRow,
  type RowState,
} from '../src/services/confirmFacts';

// Task 3.4: the same rules as the web app's tests/confirm_facts.test.ts, run against the mobile copy.
// Task 3.3: the reader only proposes. A value reaches the form from a row the person confirmed, never otherwise.

const TODAY = '2026-12-14';
const nf = { state: 'not_found', value: null, quote: null, candidates: [], source: 'rules' } as const;
const found = (value: string, quote = value, source: 'rules' | 'model' = 'rules') => ({ state: 'found', value, quote, candidates: [], source }) as const;
const unclear = (...candidates: string[]) => ({ state: 'unclear', value: null, quote: null, candidates, source: 'rules' }) as const;

function facts(over: Record<string, unknown> = {}): DenialLetterRead['facts'] {
  return { insurer_name: nf, policy_number: nf, claim_number: nf, letter_date: nf, claimed_amount: nf, paid_amount: nf, denied_amount: nf, stated_reason: nf, clause_cited: nf, ...over } as unknown as DenialLetterRead['facts'];
}
const row = (rows: RowState[], field: string) => rows.find((r) => r.spec.field === field)!;
const replace = (rows: RowState[], next: RowState) => rows.map((r) => (r.spec.field === next.spec.field ? next : r));

describe('opening the screen confirms nothing', () => {
  const rows = initialRows(facts({ policy_number: found('POL-1'), claimed_amount: found('185000'), letter_date: found('2026-11-04') }));
  it('every proposed value is waiting, and nothing reaches the form', () => {
    assert.equal(rowStatus(row(rows, 'policy_number'), TODAY), 'needs_action');
    assert.deepEqual(collectPatch(rows, TODAY, null), {});
    assert.equal(isReady(rows, TODAY), false);
    assert.equal(pendingCount(rows, TODAY), 3);
  });
  it('a found row waiting for a tick still carries its proposed value for display', () => {
    assert.equal(row(rows, 'policy_number').value, 'POL-1');
  });
});

describe('ticking or editing confirms; only confirmed values reach the form', () => {
  let rows = initialRows(facts({ policy_number: found('POL-1'), insurer_name: found('Example Insurance'), claimed_amount: found('185000') }));
  it('a tick confirms that row only', () => {
    rows = replace(rows, tickRow(row(rows, 'policy_number'), true));
    assert.deepEqual(collectPatch(rows, TODAY, null), { policyNumber: 'POL-1' });
  });
  it('an edit confirms the edited value, not the proposal', () => {
    rows = replace(rows, editRow(row(rows, 'insurer_name'), 'Example General Insurance'));
    assert.equal(collectPatch(rows, TODAY, null).insurerName, 'Example General Insurance');
    assert.equal(collectPatch(rows, TODAY, null).claimedAmount, undefined, 'the unticked amount stays out');
  });
  it('un-ticking, or emptying a value, takes it back out', () => {
    rows = replace(rows, tickRow(row(rows, 'policy_number'), false));
    assert.equal(collectPatch(rows, TODAY, null).policyNumber, undefined);
    rows = replace(rows, editRow(row(rows, 'insurer_name'), '  '));
    assert.equal(collectPatch(rows, TODAY, null).insurerName, undefined);
  });
  it('the paid amount and the clause go to the rules like any other value: once confirmed', () => {
    const r = initialRows(facts({ paid_amount: found('0'), clause_cited: found('Clause 4.2') }));
    assert.equal(rowStatus(row(r, 'paid_amount'), TODAY), 'needs_action');
    assert.deepEqual(collectPatch(r, TODAY, null), {});
    assert.deepEqual(collectPatch(r.map((x) => tickRow(x, true)), TODAY, null), { paidAmount: '0', clauseText: 'Clause 4.2', clauseCited: 'yes' });
  });
  it('for every fact the reader can propose: unticked, it is neither sent nor saved', () => {
    const fields = Object.keys(facts());
    const all = initialRows(facts(Object.fromEntries(fields.map((f) => [f, found(f.endsWith('amount') ? '100' : f === 'letter_date' ? '2026-11-04' : 'X')]))));
    assert.equal(all.length, fields.length);
    for (const one of all) {
      const others = all.map((x) => tickRow(x, x !== one));
      const sent = collectPatch(others, TODAY, null);
      assert.equal(one.spec.target in sent, false, one.spec.field);
      assert.equal(collectFacts(others, TODAY, null).some((x) => x.key === one.spec.field), false, one.spec.field);
      assert.equal(isReady(others, TODAY), false, one.spec.field);
    }
  });
});

describe('unclear facts are never decided for the person', () => {
  const rows = initialRows(facts({ claimed_amount: unclear('185000', '158000') }));
  it('nothing is chosen, so nothing is sent and the screen is not ready', () => {
    const r = row(rows, 'claimed_amount');
    assert.equal(r.value, '');
    assert.equal(rowStatus(r, TODAY), 'needs_action');
    assert.equal(isReady(rows, TODAY), false);
  });
  it('choosing a candidate fills it; choosing "type it" empties it until typed', () => {
    const chosen = chooseCandidate(row(rows, 'claimed_amount'), '158000');
    assert.equal(rowStatus(chosen, TODAY), 'done');
    assert.equal(collectPatch(replace(rows, chosen), TODAY, null).claimedAmount, '158000');
    const typing = chooseCandidate(chosen, TYPED);
    assert.equal(rowStatus(typing, TODAY), 'needs_action');
    assert.equal(rowStatus(editRow(typing, '170000'), TODAY), 'done');
  });
});

describe('a missing fact is a blank to fill by hand, not a blocker', () => {
  it('empty rows do not stop the person; what they type is theirs', () => {
    const rows = initialRows(facts({ policy_number: found('POL-1') }));
    assert.equal(rowStatus(row(rows, 'claim_number'), TODAY), 'empty');
    const done = replace(rows, tickRow(row(rows, 'policy_number'), true));
    assert.equal(isReady(done, TODAY), true);
    const typed = replace(done, editRow(row(done, 'claim_number'), 'CLM-7'));
    assert.equal(collectPatch(typed, TODAY, null).claimNumber, 'CLM-7');
  });
});

describe('the letter date sets deadlines, so it is checked hardest', () => {
  it('rejects a future date, an impossible date and text', () => {
    assert.ok(dateProblem('2027-01-01', TODAY));
    assert.ok(dateProblem('2026-02-30', TODAY));
    assert.ok(dateProblem('04/11/2026', TODAY));
    assert.equal(dateProblem('2026-11-04', TODAY), null);
    assert.equal(dateProblem(TODAY, TODAY), null);
  });
  it('a proposed future date cannot be confirmed into the form', () => {
    let rows = initialRows(facts({ letter_date: found('2027-03-01') }));
    rows = replace(rows, tickRow(row(rows, 'letter_date'), true));
    assert.equal(rowStatus(row(rows, 'letter_date'), TODAY), 'problem');
    assert.equal(collectPatch(rows, TODAY, null).replyDate, undefined);
    assert.equal(isReady(rows, TODAY), false);
  });
  it('flags a date more than a year old without blocking it', () => {
    assert.equal(dateIsOverAYearOld('2025-12-13', TODAY), true);
    assert.equal(dateIsOverAYearOld('2025-12-14', TODAY), false);
    let rows = initialRows(facts({ letter_date: found('2025-01-10') }));
    rows = replace(rows, tickRow(row(rows, 'letter_date'), true));
    assert.equal(collectPatch(rows, TODAY, null).replyDate, '2025-01-10');
  });
});

describe('amounts', () => {
  it('a value that is not a plain number cannot be confirmed', () => {
    let rows = initialRows(facts({ claimed_amount: found('Rs 1,85,000') }));
    rows = replace(rows, tickRow(row(rows, 'claimed_amount'), true));
    assert.equal(rowStatus(row(rows, 'claimed_amount'), TODAY), 'problem');
    rows = replace(rows, editRow(row(rows, 'claimed_amount'), '185000'));
    assert.equal(rowStatus(row(rows, 'claimed_amount'), TODAY), 'done');
  });
  it('warns, never blocks, when the figures do not add up', () => {
    let rows = initialRows(facts({ claimed_amount: found('100000'), denied_amount: found('150000'), paid_amount: found('0') }));
    assert.deepEqual(amountWarnings(rows, TODAY), [], 'unconfirmed proposals are not compared');
    rows = rows.map((r) => tickRow(r, true));
    assert.equal(amountWarnings(rows, TODAY).length, 1);
    assert.equal(isReady(rows, TODAY), true);
    rows = replace(rows, editRow(row(rows, 'denied_amount'), '60000'));
    rows = replace(rows, editRow(row(rows, 'paid_amount'), '70000'));
    assert.equal(amountWarnings(rows, TODAY).length, 1, 'paid plus refused more than claimed');
  });
});

describe('the clause row', () => {
  it('a confirmed clause answers "yes"; not finding one never answers "no"', () => {
    let rows = initialRows(facts({ clause_cited: found('Clause 2.21') }));
    assert.deepEqual(collectPatch(rows, TODAY, null), {});
    rows = replace(rows, tickRow(row(rows, 'clause_cited'), true));
    assert.deepEqual(collectPatch(rows, TODAY, null), { clauseText: 'Clause 2.21', clauseCited: 'yes' });
    assert.deepEqual(collectPatch(initialRows(facts()), TODAY, null), {});
  });
});

describe('the denial category', () => {
  const sugg = (o: Partial<DenialLetterRead['category_suggestion']>) => ({ state: 'none', candidates: [], category: null, unsupported_kind: null, ...o }) as DenialLetterRead['category_suggestion'];
  it('only a category the form offers can be applied', () => {
    assert.deepEqual(categoryState(sugg({ state: 'suggested', category: 'INVESTIGATION_ONLY' })), { kind: 'suggested', category: 'INVESTIGATION_ONLY' });
    assert.deepEqual(categoryState(sugg({ state: 'suggested', category: 'CASHLESS_DENIED' })), { kind: 'unavailable', category: 'CASHLESS_DENIED' });
    assert.deepEqual(categoryState(sugg({ state: 'unclear', candidates: ['ROOM_RENT_CAPPING', 'CASHLESS_DENIED'] })), { kind: 'unclear', candidates: ['ROOM_RENT_CAPPING'] });
    assert.deepEqual(categoryState(sugg({ unsupported_kind: 'not_medically_necessary' })), { kind: 'none', unsupported: 'not_medically_necessary' });
    const rows = initialRows(facts());
    assert.equal(collectPatch(rows, TODAY, 'CASHLESS_DENIED').denialCategory, undefined);
    // The two types added in task 4.2/4.3 are offered by the form and can be applied.
    assert.equal(collectPatch(rows, TODAY, 'EXCLUSION_CLAUSE').denialCategory, 'EXCLUSION_CLAUSE');
    assert.equal(collectPatch(rows, TODAY, 'NOT_MEDICALLY_NECESSARY').denialCategory, 'NOT_MEDICALLY_NECESSARY');
    assert.equal(collectPatch(rows, TODAY, 'ROOM_RENT_CAPPING').denialCategory, 'ROOM_RENT_CAPPING');
    assert.equal(collectPatch(rows, TODAY, null).denialCategory, undefined);
    assert.ok(FORM_CATEGORIES.includes('PED_NON_DISCLOSURE'));
    for (const added of ['WAITING_PERIOD', 'MISSING_DOCUMENTS', 'NON_PAYABLE_ITEMS']) assert.equal(collectPatch(rows, TODAY, added).denialCategory, added);
  });
});

describe('the confirmed rows as facts to keep (ADR-041)', () => {
  const keys = (rows: ReturnType<typeof initialRows>) => collectFacts(rows, TODAY, null).map((f) => f.key);
  it('an unconfirmed value is never kept', () => {
    const rows = initialRows(facts({ policy_number: found('P-1'), claimed_amount: unclear('1', '2'), paid_amount: found('5') }));
    assert.deepEqual(keys(rows), []);
  });
  it('a ticked value is marked as the letter, an edited one as typed', () => {
    let rows = initialRows(facts({ policy_number: found('P-1'), insurer_name: found('Sample') }));
    rows = replace(rows, tickRow(row(rows, 'policy_number'), true));
    rows = replace(rows, editRow(row(rows, 'insurer_name'), 'Sample Insurer'));
    const kept = collectFacts(rows, TODAY, 'MADE_UP');
    assert.deepEqual(kept.map((f) => [f.key, f.value, f.source]), [['insurer_name', 'Sample Insurer', 'typed'], ['policy_number', 'P-1', 'insurer_letter']]);
    assert.ok(kept.every((f) => f.quote === undefined));
  });
  it("only the reason and the clause carry the letter's words, and not once edited", () => {
    let rows = initialRows(facts({ stated_reason: found('Bills missing'), clause_cited: found('4.1') }));
    rows = replace(rows, tickRow(row(rows, 'stated_reason'), true));
    rows = replace(rows, tickRow(row(rows, 'clause_cited'), true));
    assert.ok(collectFacts(rows, TODAY, null).every((f) => f.quote));
    rows = replace(rows, editRow(row(rows, 'clause_cited'), '4.2'));
    assert.equal(collectFacts(rows, TODAY, null).find((f) => f.key === 'clause_cited')?.quote, undefined);
  });
  it('a picked reason is the letter, a typed one is not, and the agreed type goes along', () => {
    let rows = initialRows(facts({ stated_reason: unclear('Bills missing', 'Late notice') }));
    rows = replace(rows, chooseCandidate(row(rows, 'stated_reason'), 'Late notice'));
    assert.deepEqual(collectFacts(rows, TODAY, 'DELAYED_INTIMATION').map((f) => [f.key, f.source]), [['stated_reason', 'insurer_letter'], ['denial_category', 'typed']]);
    rows = replace(rows, editRow(chooseCandidate(row(rows, 'stated_reason'), TYPED), 'My words'));
    assert.deepEqual(collectFacts(rows, TODAY, null).map((f) => f.source), ['typed']);
  });
});

describe('counting', () => {
  it('N of M counts rows that need action, not missing ones', () => {
    let rows = initialRows(facts({ policy_number: found('P'), claimed_amount: unclear('1', '2'), paid_amount: found('0') }));
    assert.equal(actionRows(rows).length, 3);
    assert.equal(confirmedCount(rows, TODAY), 0);
    rows = replace(rows, tickRow(row(rows, 'policy_number'), true));
    assert.equal(confirmedCount(rows, TODAY), 1);
  });
});


import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { letterErrorFor } from '../src/services/denialLetter';

describe('the mobile rules are the web rules', () => {
  // Everything from the first export on must be identical; only the three import lines and the header differ.
  const body = (path: string) => {
    const text = readFileSync(path, 'utf8').replace(/\r\n/g, '\n');
    return text.slice(text.indexOf('export type LetterFact')).replace(/"/g, "'");
  };
  it('confirmFacts.ts has not drifted from apps/web/app/lib/confirmFacts.ts', () => {
    const web = body(join(__dirname, '..', '..', 'web', 'app', 'lib', 'confirmFacts.ts'));
    const mobile = body(join(__dirname, '..', 'src', 'services', 'confirmFacts.ts'));
    assert.ok(web.length > 1000);
    assert.strictEqual(mobile, web);
  });
});

describe('a refused upload becomes a sentence the person can act on', () => {
  it('maps each status, and never shows the server text', () => {
    assert.strictEqual(letterErrorFor(0).kind, 'offline');
    assert.strictEqual(letterErrorFor(400).kind, 'empty');
    assert.strictEqual(letterErrorFor(401).kind, 'signed_out');
    assert.strictEqual(letterErrorFor(413).kind, 'too_large');
    assert.strictEqual(letterErrorFor(415).kind, 'type');
    assert.strictEqual(letterErrorFor(429).kind, 'busy');
    assert.strictEqual(letterErrorFor(503).kind, 'busy');
    assert.strictEqual(letterErrorFor(500).kind, 'other');
    assert.strictEqual(letterErrorFor(undefined).kind, 'other');
  });
});

describe('the mobile screens keep the letter safe', () => {
  const read = (...p: string[]) => readFileSync(join(__dirname, '..', 'src', ...p), 'utf8');
  const view = read('screens', 'BimaNyayScreen.tsx');
  const reader = read('screens', 'bimanyay', 'LetterReader.tsx');
  const upload = read('screens', 'camera', 'useScanUpload.ts');

  it('only applyLetterValues sets the form from a letter, and the reader cannot reach a form setter', () => {
    assert.match(view, /<LetterReader categoryLabels=\{categoryLabels\} onApply=\{applyLetterValues\} \/>/);
    assert.doesNotMatch(reader, /\bset(PolicyNumber|InsurerName|ClaimNumber|ReplyDate|ClaimedAmount|DeniedAmount|DenialReason|ClauseCited|DenialCategory|PaidAmount|ClauseText|FraudAlleged|Rejection)\b/);
    assert.match(reader, /onApply\(\{ \.\.\.collectPatch\(rows, today, categoryChoice\), \.\.\.accepted \}, \[\.\.\.collectFacts\(rows, today, categoryChoice\), \.\.\.facts\]\)/);
  });

  it('the claim number and letter date are sent only as the person left them', () => {
    assert.match(view, /claim_number: claimNumber\.trim\(\) \|\| undefined/);
    assert.match(view, /insurer_letter_date: replyDate\.trim\(\) \|\| undefined/);
  });

  it('the photo is deleted after the upload, and a capture-only photo is never uploaded as a case or faked', () => {
    assert.match(reader, /deleteAsync\(uri, \{ idempotent: true \}\)/);
    assert.match(reader, /await deletePhoto\(photo\.uri\)/);
    // capture-only returns before any case is created, and a missing camera never sends a stand-in image
    assert.ok(upload.indexOf('captureOnly') < upload.indexOf('performUpload(doc)'));
    assert.match(upload, /The camera is not available on this device\./);
  });

  it('tells a screen-reader user the check screen has opened, and every control has a label', () => {
    assert.match(reader, /AccessibilityInfo\.announceForAccessibility\(tr\('Check what we read from your letter'\)\)/);
    // every text box and switch carries an accessibilityLabel
    assert.strictEqual((reader.match(/<TextInput/g) || []).length, (reader.match(/accessibilityLabel=\{label\}/g) || []).length);
    for (const sw of reader.match(/<Switch[\s\S]*?\/>/g) || []) assert.match(sw, /accessibilityLabel=/);
  });

  it('the reader names no score or verdict', () => {
    assert.doesNotMatch(reader, /confidence|accuracy|score/i);
  });
});

// The reader is right about half the time when it names one reason (docs/evaluation/denial-letters.md), so with two
// or more possible sentences the person picks, and the suggested type follows the pick.
describe('picking the insurer’s reason', () => {
  const type = (category: string) => ({ state: 'suggested', category, candidates: [], unsupported_kind: null });
  const none = { state: 'none', category: null, candidates: [], unsupported_kind: null };
  const read = (options: { text: string; category_suggestion: unknown }[], reason: unknown = found('Stay was for tests.')) =>
    ({ facts: facts({ stated_reason: reason }), category_suggestion: type('INVESTIGATION_ONLY'), reason_options: options }) as unknown as DenialLetterRead;
  const two = read([
    { text: 'Stay was for tests.', category_suggestion: type('INVESTIGATION_ONLY') },
    { text: 'Room rent was above the limit.', category_suggestion: type('ROOM_RENT_CAPPING') },
    { text: 'The bills were not submitted.', category_suggestion: none },
  ]);

  it('with several sentences nothing is chosen for the person', () => {
    const reason = row(letterRows(two), 'stated_reason');
    assert.equal(reason.fact.state, 'unclear');
    assert.deepEqual(reason.fact.candidates, ['Stay was for tests.', 'Room rent was above the limit.', 'The bills were not submitted.']);
    assert.equal(reason.value, '');
    assert.equal(rowStatus(reason, TODAY), 'needs_action');
    assert.equal(letterCategory(two, letterRows(two)).kind, 'waiting');
  });
  it('the type follows the sentence that was picked', () => {
    const pick = (text: string) => replace(letterRows(two), chooseCandidate(row(letterRows(two), 'stated_reason'), text));
    assert.deepEqual(letterCategory(two, pick('Room rent was above the limit.')), { kind: 'suggested', category: 'ROOM_RENT_CAPPING' });
    assert.equal(letterCategory(two, pick('The bills were not submitted.')).kind, 'none');
    assert.equal(letterCategory(two, pick(TYPED)).kind, 'none');
    assert.equal(collectPatch(pick('Room rent was above the limit.'), TODAY, null).denialReason, 'Room rent was above the limit.');
  });
  it('one sentence is shown for a tick, even when the reader would not have named it', () => {
    const one = read([{ text: 'The bills were not submitted.', category_suggestion: none }], nf);
    const reason = row(letterRows(one), 'stated_reason');
    assert.equal(reason.fact.state, 'found');
    assert.equal(reason.fact.quote, 'The bills were not submitted.');
    assert.equal(reason.confirmed, false);
    assert.equal(letterCategory(one, letterRows(one)).kind, 'none');
  });
  it('an older server that sends no options works as before', () => {
    const old = { ...two, reason_options: undefined } as unknown as DenialLetterRead;
    assert.equal(row(letterRows(old), 'stated_reason').fact.state, 'found');
    assert.deepEqual(letterCategory(old, letterRows(old)), { kind: 'suggested', category: 'INVESTIGATION_ONLY' });
  });
  it('only picking another reason drops the agreed type, not ticking or typing', () => {
    const rows = letterRows(two);
    const reason = row(rows, 'stated_reason');
    const first = chooseCandidate(reason, 'Stay was for tests.');
    assert.equal(picksAnotherReason(rows, first), true);
    assert.equal(picksAnotherReason(replace(rows, first), chooseCandidate(first, 'Stay was for tests.')), false);
    const typed = chooseCandidate(reason, TYPED);
    assert.equal(picksAnotherReason(replace(rows, typed), editRow(typed, 'My words')), false);
    const single = letterRows(read([{ text: 'Stay was for tests.', category_suggestion: type('INVESTIGATION_ONLY') }]));
    assert.equal(picksAnotherReason(single, tickRow(row(single, 'stated_reason'), true)), false);
    assert.equal(picksAnotherReason(rows, editRow(row(rows, 'policy_number'), 'P-1')), false);
  });
  it('the other facts are untouched', () => {
    assert.equal(row(letterRows(two), 'policy_number').fact.state, 'not_found');
  });
});
