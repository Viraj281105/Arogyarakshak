import type { ClinicalStatement } from "../../../lib/clinical";
import type { Explanation } from "../../../lib/explanation";
import type { OpenQuestion } from "../../../shared/api-client";

// ADR-011: whether the denial turns on clinical judgment. Never an outcome prediction.
export interface ClinicalReviewTrigger {
  requires_clinical_interpretation: boolean;
  reasons: string[];
  suggested_clinical_question: string | null;
  note: string;
}

export interface ClinicalStatementsResponse {
  human_clinical_statement_attached: boolean;
  statements: ClinicalStatement[];
  annex_text: string;
}

// --- API Response Types (matching backend Pydantic schemas) ---
export interface RegulatoryViolation {
  statute_or_circular: string;
  clause_reference: string;
  violation_summary: string;
  legal_remedy: string;
}

export type DisputeOutcome = "GROUNDS_FOUND" | "NEEDS_MORE_INFORMATION" | "NO_GROUNDS_FOUND";

export interface FollowUpResult {
  outcome: DisputeOutcome;
  changes: string[];
  grounds_now: string;
  no_longer_relied_on: string[];
  information_needed: string[];
  questions_for_insurer: string[];
  letter: string;
}

export interface DisputeAuditResult {
  outcome: DisputeOutcome;
  /** The grounds found, or why none can be stated. */
  primary_dispute_grounds: string;
  /** Provisions a stated ground rests on; empty unless the outcome is GROUNDS_FOUND. */
  regulatory_violations: RegulatoryViolation[];
  information_needed: string[];
  /** What to ask the person next: only facts whose answer can change the result (ADR-060). */
  open_questions?: OpenQuestion[];
  questions_for_insurer: string[];
  level_1_gro_appeal: string;
  level_2_bimabharosa_text: string;
  level_3_ombudsman_grounds: string;
  clinical_review?: ClinicalReviewTrigger | null;
  /** What to attach to the appeal and who can supply it (suggestions, not legal requirements). */
  evidence_checklist?: { what: string; from_whom: string }[];
}

export interface GrievanceTimelineEvent {
  tier: string;
  title: string;
  deadline_date: string;
  status: string;
  instructions: string;
  /** "Why am I seeing this?" trail (ADR-017). */
  explanation?: Explanation | null;
}

export interface GrievanceTrackerResponse {
  claim_number: string | null;
  insurer_name: string;
  date_initiated: string;
  current_tier: string;
  timeline_events: GrievanceTimelineEvent[];
}
