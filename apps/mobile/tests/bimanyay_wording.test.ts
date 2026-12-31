import { describe, it } from 'node:test';
import assert from 'node:assert';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { translations } from '../src/translations';
import { rejectionTypeNames } from '../src/services/rejectionWords';
import { REJECTION_TYPES } from '../src/shared/api-client';

// A denial result is one of three outcomes. It carries no score and no finding of wrongdoing (ADR-033).
describe('mobile BimaNyay shows an outcome, what is missing and what to ask', () => {
  const screen = readFileSync(join(__dirname, '..', 'src', 'screens', 'BimaNyayScreen.tsx'), 'utf8');

  it('the claim number and the deadline start date are asked, never substituted', () => {
    assert.doesNotMatch(screen, /claim_number: policyNumber/);
    assert.doesNotMatch(screen, /date_initiated: today/);
    assert.match(screen, /claim_number: claimNumber\.trim\(\) \|\| undefined/);
    assert.match(screen, /date_initiated: startDate\.trim\(\)/);
  });

  it('renders no score or wrongful flag', () => {
    assert.doesNotMatch(screen, /reversal|wrongful|\/ 100|heuristic/i);
  });

  it('renders the three outcomes, missing facts, questions and the review limit', () => {
    for (const label of ['Grounds to contest found', 'More information needed', 'Not covered by these rules',
      'What would change the answer', 'Ask the insurer in writing', 'have not been reviewed by an insurance lawyer'])
      assert.ok(screen.includes(label), label);
    assert.match(screen, /result\.information_needed/);
    assert.match(screen, /result\.questions_for_insurer/);
  });

  it('asks the two facts the rules need and sends unknown as null', () => {
    assert.match(screen, /fraud_alleged: answer\(fraudAlleged\)/);
    assert.match(screen, /\.\.\.letterFacts\(\{ paidAmount, clauseText, clauseCited \}\)/);
  });
});

