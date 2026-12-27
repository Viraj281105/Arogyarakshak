import { answersFromFields, rejectionFields, stillInForce, type LetterFactFields, type RejectionAnswers, type RejectionFields } from "../../../shared/api-client";

/** What the first analysis was sent with: the facts the first appeal rests on (task 5.5). */
export interface AnalyzedFacts extends RejectionFields, LetterFactFields {
  policy_number: string;
  insurer_name: string;
  policy_age_years: number;
  claimed_amount: number;
  denied_or_deducted_amount: number;
  denial_category: string;
  denial_reason_raw: string;
  diagnosis: string;
  fraud_alleged: boolean | null;
  policy_clause_cited: boolean | null;
  claim_number: string | null;
  insurer_letter_date: string | null;
}

export type ReplyKind = "REJECTED_AGAIN" | "NEW_REASON" | "PART_PAID" | "NO_REPLY";

/** What the person types about the insurer's newest letter. Strings, as on the form. */
export interface FollowUpEdits {
  replyKind: ReplyKind;
  replyDate: string;
  firstAppealDate: string;
  category: string;
  /** The answers only some types need; the ones the chosen type does not ask are not sent. */
  rejection: RejectionAnswers;
  reason: string;
  denied: string;
  /** "yes" | "no" | "unknown", as the main form's questions. */
  fraud: string;
  clause: string;
  claimNumber: string;
  letterDate: string;
}

const answer = (value: string): boolean | null => (value === "yes" ? true : value === "no" ? false : null);
const orNull = (value: string): string | null => (value.trim() ? value.trim() : null);

/** The request body: `earlier` is what the first appeal used, untouched; `now` is the newest facts with the edits applied. */
export function buildFollowUpBody(earlier: AnalyzedFacts, e: FollowUpEdits, current: AnalyzedFacts = earlier) {
  const typed = parseFloat(e.denied);
  const denied = Number.isFinite(typed) ? typed : current.denied_or_deducted_amount;
  return {
    earlier,
    now: {
      ...current,
      denial_category: e.category,
      denial_reason_raw: e.reason,
      denied_or_deducted_amount: denied,
      fraud_alleged: answer(e.fraud),
      policy_clause_cited: answer(e.clause),
      ...stillInForce(current, { denied, reason: e.reason, clauseCited: answer(e.clause) }),
      claim_number: orNull(e.claimNumber) ?? current.claim_number,
      insurer_letter_date: orNull(e.letterDate),
      ...rejectionFields(e.category, e.rejection),
    },
    reply_kind: e.replyKind,
    first_appeal_date: orNull(e.firstAppealDate),
    reply_date: orNull(e.replyDate),
  };
}

/** The edits a person starts from: everything as it was, so only what changed needs touching. */
export function initialEdits(f: AnalyzedFacts): FollowUpEdits {
  const q = (v: boolean | null) => (v === true ? "yes" : v === false ? "no" : "unknown");
  return {
    replyKind: "REJECTED_AGAIN",
    replyDate: "",
    firstAppealDate: "",
    category: f.denial_category,
    rejection: answersFromFields(f),
    reason: f.denial_reason_raw,
    denied: String(f.denied_or_deducted_amount),
    fraud: q(f.fraud_alleged),
    clause: q(f.policy_clause_cited),
    claimNumber: f.claim_number ?? "",
    letterDate: "",
  };
}
