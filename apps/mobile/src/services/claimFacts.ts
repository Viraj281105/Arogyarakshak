// The confirmed claim facts of a case (ADR-041). The rules are shared with the web in shared/api-client.
import { apiClient } from '../api/client';
import type { ApiError } from '../api';
import { claimFactPaths, rejectionQuestionOf, type ClaimFact, type ClaimFactInput, type ClaimFactList, type FactKey } from '../shared/api-client';
import { msg, tr } from '../translations/tr';
import { hospitalAnswerText } from './hospitalAnswers';
import { rejectionAnswerText } from './rejectionWords';

/** A case whose owner did not agree to keep details has none: that is an answer, not a failure. */
export const loadClaimFacts = (caseId: string): Promise<ClaimFact[]> =>
  apiClient.get<ClaimFactList>(claimFactPaths.list(caseId)).then(
    (body) => body.facts,
    (e: ApiError) => {
      if (e?.statusCode === 403) return [];
      throw e;
    },
  );

export const saveClaimFacts = (caseId: string, facts: ClaimFactInput[]): Promise<ClaimFact[]> =>
  apiClient.put<ClaimFactList>(claimFactPaths.list(caseId), { facts }).then((body) => body.facts);

/** Removes the fact and its earlier values. 404 counts as done. */
export const removeClaimFact = (caseId: string, key: FactKey): Promise<void> =>
  apiClient.delete<void>(claimFactPaths.one(caseId, key)).catch((e: ApiError) => {
    if (e?.statusCode !== 404) throw e;
  });

export const FACT_LABEL: Record<FactKey, string> = {
  insurer_name: msg('Insurer'),
  policy_number: msg('Policy number'),
  claim_number: msg('Claim number'),
  letter_date: msg("Date of the insurer's rejection letter"),
  claimed_amount: msg('Amount you claimed'),
  paid_amount: msg('Amount the insurer paid'),
  denied_amount: msg('Amount refused'),
  stated_reason: msg("The insurer's reason"),
  clause_cited: msg('Clause the insurer cites'),
  denial_category: msg('Type of denial'),
  diagnosis: msg('Diagnosis'),
  hospital_name: msg('Hospital'),
  sum_insured: msg('Sum insured'),
  policy_age_years: msg('Years the policy has been held'),
  hospital_city: msg('City of the hospital'),
  hospital_accreditation: msg('Type of hospital'),
  ward_type: msg('Ward'),
  waiting_period_kind: msg('Waiting period the letter means'),
  treatment_after_accident: msg('Treatment after an accident'),
  condition_declared: msg('Disease written on the form when the policy was bought'),
  missing_papers_from_hospital: msg('Missing papers are kept by the hospital'),
  policy_limit_kind: msg('Kind of limit in the policy'),
  policy_limit_value: msg('Limit in the policy (rupees for a sub-limit, percent for a co-payment)'),
  limit_is_only_reason: msg('The limit is the only reason for the deduction'),
  repayment_claim_sent: msg('Claim for repayment sent'),
  admission_date: msg('Admitted on'),
  discharge_date: msg('Discharged on'),
  policy_start: msg('Policy starts on'),
  policy_end: msg('Policy ends on'),
  complaint_sent_on: msg('Complaint sent to the insurer on'),
  home_state: msg('State you live in'),
};

const HOSPITAL_ANSWERS: ReadonlySet<FactKey> = new Set<FactKey>(['hospital_city', 'hospital_accreditation', 'ward_type']);
const AMOUNTS: ReadonlySet<FactKey> = new Set<FactKey>(['claimed_amount', 'paid_amount', 'denied_amount', 'sum_insured']);

/** How a saved value is shown; the types of denial come in the person's language from the form. */
export function factText(key: FactKey, value: string, categoryLabels: Record<string, string>): string {
  if (key === 'denial_category') return categoryLabels[value] ?? value;
  if (HOSPITAL_ANSWERS.has(key)) return hospitalAnswerText(value);
  if (rejectionQuestionOf(key)) return rejectionAnswerText(value);
  if (key === 'home_state') return tr(value);
  return AMOUNTS.has(key) ? `₹${Number(value).toLocaleString('en-IN')}` : value;
}