describe('mobile BimaNyay and what the letter says (ADR-059)', () => {
  const read = (...p: string[]) => readFileSync(join(__dirname, '..', 'src', 'screens', ...p), 'utf8');
  it('the check screen shows the proposed answers and hands over only the accepted ones', () => {
    const check = read('bimanyay', 'LetterReader.tsx');
    assert.match(check, /isReady\(rows, today\) && waitingAnswers === 0/);
    assert.match(check, /acceptedAnswers\(answers, categoryChoice\)/);
    assert.match(read('BimaNyayScreen.tsx'), /fillAnswers\(now, patch\.answers\)/);
    assert.match(read('BimaNyayScreen.tsx'), /outdatedByLetter\(\{ denialReason, deniedAmount \}, patch\)/);
    assert.match(read('BimaNyayScreen.tsx'), /void keep\(facts, outdatedFacts\(saved, outdated\)\);/);
  });
  it('an amount with commas is read whole, and one that is not a number is not sent', () => {
    const screen = read('BimaNyayScreen.tsx');
    assert.doesNotMatch(screen, /parseFloat\((claimed|denied|paid)Amount/);
    assert.match(screen, /AMOUNT_NOT_A_NUMBER/);
  });
});

describe('mobile BimaNyay portal link', () => {
  it('the second tier opens the official Bima Bharosa portal', () => {
    const screen = readFileSync(join(__dirname, '..', 'src', 'screens', 'BimaNyayScreen.tsx'), 'utf8');
    assert.match(screen, /BIMA_BHAROSA_URL = 'https:\/\/bimabharosa\.irdai\.gov\.in\/'/);
    assert.match(screen, /activeTab === 'bimabharosa' && \([\s\S]{0,300}Linking\.openURL\(BIMA_BHAROSA_URL\)/);
  });
});

describe('mobile BillNyay says which reference rates it used', () => {
  it('the audit card names the date and whose rates, and that private charges are not capped', () => {
    const card = readFileSync(join(__dirname, '..', 'src', 'screens', 'billnyay', 'AuditResultsCard.tsx'), 'utf8');
    assert.match(card, /tr\('Compared with CGHS rates effective 13 October 2025\.[^']*do not cap what a private hospital may charge\.'\)/);
  });
});

describe('mobile DawaCheck says which ceiling prices it used', () => {
  const views = { 'screens/DawaCheckScreen.tsx': '{price.ceiling}', 'screens/dawacheck/BillAnswer.tsx': '<Compared', 'components/CaseMedicinesCard.tsx': '{price.ceiling' };
  for (const [view, prices] of Object.entries(views)) {
    it(`${view}: shows the dates of the list, and the warning before the prices`, () => {
      const source = readFileSync(join(__dirname, '..', 'src', view), 'utf8');
      assert.match(source, /priceListNote\(\w+, tr, `\$\{language\}-IN-u-nu-latn`\)/);
      const warning = source.indexOf('{outdatedNote(tr)}');
      assert.ok(warning > 0 && warning < source.indexOf(prices), 'the warning stands under the prices');
    });
  }

  it('has no date of a price list typed into its sentences, so a new list needs no new app', () => {
    for (const file of ['strings.ts', 'ui.ts']) {
      const words = readFileSync(join(__dirname, '..', 'src', 'translations', file), 'utf8');
      assert.doesNotMatch(words, /1 (April|अप्रैल|एप्रिल) 20\d\d/, file);
    }
  });

  it('passes on what the server assumed, and says when a name was only matched by its spelling', () => {
    const screen = readFileSync(join(__dirname, '..', 'src', 'screens', 'DawaCheckScreen.tsx'), 'utf8');
    assert.match(screen, /result\.assumption_note && <Notice>/);
    assert.match(screen, /result\.match_method === 'fuzzy_phonetic' && \(?\s*<Notice>/);
  });

  it('claims neither a generic dispensing duty nor bioequivalence', () => {
    const m = translations.en.modules.dawacheck;
    assert.doesNotMatch(`${m.desc} ${m.statutoryNoticeBody}`, /bioequivalent|required to dispense|punishable/i);
  });
});

// A rejection the rules do not cover must be selectable, or the user is pushed to pick a wrong one.
describe('mobile BimaNyay accepts a rejection type that is not listed', () => {
  const form = readFileSync(join(__dirname, '..', ...'src/screens/BimaNyayScreen.tsx'.split('/')), 'utf8');
  const reader = readFileSync(join(__dirname, '..', ...'src/screens/bimanyay/LetterReader.tsx'.split('/')), 'utf8');

  it('offers "Another reason" as OTHER', () => {
    assert.match(form, /rejectionTypeNames\(m\)/);
    assert.equal(rejectionTypeNames(translations.en.modules.bimanyay).OTHER, 'Another reason (not listed)');
  });

  it('never tells the user to pick the closest type instead', () => {
    assert.doesNotMatch(reader, /closest type/);
    assert.ok(reader.includes('Another reason (not listed)'));
  });
});

describe('mobile BimaNyay asks what the rules for a rejection type need', () => {
  const read = (...p: string[]) => readFileSync(join(__dirname, '..', 'src', 'screens', ...p), 'utf8');

  it('names every type with rules, each differently', () => {
    const names = rejectionTypeNames(translations.en.modules.bimanyay);
    assert.deepStrictEqual(Object.keys(names).sort(), [...REJECTION_TYPES, 'OTHER'].sort());
    assert.equal(new Set(Object.values(names)).size, Object.keys(names).length);
  });

  it('both forms show the questions, and the answers are sent and kept', () => {
    const form = read('BimaNyayScreen.tsx');
    assert.match(form, /<RejectionQuestions [^>]*type=\{denialCategory\}/);
    assert.match(read('bimanyay', 'DisputePath.tsx'), /<RejectionQuestions [^>]*type=\{form\.category\}/);
    assert.match(form, /\.\.\.rejectionFields\(denialCategory, rejection\)/);
    assert.match(form, /answerChanges\(saved, denialCategory, rejection\)/);
  });
});

// The type of rejection decides which rule runs, so the person picks it; nothing is picked for them.
describe('mobile BimaNyay does not preselect a rejection type', () => {
  const screen = readFileSync(join(__dirname, '..', 'src', 'screens', 'BimaNyayScreen.tsx'), 'utf8');

  it('starts empty, and neither sends nor queues a check until one is chosen', () => {
    assert.match(screen, /\[denialCategory, setDenialCategory\] = useState\(''\)/);
    const handler = screen.slice(screen.indexOf('const runCheck'), screen.indexOf('const analysisPayload'));
    assert.match(handler, /if \(!denialCategory\) \{[^}]*Choose the type of rejection[^}]*return;/);
  });
  // Left empty they reached the letter as "for the treatment of ." and an unknown policy age was sent as 0 years.
  it('names the other details the web asks for too, before anything is sent or queued', () => {
    const handler = screen.slice(screen.indexOf('const runCheck'), screen.indexOf('const analysisPayload'));
    for (const field of ['policyNumber', 'insurerName', 'policyAge', 'claimedAmount', 'deniedAmount', 'denialReason', 'diagnosis']) {
      assert.match(handler, new RegExp(`\\[m\\.${field}, ${field}\\]`), field);
    }
    assert.match(handler, /if \(empty\.length > 0\) \{[^}]*Still empty: \{names\}[\s\S]*?return;/);
  });
});

describe('BimaNyay asks one missing fact at a time (ADR-060)', () => {
  const form = readFileSync(join(__dirname, '..', 'src', 'screens', 'BimaNyayScreen.tsx'), 'utf8');
  const panel = readFileSync(join(__dirname, '..', 'src', 'screens', 'bimanyay', 'NextQuestion.tsx'), 'utf8');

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
