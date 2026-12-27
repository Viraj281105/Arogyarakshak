/** BimaNyay: denial analysis and grievance timeline types. Mirrors the FastAPI schemas in apps/api. */
import type { Explanation } from '../../services/explanation';
import type { LetterFactFields, OpenQuestion, RejectionFields } from '../../shared/api-client';

// --- BimaNyay ---
export interface BimaNyayAnalysisRequest extends Partial<RejectionFields>, Partial<LetterFactFields> {
  policy_number: string;
  insurer_name: string;
  policy_age_years: number;
  claimed_amount: number;
  denied_or_deducted_amount: number;
  denied_amount?: number;
  denial_category: string;
  denial_reason_raw: string;
  diagnosis: string;
  /** null: not known. The rules then ask for the fact instead of assuming it. */
  fraud_alleged?: boolean | null;
  policy_clause_cited?: boolean | null;
  /** The insurer's claim number (not the policy number), printed exactly as given. */
  claim_number?: string | null;
  /** Date on the insurer's letter, YYYY-MM-DD. */
  insurer_letter_date?: string | null;
}

export interface RegulatoryViolation {
  statute_or_circular: string;
  clause_reference: string;
  violation_summary: string;
  legal_remedy: string;
}

export type DisputeOutcome = 'GROUNDS_FOUND' | 'NEEDS_MORE_INFORMATION' | 'NO_GROUNDS_FOUND';

export interface BimaNyayAnalysisResponse {
  outcome: DisputeOutcome;
  /** The grounds found, or why none can be stated. */
  primary_dispute_grounds: string;
  /** Provisions a stated ground rests on; empty unless the outcome is GROUNDS_FOUND. */
  regulatory_violations: RegulatoryViolation[];
  information_needed: string[];
  /** What to ask the person next: only facts whose answer can change the result (ADR-060). */
  open_questions?: OpenQuestion[];
  questions_for_insurer: string[];
  /** What to attach to the appeal and who can supply it (suggestions, not legal requirements). */
  evidence_checklist?: { what: string; from_whom: string }[];
  level_1_gro_appeal: string;
  level_2_bimabharosa_text: string;
  level_3_ombudsman_grounds: string;
  /** ADR-011: whether the denial turns on clinical judgment. Never an outcome prediction. */
  clinical_review?: {
    requires_clinical_interpretation: boolean;
    reasons: string[];
    suggested_clinical_question: string | null;
    note: string;
  } | null;
}

export interface BimaNyayTimelineRequest {
  insurer_name: string;
  date_initiated: string;
  claim_number?: string | null;
  current_tier: string;
  /** Date on the insurer's rejection letter (YYYY-MM-DD); the Ombudsman's one year counts from it. */
  insurer_reply_date?: string | null;
  /** Language of the titles, instructions and explanations in the response. */
  language?: 'en' | 'hi' | 'mr';
}

export interface GrievanceTimelineEvent {
  tier: string;
  title: string;
  deadline_date: string;
  status: string;
  instructions: string;
  explanation?: Explanation | null;
}

export interface BimaNyayTimelineResponse {
  claim_number: string | null;
  insurer_name: string;
  date_initiated: string;
  current_tier: string;
  timeline_events: GrievanceTimelineEvent[];
}

/** The reply to the insurer's answer to a first appeal (POST /api/v1/bimanyay/follow-up). */
export interface FollowUpResult {
  outcome: DisputeOutcome;
  changes: string[];
  grounds_now: string;
  no_longer_relied_on: string[];
  information_needed: string[];
  questions_for_insurer: string[];
  letter: string;
}

/** Part payment (POST /api/v1/bimanyay/deductions/match): arithmetic on the person's own bill lines. */
export interface BillLine {
  description: string;
  amount: number;
}

export interface DeductionMatchRequest {
  deducted_amount: number;
  lines: BillLine[];
}

export interface DeductionResult {
  outcome: 'one_match' | 'several_matches' | 'no_match' | 'too_many';
  match_count: number;
  /** `line_indexes` point into the lines that were sent. */
  matches?: { line_indexes: number[]; descriptions: string[] }[];
  /** How many lines a set could hold in this search; under 4 for long bills. */
  searched_sets_up_to: number;
  possible_consumable_lines?: number[];
  possible_consumable_total: number;
}
