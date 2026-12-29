"""
BimaNyay — Post-Denial Insurance Dispute Resolution & IRDAI Appeals Engine.

Part of ArogyaRakshak.
"""

from bimanyay import catalogue  # noqa: F401  (re-exported as bimanyay.catalogue)
from bimanyay.models import (
    ClaimDenialInput,
    DisputeAuditResult,
    RegulatoryViolation,
    GrievanceTimelineEvent,
    GrievanceTrackerResponse,
)
from bimanyay.clause_auditor import audit_claim_denial
from bimanyay.open_questions import open_questions
from bimanyay.evidence import checklist_for
from bimanyay.clinical_triggers import ClinicalReviewTrigger, assess_clinical_review_need
from bimanyay.drafter import (
    draft_gro_appeal_letter,
    draft_bimabharosa_summary,
    draft_ombudsman_statement,
)
from bimanyay.tracker import calculate_grievance_timeline
from bimanyay.dispute import plan_dispute
from bimanyay.dispute_models import DisputeInput, DisputePlan
from bimanyay.follow_up import FollowUpInput, FollowUpResult, draft_follow_up
from bimanyay.deductions import DeductionMatchInput, DeductionMatchResult, match_deduction


def analyze_insurance_denial(input_data: ClaimDenialInput, language: str = "en") -> DisputeAuditResult:
    """
    End-to-end analysis of an insurance repudiation or deduction.
    Audits clauses against IRDAI regulations and drafts 3-tier appeals in English, Hindi, or Marathi.
    """
    finding = audit_claim_denial(input_data, language=language)
    gro_letter = draft_gro_appeal_letter(input_data, finding, language=language)
    bimabharosa_text = draft_bimabharosa_summary(input_data, finding, language=language)
    ombudsman_statement = draft_ombudsman_statement(input_data, finding, language=language)

    return DisputeAuditResult(
        outcome=finding.outcome,
        primary_dispute_grounds=finding.grounds,
        regulatory_violations=finding.violations,
        information_needed=finding.information_needed,
        open_questions=open_questions(input_data),
        questions_for_insurer=finding.questions_for_insurer,
        level_1_gro_appeal=gro_letter,
        level_2_bimabharosa_text=bimabharosa_text,
        level_3_ombudsman_grounds=ombudsman_statement,
        clinical_review=assess_clinical_review_need(
            input_data.denial_category, input_data.denial_reason_raw, input_data.diagnosis
        ),
        evidence_checklist=checklist_for(input_data.denial_category, language),
    )


__all__ = [
    "ClaimDenialInput",
    "DisputeAuditResult",
    "RegulatoryViolation",
    "GrievanceTimelineEvent",
    "GrievanceTrackerResponse",
    "audit_claim_denial",
    "draft_gro_appeal_letter",
    "draft_bimabharosa_summary",
    "draft_ombudsman_statement",
    "calculate_grievance_timeline",
    "analyze_insurance_denial",
    "FollowUpInput",
    "FollowUpResult",
    "draft_follow_up",
    "DisputeInput",
    "DisputePlan",
    "plan_dispute",
    "ClinicalReviewTrigger",
    "assess_clinical_review_need",
]
