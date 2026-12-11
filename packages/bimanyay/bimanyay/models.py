"""
Pydantic Schemas for BimaNyay Insurance Denial and Grievance Engine.
"""

from typing import List, Literal, Optional
from pydantic import BaseModel, Field, model_validator

from kadi.explanation import Explanation

from .clinical_triggers import ClinicalReviewTrigger


class ClaimDenialInput(BaseModel):
    """Input payload representing a denied or partially settled insurance claim."""
    policy_number: str = Field(..., description="Insurance policy number")
    insurer_name: str = Field(..., description="Name of insurance provider")
    # Bounds (audit 2026-12-11, RT-01/RT-06): every figure goes into a legal letter, so a value
    # that cannot be true (NaN, negative, more denied than claimed) is refused, never drafted.
    policy_age_years: float = Field(
        ..., ge=0, le=100, allow_inf_nan=False, description="Continuous renewal tenure in years (0-100)"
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
        description="Category: 'PED_NON_DISCLOSURE', 'INVESTIGATION_ONLY', 'ROOM_RENT_CAPPING', 'EXCLUSION_CLAUSE', 'DELAYED_INTIMATION'"
    )
    denial_reason_raw: str = Field(..., description="Exact rejection reason quoted by insurer")
    diagnosis: str = Field(..., description="Primary clinical diagnosis")
    fraud_alleged: Optional[bool] = Field(
        None, description="Whether the insurer's letter alleges fraud. None means not known."
    )
    policy_clause_cited: Optional[bool] = Field(
        None, description="Whether the insurer's letter points to specific policy terms. None means not known."
    )

    @model_validator(mode="after")
    def _denied_not_more_than_claimed(self) -> "ClaimDenialInput":
        if self.denied_or_deducted_amount > self.claimed_amount:
            raise ValueError("The denied or deducted amount cannot be more than the claimed amount.")
        return self


class RegulatoryViolation(BaseModel):
    """Specific statutory clause violated by the insurer."""
    statute_or_circular: str
    clause_reference: str
    violation_summary: str
    legal_remedy: str


DenialOutcome = Literal["GROUNDS_FOUND", "NEEDS_MORE_INFORMATION", "NO_GROUNDS_FOUND"]


class DisputeAuditResult(BaseModel):
    """What the rules say about a claim decision. No score: there is no outcome data (#90)."""
    outcome: DenialOutcome
    primary_dispute_grounds: str = Field(..., description="The grounds found, or why none can be stated.")
    regulatory_violations: List[RegulatoryViolation] = Field(
        default_factory=list, description="Provisions a stated ground rests on. Empty unless outcome is GROUNDS_FOUND."
    )
    information_needed: List[str] = Field(default_factory=list, description="Facts that would change the answer.")
    questions_for_insurer: List[str] = Field(default_factory=list, description="What to ask the insurer in writing.")
    level_1_gro_appeal: str
    level_2_bimabharosa_text: str
    level_3_ombudsman_grounds: str
    # ADR-011: whether this denial turns on clinical interpretation, so the user can route
    # it to a named human reviewer. Always present; never a prediction of the outcome.
    clinical_review: Optional[ClinicalReviewTrigger] = None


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
    gro_deadline_days: int = 15
    bimabharosa_deadline_days: int = 15
    ombudsman_limitation_days: int = 365
    timeline_events: List[GrievanceTimelineEvent] = []
