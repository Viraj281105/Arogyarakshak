import { describe, it } from 'node:test';
import assert from 'node:assert';
import { translations } from '../app/translations';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { viewSource } from './viewSource';
import { rejectionTypeNames } from '../app/lib/rejectionWords';
import { REJECTION_TYPES } from '../app/shared/api-client';

// A denial result is one of three outcomes. It carries no score and no finding of wrongdoing (ADR-033).
describe('BimaNyay shows an outcome, what is missing and what to ask', () => {
  const summary = readFileSync(join(process.cwd(), 'app', 'components', 'modules', 'bimanyay', 'DisputeSummary.tsx'), 'utf-8');
  const view = viewSource('BimaNyayView');

  it('no score, percentage or wrongful flag is rendered', () => {
    assert.doesNotMatch(summary, /reversal|wrongful|\/ 100|score/i);
  });

  it('all three outcomes, the missing facts and the questions are rendered, with the review limit', () => {
    for (const label of ['Grounds to contest found', 'More information needed', 'Not covered by these rules',
      'What would change the answer', 'Ask the insurer in writing', 'have not been reviewed by an insurance lawyer'])
      assert.ok(summary.includes(label), label);
    assert.match(summary, /information_needed/);
    assert.match(summary, /questions_for_insurer/);
  });

  it('the form asks the two facts the rules need and sends unknown as null', () => {
    assert.match(view, /fraud_alleged: answer\(fraudAlleged\)/);
    assert.match(view, /\.\.\.letterFacts\(\{ paidAmount, clauseText, clauseCited \}\)/);
    assert.match(view, /const answer = \(value: string\) => \(value === "yes" \? true : value === "no" \? false : null\)/);
  });

  it('the check screen shows the proposed answers and hands over only the accepted ones', () => {
    const check = readFileSync(join(process.cwd(), 'app', 'components', 'modules', 'bimanyay', 'ConfirmFacts.tsx'), 'utf-8');
    assert.match(check, /isReady\(rows, today\) && waiting === 0/);
    assert.match(check, /acceptedAnswers\(answers, categoryChoice\)/);
    assert.match(view, /fillAnswers\(now, patch\.answers\)/);
    assert.match(view, /outdatedByLetter\(\{ denialReason, deniedAmount \}, patch\)/);
    assert.match(view, /void keep\(facts, outdatedFacts\(saved, outdated\)\);/);
    assert.equal(view.split('patch.answers').length, 2);
  });

  it('the claim number and the deadline start date are asked, never substituted', () => {
    assert.doesNotMatch(view, /claim_number: policyNumber/);
    assert.doesNotMatch(view, /date_initiated: today/);
    assert.match(view, /claim_number: claimNumber\.trim\(\) \|\| null/);
    assert.match(view, /date_initiated: startDate/);
    assert.match(view, /if \(!startDate\) \{/);
    assert.ok(/Counted from the date you entered/.test(view));
  });
});

describe('BillNyay says which reference rates it used', () => {
  it('the audit result names the date and whose rates, and that private charges are not capped', () => {
    const results = readFileSync(join(process.cwd(), 'app', 'components', 'modules', 'billnyay', 'AuditResults.tsx'), 'utf-8');
    assert.match(results, /<p className="bn-fine">\{tr\("Compared with CGHS rates effective 13 October 2025\.[^"]*do not cap what a private hospital may charge\."\)\}<\/p>/);
  });
});

describe('DawaCheck says which ceiling prices it used', () => {
  const views = ['modules/DawaCheckView.tsx', 'modules/dawacheck/BillCheckResult.tsx', 'clinical/CaseMedicineTrustPanel.tsx'];
  for (const view of views) {
    it(`${view}: shows the dates of the list, and the warning before the prices`, () => {
      const source = readFileSync(join(process.cwd(), 'app', 'components', view), 'utf-8');
      assert.match(source, /priceListNote\(\w+, tr, LOCALE\[\w+\]\)/);
      const warning = source.indexOf('{outdatedNote(tr)}');
      assert.ok(warning > 0 && warning < Math.max(source.indexOf('<PriceBar'), source.indexOf('<table')), 'the warning stands under the prices');
    });
  }
});

// A rejection the rules do not cover must be selectable, or the user is pushed to pick a wrong one.
describe('web BimaNyay accepts a rejection type that is not listed', () => {
  const form = readFileSync(join(__dirname, '..', ...'app/components/modules/BimaNyayView.tsx'.split('/')), 'utf8');
  const reader = readFileSync(join(__dirname, '..', ...'app/components/modules/bimanyay/ConfirmFacts.tsx'.split('/')), 'utf8');

  it('offers "Another reason" as OTHER', () => {
    assert.match(form, /rejectionTypeNames\(t, tr\)/);
    assert.equal(rejectionTypeNames(translations.en.modules.bimanyay, (s) => s).OTHER, 'Another reason (not listed)');
  });

  it('never tells the user to pick the closest type instead', () => {
    assert.doesNotMatch(reader, /closest type/);
    assert.ok(reader.includes('Another reason (not listed)'));
  });
});

// The type of rejection decides which rule runs, so the person picks it; nothing is picked for them.
describe('web BimaNyay does not preselect a rejection type', () => {
  const read = (...p: string[]) => readFileSync(join(__dirname, '..', 'app', 'components', 'modules', ...p), 'utf8');
  const form = read('BimaNyayView.tsx');

  it('starts empty and will not check until one is chosen', () => {
    assert.match(form, /\[denialCategory, setDenialCategory\] = useState\(""\)/);
    assert.ok(form.includes('Choose the type of rejection'));
    assert.match(form, /bimaNyayFormComplete =[^;]*denialCategory !== ""/);
  });

  it('the follow-up form can show every type the first form offers', () => {
    for (const src of [form, read('bimanyay', 'DisputePath.tsx')]) assert.match(src, /<RejectionTypeOptions \/>/);
  });

  it('every type with rules has a name, and both forms ask the questions its rules need', () => {
    const names = rejectionTypeNames(translations.en.modules.bimanyay, (s) => s);
    assert.deepStrictEqual(Object.keys(names).sort(), [...REJECTION_TYPES, 'OTHER'].sort());
    assert.equal(new Set(Object.values(names)).size, Object.keys(names).length);
    assert.match(form, /<RejectionQuestions [^>]*type=\{denialCategory\}/);
    assert.match(read('bimanyay', 'DisputePath.tsx'), /<RejectionQuestions [^>]*type=\{form\.category\}/);
    assert.match(form, /\.\.\.rejectionFields\(denialCategory, rejection\)/);
    assert.match(form, /answerChanges\(saved, denialCategory, rejection\)/);
  });
});

describe('BimaNyay asks one missing fact at a time (ADR-060)', () => {
  const form = viewSource('BimaNyayView');
  const panel = readFileSync(join(process.cwd(), 'app', 'components', 'modules', 'bimanyay', 'NextQuestion.tsx'), 'utf-8');

  it('shows one question, and an answer fills the form and checks again', () => {
    assert.match(panel, /currentQuestion\(result\.open_questions, asked\);/);
    assert.doesNotMatch(panel, /open_questions[^;]*\.map\(/);
    assert.match(form, /const now = answerForm\(typedNow, key, value\);/);
    for (const field of ['DenialCategory', 'ReplyDate', 'FraudAlleged', 'ClauseCited', 'Rejection']) assert.match(form, new RegExp(`set${field}\\(now\\.`), field);
    assert.match(form, /void runCheck\(now, key\);/);
  });

  it('"not sure" is always possible, and more information needed never ends without a next step', () => {
    assert.match(panel, /I am not sure/);
    assert.match(panel, /!question && result\.outcome !== .NEEDS_MORE_INFORMATION. && steps === 0\) return null/);
    assert.match(panel, /result\.information_needed\[0\]/);
  });

  it('does not say "nothing can change this" while a skipped fact still could, nor ask on after a failed check', () => {
    assert.match(panel, /const unsure = stillUnsure\(result\.open_questions, asked\);/);
    assert.match(panel, /unsure \? [^\n]*could still change this result[^\n]* : [^\n]*No other answer here can change this result/);
    assert.match(panel, /const question = error \? null : currentQuestion/);
    assert.match(panel, /\{!question && !error && \(/);
  });

  it('never tells the person which answer helps', () => {
    assert.doesNotMatch(panel, /strengthen|better chance|would help you|gives you a ground/i);
  });
});
