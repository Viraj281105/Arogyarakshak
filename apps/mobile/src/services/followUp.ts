import type { BimaNyayAnalysisRequest } from '../api/types';
import { answersFromFields, rejectionFields, rupees, stillInForce, type RejectionAnswers } from '../shared/api-client';

export type { FollowUpResult } from '../api/types';

/** The reply to the insurer's answer to a first appeal (week plan 5.5; same request as the web app). */
export type ReplyKind = 'REJECTED_AGAIN' | 'NEW_REASON' | 'PART_PAID' | 'NO_REPLY';

/** What the person types about the insurer's newest letter. Strings, as on the form. */
export interface FollowUpEdits {
  replyKind: ReplyKind;
  /** The type of rejection, and the answers only some types need. */
  category: string;
  rejection: RejectionAnswers;
  reason: string;
  denied: string;
  /** 'yes' | 'no' | 'unknown' */
  fraud: string;
  clause: string;
  firstAppealDate: string;
  replyDate: string;
}

const answer = (v: string): boolean | null => (v === 'yes' ? true : v === 'no' ? false : null);
const orNull = (v: string): string | null => (v.trim() ? v.trim() : null);
const ISO_DAY = /^\d{4}-\d{2}-\d{2}$/;
const q = (v: boolean | null | undefined) => (v === true ? 'yes' : v === false ? 'no' : 'unknown');

/** The edits a person starts from: everything as it was, so only what changed needs touching. */
export function initialEdits(f: BimaNyayAnalysisRequest): FollowUpEdits {
  return {
    replyKind: 'REJECTED_AGAIN',
    category: f.denial_category,
    rejection: answersFromFields(f),
    reason: f.denial_reason_raw,
    denied: String(f.denied_or_deducted_amount),
    fraud: q(f.fraud_alleged),
    clause: q(f.policy_clause_cited),
    firstAppealDate: '',
    replyDate: '',
  };
}

export type FollowUpProblem = 'DATE_INVALID' | 'AMOUNT_INVALID' | 'REASON_REQUIRED';

/** Null when the edits can be sent. A "no reply" follow-up needs only the optional dates. */
export function followUpProblem(e: FollowUpEdits): FollowUpProblem | null {
  for (const d of [e.firstAppealDate, e.replyDate]) {
    if (d.trim() && !ISO_DAY.test(d.trim())) return 'DATE_INVALID';
  }
  if (e.replyKind === 'NO_REPLY') return null;
  if (!e.reason.trim()) return 'REASON_REQUIRED';
  if (rupees(e.denied) === null) return 'AMOUNT_INVALID';
  return null;
}

/** The request body: `earlier` is what the first appeal used, untouched; `now` is the newest facts with the edits applied. */
export function buildFollowUpBody(earlier: BimaNyayAnalysisRequest, e: FollowUpEdits, current: BimaNyayAnalysisRequest = earlier) {
  const same = e.replyKind === 'NO_REPLY';
  const typed = rupees(e.denied);
  const denied = typed ?? current.denied_or_deducted_amount;
  return {
    earlier,
    now: same
      ? earlier
      : {
          ...current,
          denial_category: e.category,
          ...rejectionFields(e.category, e.rejection),
          denial_reason_raw: e.reason.trim(),
          denied_or_deducted_amount: denied,
          fraud_alleged: answer(e.fraud),
          policy_clause_cited: answer(e.clause),
          ...stillInForce(current, { denied, reason: e.reason, clauseCited: answer(e.clause) }),
        },
    reply_kind: e.replyKind,
    first_appeal_date: orNull(e.firstAppealDate),
    reply_date: same ? null : orNull(e.replyDate),
  };
}
