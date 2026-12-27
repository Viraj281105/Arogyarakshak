"""
Pydantic Schemas for BimaNyay Insurance Denial and Grievance Engine.
"""

from datetime import date
from typing import List, Literal, Optional
from pydantic import BaseModel, Field, field_validator, model_validator

from kadi.explanation import Explanation

from .clinical_triggers import ClinicalReviewTrigger
from .evidence import AppealEvidenceItem


WaitingPeriodKind = Literal["INITIAL", "SPECIFIC_DISEASE", "PRE_EXISTING"]
PolicyLimitKind = Literal["SUB_LIMIT", "CO_PAYMENT"]


class ClaimDenialInput(BaseModel):
    """Input payload representing a denied or partially settled insurance claim."""
    policy_number: str = Field(..., description="Insurance policy number")
    insurer_name: str = Field(..., description="Name of insurance provider")
    # Bounds (audit 2026-12-11, RT-01/RT-06): every figure goes into a legal letter, so a value
    # that cannot be true (NaN, negative, more denied than claimed) is refused, never drafted.
    policy_age_years: float = Field(
        ..., ge=0, le=100, allow_inf_nan=False, description="Years of continuous coverage (0-100). For a waiting period, count them up to the day of admission."
    )
    claimed_amount: float = Field(
        ..., gt=0, allow_inf_nan=False, description="Total claimed hospital expenses (more than 0)"
    )
    denied_or_deducted_amount: float = Field(
        ..., ge=0, allow_inf_nan=False,
        description="Disallowed claim amount (0 or more, and not more than the claimed amount)",
    )
    denial_category: str = Field(
        ...,
        description="Category: 'PED_NON_DISCLOSURE', 'INVESTIGATION_ONLY', 'ROOM_RENT_CAPPING', 'EXCLUSION_CLAUSE', 'DELAYED_INTIMATION', 'NOT_MEDICALLY_NECESSARY', 'WAITING_PERIOD', 'MISSING_DOCUMENTS', 'NON_PAYABLE_ITEMS', 'REASONABLE_CHARGES', 'CASHLESS_REFUSED', 'SUB_LIMIT_OR_COPAY'"
    )
    denial_reason_raw: str = Field(..., description="Exact rejection reason quoted by insurer")
    diagnosis: str = Field(..., description="Primary clinical diagnosis")
    fraud_alleged: Optional[bool] = Field(
        None, description="Whether the insurer's letter alleges fraud. None means not known."
    )
    policy_clause_cited: Optional[bool] = Field(
        None, description="Whether the insurer's letter points to specific policy terms. None means not known."
    )

    # What the letter says, once the person confirmed it (ADR-059). None means not known.
    paid_amount: Optional[float] = Field(
        None, ge=0, allow_inf_nan=False, description="What the insurer paid on this claim, 0 if nothing. Not more than the claimed amount."
    )
    policy_clause_text: Optional[str] = Field(
        None, max_length=300, description="The clause the insurer's letter names, as written there. Printed in the letter to the insurer."
    )

    # Asked only for the type of rejection they belong to, and ignored for any other. None means not known (ADR-045, ADR-046).
    waiting_period_kind: Optional[WaitingPeriodKind] = Field(
        None, description="WAITING_PERIOD: which one the letter relies on (the first 30 days, a specific disease, a pre-existing disease)."
    )
    treatment_after_accident: Optional[bool] = Field(
        None, description="WAITING_PERIOD: whether the treatment was needed because of an accident."
    )
    condition_declared: Optional[bool] = Field(
        None, description="WAITING_PERIOD: whether the pre-existing disease was on the proposal form."
    )
    missing_papers_from_hospital: Optional[bool] = Field(
        None, description="MISSING_DOCUMENTS: whether the hospital holds the papers the letter calls missing."
    )
    policy_limit_kind: Optional[PolicyLimitKind] = Field(
        None, description="SUB_LIMIT_OR_COPAY: whether the letter relies on a sub-limit (rupees) or a co-payment (percent)."
    )
    policy_limit_value: Optional[float] = Field(
        None, ge=0, allow_inf_nan=False,
        description="SUB_LIMIT_OR_COPAY: the limit the policy states for this claim, in rupees for a sub-limit and in percent for a co-payment.",
    )
    limit_is_only_reason: Optional[bool] = Field(
        None, description="SUB_LIMIT_OR_COPAY: whether the letter gives no other reason for the deduction."
    )
    repayment_claim_sent: Optional[bool] = Field(
        None, description="CASHLESS_REFUSED: whether a claim for repayment was sent after cashless treatment was refused."
    )

    # Printed in the drafts exactly as given; never filled from another field (the policy number is not a claim number).
    claim_number: Optional[str] = Field(
        None, max_length=60, description="The insurer's claim reference, as written on its letter. Optional."
    )
    insurer_letter_date: Optional[str] = Field(
        None, description="Date of the insurer's rejection letter (YYYY-MM-DD, not in the future). Optional."
    )

    @field_validator("claim_number", "insurer_letter_date", "policy_clause_text", mode="before")
    @classmethod
    def _blank_is_not_given(cls, value):
        return None if isinstance(value, str) and not value.strip() else (value.strip() if isinstance(value, str) else value)

    @field_validator("insurer_letter_date")
    @classmethod
    def _real_past_date(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return None
        try:
            parsed = date.fromisoformat(value)
        except ValueError:
            raise ValueError("Use a real calendar date in the form YYYY-MM-DD.") from None
        if parsed.isoformat() != value:
            raise ValueError("Use a real calendar date in the form YYYY-MM-DD.")
        if parsed > date.today():
            raise ValueError("The date of the insurer's letter cannot be in the future.")
        return value

    @model_validator(mode="after")
    def _denied_not_more_than_claimed(self) -> "ClaimDenialInput":
        if self.denied_or_deducted_amount > self.claimed_amount:
            raise ValueError("The denied or deducted amount cannot be more than the claimed amount.")
        if self.paid_amount is not None and self.paid_amount > self.claimed_amount:
            raise ValueError("The paid amount cannot be more than the claimed amount.")
        return self


class RegulatoryViolation(BaseModel):
    """Specific statutory clause violated by the insurer."""
    statute_or_circular: str
    clause_reference: str
    violation_summary: str
    legal_remedy: str


DenialOutcome = Literal["GROUNDS_FOUND", "NEEDS_MORE_INFORMATION", "NO_GROUNDS_FOUND"]


QuestionKey = Literal[
    "denial_category", "insurer_letter_date", "policy_age_years", "waiting_period_kind", "treatment_after_accident",
    "condition_declared", "missing_papers_from_hospital", "policy_limit_kind", "policy_limit_value", "limit_is_only_reason",
    "repayment_claim_sent", "fraud_alleged", "policy_clause_cited",
]


class OpenQuestion(BaseModel):
    """A fact the person can still give that can change the result (ADR-060)."""
    key: QuestionKey = Field(..., description="The request field that the answer fills.")
    types: List[str] = Field(
        default_factory=list, description="For denial_category only: the type chosen, then the types the insurer's reason reads like."
    )


class DisputeAuditResult(BaseModel):
    """What the rules say about a claim decision. No score: there is no outcome data (#90)."""
    outcome: DenialOutcome
    primary_dispute_grounds: str = Field(..., description="The grounds found, or why none can be stated.")
    regulatory_violations: List[RegulatoryViolation] = Field(
        default_factory=list, description="Provisions a stated ground rests on. Empty unless outcome is GROUNDS_FOUND."
    )
    information_needed: List[str] = Field(default_factory=list, description="Facts that would change the answer.")
    open_questions: List[OpenQuestion] = Field(
        default_factory=list,
        description="What to ask the person next, first one first. Only facts whose answer can change the result; empty when none can.",
    )
    questions_for_insurer: List[str] = Field(default_factory=list, description="What to ask the insurer in writing.")
    level_1_gro_appeal: str
    level_2_bimabharosa_text: str
    level_3_ombudsman_grounds: str
    # ADR-011: whether this denial turns on clinical interpretation, so the user can route
    # it to a named human reviewer. Always present; never a prediction of the outcome.
    clinical_review: Optional[ClinicalReviewTrigger] = None
    # What to attach to the appeal and who can supply it, for this type of denial. Suggestions, not legal requirements.
    evidence_checklist: List[AppealEvidenceItem] = Field(default_factory=list)


class GrievanceTimelineEvent(BaseModel):
    """Milestone in the statutory dispute escalation progression."""
    tier: str  # 'LEVEL_1_GRO', 'LEVEL_2_BIMA_BHAROSA', 'LEVEL_3_OMBUDSMAN'
    title: str
    deadline_date: str
    status: str  # 'PENDING', 'ACTIVE', 'OVERDUE', 'COMPLETED'
    instructions: str
    # "Why am I seeing this?" trail (ADR-017): the day count, its cited source and what is
    # assumed. Additive; not persisted with the event row.
    explanation: Optional[Explanation] = None


class GrievanceTrackerResponse(BaseModel):
    """Calculated SLA timelines for escalating an unresolved insurance claim."""
    claim_number: Optional[str] = None
    insurer_name: str
    date_initiated: str
    current_tier: str
    gro_deadline_days: int = 14
    bimabharosa_deadline_days: int = 14
    ombudsman_limitation_days: int = 365
    timeline_events: List[GrievanceTimelineEvent] = []
