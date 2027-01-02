import type { components } from '../shared/api-client';
import type { Translate } from '../translations/tr';
import {
  ASK, BECAUSE, CARRY, IN_WRITING, NEWER_THAN_APP, OUTCOME, QUESTIONS, SCHEME, STEP, WARNING, wordFor,
} from './schemeWords';

// The household check (ADR-068). The rules are on the server: the phone holds the answers while the screen is open, asks what
// the server says can still change a result, and shows what the server answers. Nothing here is stored.
export type HouseholdCheckResult = components['schemas']['HouseholdCheck'];
export type HouseholdAnswers = components['schemas']['HouseholdAnswers'];
export type SchemeAnswer = HouseholdCheckResult['schemes'][number];
export type QuestionKey = HouseholdCheckResult['open_questions'][number];
export type Source = components['schemas']['Citation'];

/** What the person said so far. An answer that is not here is not known, and is never sent as a "no". */
export type Household = Readonly<Partial<Record<QuestionKey, string>>>;

export const QUESTION_ORDER: readonly QuestionKey[] = [
  'location_state', 'has_maharashtra_ration_card', 'has_antyodaya_ration_card', 'in_maharashtra_special_group', 'has_member_aged_70_or_above', 'is_asha_or_anganwadi_family', 'on_pmjay_list',
];

/** The household with one answer changed; null means "I don't know". The kind of ration card goes when there is no such card. */
export function withAnswer(household: Household, key: QuestionKey, value: string | null): Household {
  const next: Partial<Record<QuestionKey, string>> = { ...household };
  delete next[key];
  if (key === 'has_maharashtra_ration_card' && value !== 'yes') delete next.has_antyodaya_ration_card;
  if (value !== null) next[key] = value;
  return next;
}

/** The answer to one question as the person reads it. */
export function answerWords(household: Household, key: QuestionKey, tr: Translate): string {
  const value = household[key];
  if (value === undefined) return tr('Not known');
  if (key === 'location_state') return tr(value);
  return value === 'yes' ? tr('Yes') : tr('No');
}

/** The request body: a fact the person does not know is left out. */
export const checkBody = (household: Household): HouseholdAnswers =>
  Object.fromEntries(
    QUESTION_ORDER.filter((key) => household[key] !== undefined).map((key) => [key, key === 'location_state' ? household[key] : household[key] === 'yes']),
  );

/** The one question to show, or null. Before the first check the first unanswered one is asked. A question that this version
 *  of the app has no words for is passed over. */
export function nextQuestion(open: readonly QuestionKey[] | undefined, household: Household, skipped: readonly QuestionKey[]): QuestionKey | null {
  return (open ?? QUESTION_ORDER).find((key) => QUESTION_ORDER.includes(key) && household[key] === undefined && !skipped.includes(key)) ?? null;
}

/** Publisher and address, not only the title: several official pages have the same title. A long order also names its page. */
export const sourceName = ({ publisher, url, pages }: Source, tr: Translate): string =>
  `${publisher.split(',')[0]} (${url.split('/')[2] ?? url})${pages ? `, ${tr('page {pages}', { pages })}` : ''}`;

/** One document can be named twice, for different pages. */
export const sourceKey = ({ url, pages }: Source): string => `${url} ${pages ?? ''}`;

/** The page to show or send to the help desk, as text. It has no place for a name or a number of any card on purpose. */
export function deskText(household: Household, check: HouseholdCheckResult, date: string, tr: Translate): string {
  const say = (words: Readonly<Record<string, string>>, key: string) => tr(wordFor(words, key) ?? NEWER_THAN_APP);
  const list = (items: string[], mark: (i: number) => string = () => '- ') => items.map((item, i) => mark(i) + item).join('\n');
  const parts = [
    `${tr('Health scheme check: for the hospital help desk')}\n${tr('Date:')} ${date}`,
    `${tr('What the check found')}\n${list(check.schemes.map((s) => [
      `${wordFor(SCHEME, s.key) ? say(SCHEME, s.key) : s.scheme_name}: ${tr(wordFor(OUTCOME, s.outcome)?.label ?? NEWER_THAN_APP)}`,
      say(BECAUSE, s.because),
      ...(s.warning ? [say(WARNING, s.warning)] : []),
      ...(s.step ? [[say(STEP, s.step), s.step_link?.url].filter(Boolean).join(' ')] : []),
      `${tr('Source:')} ${s.sources.map((source) => `${source.url}${source.pages ? ` (${tr('page {pages}', { pages: source.pages })})` : ''}${source.page_warning ? ` (${tr('May be out of date')})` : ''}`).join(' , ')}`,
    ].join('\n  ')))}`,
    `${tr('What the family answered')}\n${list(QUESTION_ORDER.map((key) => `${tr(QUESTIONS[key].short)}: ${answerWords(household, key, tr)}`))}`,
    ...(check.carry.length > 0 ? [`${tr('What to carry')}\n${list(check.carry.map((c) => tr(wordFor(CARRY, c.key)?.what ?? NEWER_THAN_APP)))}`] : []),
    `${tr('Our questions')}\n${list(check.ask_at_desk.map((key) => say(ASK, key)), (i) => `${i + 1}. `)}`,
    `${tr('If you refuse, please write down')}\n${list(check.if_refused.ask_in_writing.map((key) => say(IN_WRITING, key)))}`,
    tr("This is not an official decision. It uses the family's own answers, which nobody has checked, and official sources, the oldest of them read on {date}.", { date: check.rules_read_on }),
  ];
  return parts.join('\n\n');
}
