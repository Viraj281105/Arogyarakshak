import {
  answersFromFields, followUpGap, rejectionFields, rupees, stillInForce,
  type AppealFacts, type components, type FollowUpBase, type RejectionAnswers,
} from '../shared/api-client';
import { isRealDay } from './actions';

/**
 * After the first complaint (ADR-076). Everything up to the hearing notes is the web app's
 * apps/web/app/components/modules/bimanyay/dispute.ts; tests/web_twins.test.ts fails if the two drift apart.
 */
type Schemas = components['schemas'];
export type DisputePlan = Schemas['DisputePlan'];
export type Question = NonNullable<DisputePlan['questions']>[number];
export type Answer = NonNullable<Schemas['DisputeInput']['answer']>;

/** What the person says after the first complaint, as the fields hold it (ADR-076). "" is not answered yet. Nothing of it is saved. */
export interface DisputeForm {
  sentOn: string;
  answer: Answer;
  answerOn: string;
  reason: '' | 'same' | 'new';
  reasonText: string;
  category: string;
  /** The answers only some types need; the ones the chosen type does not ask are not sent. */
  rejection: RejectionAnswers;
  letterDate: string;
  /** "yes" | "no" | "unknown", as the main form's questions. */
  fraud: string;
  fraudFirst: string;
  clause: string;
  denied: string;
  /** One paper on each line, as the insurer names them. */
  papers: string;
  wantedBy: string;
  held: string[];
  court: string;
  repayment: string;
  state: string;
}

const yesNo = (value: string): boolean | null => (value === 'yes' ? true : value === 'no' ? false : null);
const orNull = (value: string): string | null => value.trim() || null;
const answered = (v: boolean | null) => (v === true ? 'yes' : v === false ? 'no' : 'unknown');
/** Whether the insurer decided again: only then can its reason or its amount have changed. */
export const decided = (answer: Answer) => answer === 'REFUSED' || answer === 'PART_PAID';

export function startForm(earlier: AppealFacts, current: AppealFacts, sentOn: string): DisputeForm {
  return {
    sentOn,
    answer: 'NOTHING_YET',
    answerOn: '',
    reason: '',
    reasonText: current.denial_reason_raw === earlier.denial_reason_raw ? '' : current.denial_reason_raw,
    category: current.denial_category,
    rejection: answersFromFields(current),
    letterDate: '',
    fraud: answered(current.fraud_alleged),
    fraudFirst: 'unknown',
    clause: answered(current.policy_clause_cited),
    denied: String(current.denied_or_deducted_amount),
    papers: '',
    wantedBy: '',
    held: [],
    court: '',
    repayment: '',
    state: '',
  };
}

export function paperNames(text: string): string[] {
  return [...new Set(text.split('\n').map((line) => line.replace(/\s+/g, ' ').trim()).filter(Boolean))];
}

function newest(current: AppealFacts, f: DisputeForm): AppealFacts {
  const denied = rupees(f.denied) ?? current.denied_or_deducted_amount;
  const letter = { denied_or_deducted_amount: denied, insurer_letter_date: orNull(f.letterDate) };
  if (f.reason !== 'new') {
    return { ...current, ...letter, ...stillInForce(current, { denied, reason: current.denial_reason_raw, clauseCited: current.policy_clause_cited }) };
  }
  const clauseCited = yesNo(f.clause);
  return {
    ...current,
    ...letter,
    denial_category: f.category,
    denial_reason_raw: f.reasonText.trim(),
    fraud_alleged: yesNo(f.fraud),
    policy_clause_cited: clauseCited,
    ...stillInForce(current, { denied, reason: f.reasonText, clauseCited }),
    ...rejectionFields(f.category, f.rejection),
  };
}

const asksFirstFraud = (base: FollowUpBase, f: DisputeForm) => base.fromSaved && decided(f.answer) && f.reason === 'new' && f.fraud === 'yes';

/** The request body. A fact that belongs to another answer is left out, also when its field was filled in before. */
export function disputeBody(base: FollowUpBase, f: DisputeForm) {
  const repaid = (facts: AppealFacts): AppealFacts =>
    facts.denial_category === 'CASHLESS_REFUSED' && f.repayment ? { ...facts, repayment_claim_sent: f.repayment === 'yes' } : facts;
  // Until a complaint is sent there is no older letter to compare with: it is written from the newest facts.
  const first = f.sentOn ? base.earlier : base.current;
  const earlier = repaid(asksFirstFraud(base, f) && f.fraudFirst !== 'unknown' ? { ...first, fraud_alleged: f.fraudFirst === 'yes' } : first);
  const asked = f.answer === 'ASKED_FOR_PAPERS';
  return {
    earlier,
    now: decided(f.answer) ? repaid(newest(base.current, f)) : earlier,
    complaint_sent_on: orNull(f.sentOn),
    answer: f.answer,
    answer_on: f.answer === 'NOTHING_YET' ? null : orNull(f.answerOn),
    new_reason: decided(f.answer) && f.reason ? f.reason === 'new' : null,
    papers_asked_for: asked ? paperNames(f.papers) : [],
    papers_wanted_by: asked ? orNull(f.wantedBy) : null,
    papers_held: f.held,
    court_case: yesNo(f.court),
    state: orNull(f.state),
  };
}

export type DisputeGap = 'SENT' | 'SENT_LATER' | 'ANSWERED' | 'ANSWER_LATER' | 'ANSWER_TOO_EARLY' | 'AMOUNT' | 'REASON' | 'FIRST_FRAUD';

/** What the person still has to say, or what does not fit, before the plan can be asked for. Dates are YYYY-MM-DD. */
export function disputeGap(base: FollowUpBase, f: DisputeForm, today: string): DisputeGap | null {
  if (f.sentOn > today) return 'SENT_LATER';
  if (f.answer === 'NOTHING_YET') return null;
  if (!f.sentOn) return 'SENT';
  if (!f.answerOn) return 'ANSWERED';
  if (f.answerOn > today) return 'ANSWER_LATER';
  if (f.answerOn < f.sentOn) return 'ANSWER_TOO_EARLY';
  if (!decided(f.answer)) return null;
  if (f.denied.trim() && rupees(f.denied) === null) return 'AMOUNT';
  if (f.reason !== 'new') return null;
  if (!f.reasonText.trim()) return 'REASON';
  return followUpGap({ ...base, needsFirstDate: false }, f.fraud, f.fraudFirst) ? 'FIRST_FRAUD' : null;
}

/** The same answers, whatever papers are ticked. */
export const sameAnswers = (a: DisputeForm, b: DisputeForm): boolean =>
  (Object.keys(a) as (keyof DisputeForm)[]).every((key) => key === "held" || a[key] === b[key]);

/** The hearing notes as plain text, for the phone's share sheet. */
export const hearingText = (notes: NonNullable<DisputePlan['hearing']>): string =>
  [notes.title, notes.about, ...notes.sections.map((s) => [s.heading, ...s.lines].join('\n')), notes.footer].join('\n\n');

/** On the phone dates are typed, so one can be no date at all. Only the fields that the answer shows are looked at. */
export function phoneGap(base: FollowUpBase, f: DisputeForm, today: string): DisputeGap | 'DATE' | null {
  const typed = [f.sentOn, f.answer !== 'NOTHING_YET' && f.answerOn, decided(f.answer) && f.letterDate, f.answer === 'ASKED_FOR_PAPERS' && f.wantedBy];
  return typed.some((day) => day && !isRealDay(day)) ? 'DATE' : disputeGap(base, f, today);
}

export type DisputeBody = ReturnType<typeof disputeBody>;
