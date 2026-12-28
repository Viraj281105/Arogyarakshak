"""
SchemeSetu — Scheme Eligibility Agent.

Reports provisional eligibility for government healthcare schemes (PMJAY, MJPJAY) against the
cited official criteria in `schemesetu.thresholds`. Annual income is recorded and echoed back
but never decides a verdict: neither scheme defines an income ceiling in those sources.
"""

import logging
from typing import List, Literal, Optional
from pydantic import BaseModel, Field

from schemesetu import rules
from schemesetu.dialect_normalizer import normalize_state_name
from schemesetu.places import place_of
from schemesetu.thresholds import MJPJAY, PMJAY, Citation, format_inr

logger = logging.getLogger("SchemeSetu.Agent")
logger.setLevel(logging.INFO)


ThreeWay = Literal["yes", "no", "not_sure"]


class EligibilityRequest(BaseModel):
    income: float = Field(..., description="Annual family income in INR")
    location_state: str = Field(..., description="State of residence")
    category: str = Field("General", description="Social category (e.g. SC, ST, OBC, General)")
    medical_need: str = Field(..., description="Details of medical procedure or condition")
    # None = not answered. Either one being true is enough for PM-JAY on the cited sources;
    # false for both decides nothing, because a listed family qualifies too.
    has_member_aged_70_or_above: Optional[bool] = Field(None, description="A family member is aged 70 or above")
    is_asha_or_anganwadi_family: Optional[bool] = Field(
        None, description="A family member is an ASHA, Anganwadi Worker or Anganwadi Helper"
    )
    # Asked by the household check (ADR-068). None = the app did not ask, and the result is what it was before.
    on_pmjay_list: Optional[ThreeWay] = Field(None, description="What the official PM-JAY check or a help desk said about the family")
    maharashtra_ration_card: Optional[ThreeWay] = Field(None, description="The family has a ration card issued by Maharashtra")


# Inputs the API accepts that influence no verdict. `category` and `medical_need` are not
# criteria of either scheme in the cited sources; income is recorded but has no official ceiling.
UNUSED_INPUTS = ["social_category", "medical_need"]
NON_DETERMINATIVE_FACTORS = ["annual_income"]


class SchemeResult(BaseModel):
    scheme_name: str
    estimated_eligibility: str = Field(..., description='"eligible" | "ineligible" | "ambiguous"')
    reason: str
    claim_guide_steps: List[str] = Field(
        ..., description="Next steps: how to claim when eligible, how to verify when ambiguous."
    )
    criteria_evaluated: List[str] = Field(
        ..., description="Criteria that actually decided this determination."
    )
    non_determinative_factors: List[str] = Field(
        default_factory=lambda: list(NON_DETERMINATIVE_FACTORS),
        description="Inputs recorded and reported but never used to decide: the cited official "
        "criteria define no annual income ceiling for either scheme.",
    )
    criteria_not_evaluated: List[str] = Field(
        ...,
        description="Eligibility factors this engine does not check. The result is "
        "provisional until these are verified against official records.",
    )
    is_provisional: bool = Field(
        True,
        description="Always true while unevaluated criteria remain. Callers must not "
        "present the result as a final eligibility decision.",
    )
    criteria_provenance: str = Field(..., description="Provenance of the criteria behind this result.")
    sources: List[Citation] = Field(..., description="Official sources for the criteria applied.")


def _income_note(income: float) -> str:
    return (
        f"Stated annual income (Rs {format_inr(income)}) is recorded but does not decide "
        "eligibility: the cited official criteria define no income ceiling."
    )


_KNOWN = {"yes": True, "no": False}
_VERDICT = {"QUALIFIES": "eligible", "DOES_NOT_QUALIFY": "ineligible", "ONE_STEP": "ambiguous"}


def _pmjay_result(request: EligibilityRequest, income_note: str) -> SchemeResult:
    """PM-JAY from what the person said. The app cannot look at the official list, so without an answer about it a "no" to the
    other two questions stays "ambiguous" and is never "ineligible"."""
    senior = request.has_member_aged_70_or_above
    worker = request.is_asha_or_anganwadi_family
    listed = _KNOWN.get(request.on_pmjay_list)
    outcomes = {rules.pmjay_family(worker, listed).outcome, rules.pmjay_aged_70(senior).outcome}
    outcome = next(o for o in ("QUALIFIES", "ONE_STEP", "DOES_NOT_QUALIFY") if o in outcomes)
    listing, worker_criterion, age_criterion = PMJAY.criteria_not_evaluated

    decided: List[str] = []
    grounds: List[str] = []
    if listed:
        decided.append("beneficiary_identification")
        grounds.append("You said the official check found your family on the beneficiary list; listed families are covered.")
    if senior:
        decided.append("family_member_aged_70_or_above")
        grounds.append(
            "A family member aged 70 or above is eligible irrespective of income; this answer is about that member, "
            "and the rest of the family depends on the other conditions."
        )
    if worker:
        decided.append("asha_anganwadi_family")
        grounds.append("Families of ASHA, Anganwadi Workers and Anganwadi Helpers are covered.")

    unchecked: List[str] = []
    if listed is None:
        unchecked.append(listing)
    if worker is None:
        unchecked.append(worker_criterion)
    if senior is None:
        unchecked.append(age_criterion)

    if outcome == "QUALIFIES":
        reason = f"{' '.join(grounds)} Your answers were not verified against documents. {income_note}"
    elif outcome == "DOES_NOT_QUALIFY":
        decided = ["beneficiary_identification", "family_member_aged_70_or_above", "asha_anganwadi_family"]
        reason = (
            "You said the official check did not find your family on the beneficiary list, nobody in it is aged 70 or above, "
            "and nobody is an ASHA, Anganwadi Worker or Anganwadi Helper. The cited sources name no other way to qualify. "
            f"If you think the list is wrong, ask a help desk to check it again. {income_note}"
        )
    elif listed is None:
        unanswered = " A question not answered here could still decide it." if None in (senior, worker) else ""
        reason = (
            f"AB PM-JAY eligibility is not income-based. {PMJAY.official_basis} Whether your family is on the "
            f"beneficiary list is not checked here, so eligibility cannot be determined.{unanswered} {income_note}"
        )
    else:
        reason = (
            "You said the official check did not find your family on the beneficiary list. A question not answered here "
            f"could still decide it. {PMJAY.official_basis} {income_note}"
        )

    return SchemeResult(
        scheme_name=PMJAY.scheme_name,
        estimated_eligibility=_VERDICT[outcome],
        reason=reason,
        claim_guide_steps=list(PMJAY.verification_steps),
        criteria_evaluated=decided,
        criteria_not_evaluated=unchecked + UNUSED_INPUTS,
        criteria_provenance=PMJAY.provenance,
        sources=PMJAY.citations,
    )


_MJPJAY_REASONS = {
    "MAHARASHTRA_FAMILY": f"You live in Maharashtra and have a ration card from there. {MJPJAY.official_basis}",
    "LIVES_ELSEWHERE": "The scheme covers families in Maharashtra. You live in another state and have no ration card from Maharashtra.",
    "STATE_NOT_KNOWN": "The scheme covers families in Maharashtra. The place you gave is not clearly one state.",
    "RATION_CARD_NOT_KNOWN": (
        "You live in Maharashtra. One cited page describes the people covered as all families, another as ration card "
        "holders, so whether your family has a ration card can decide it."
    ),
    "NO_RATION_CARD": (
        "You live in Maharashtra without a ration card from there. One cited page describes the people covered as all "
        "families, another as ration card holders, so ask the Arogyamitra which proof is accepted."
    ),
    "CARD_STATE_NOT_KNOWN": "The scheme covers families in Maharashtra. A ration card issued by Maharashtra could still matter.",
    "CARD_BUT_LIVES_ELSEWHERE": (
        "You have a ration card from Maharashtra but live in another state. The cited pages do not say whether that is "
        "covered, so ask the Arogyamitra."
    ),
}


def _mjpjay_result_with_ration_card(request: EligibilityRequest, income_note: str) -> SchemeResult:
    """MJPJAY when the person was asked about the ration card (ADR-068)."""
    ruling = rules.mjpjay_family(place_of(request.location_state), _KNOWN.get(request.maharashtra_ration_card))
    certain = ruling.outcome != "ONE_STEP"
    return SchemeResult(
        scheme_name=MJPJAY.scheme_name,
        estimated_eligibility=_VERDICT[ruling.outcome],
        reason=f"{_MJPJAY_REASONS[ruling.because]} Your answers were not verified against documents. {income_note}",
        claim_guide_steps=[] if ruling.outcome == "DOES_NOT_QUALIFY" else list(MJPJAY.verification_steps),
        criteria_evaluated=["state_of_residence", "maharashtra_ration_card"] if certain else [],
        criteria_not_evaluated=MJPJAY.criteria_not_evaluated + UNUSED_INPUTS,
        criteria_provenance=MJPJAY.provenance,
        sources=MJPJAY.citations,
    )


def check_eligibility(request: EligibilityRequest) -> List[SchemeResult]:
    """Check eligibility across PMJAY and MJPJAY based on intake data."""
    logger.info(f"[SchemeSetu] Assessing eligibility for state: {request.location_state}")
    income_note = _income_note(request.income)

    # MJPJAY's state check is an exact match against {"maharashtra", "mh"}. Without
    # normalization, a Devanagari ("महाराष्ट्र"), misspelled ("Maharastra"), or
    # city-name ("Mumbai") input silently fails the check with no explanation — MJPJAY
    # just does not appear, indistinguishable from genuinely not qualifying. See
    # dialect_normalizer.py for what this table does and does not cover.
    state_normalization = normalize_state_name(request.location_state)
    matching_state = state_normalization.normalized or request.location_state

    # PMJAY (national): the official list, a member aged 70+ or an ASHA/Anganwadi family decides it.
    results = [_pmjay_result(request, income_note)]

    if request.maharashtra_ration_card is not None:
        return results + [_mjpjay_result_with_ration_card(request, income_note)]

    # MJPJAY (Maharashtra) for an app that does not ask about the ration card: stated residence decides, as before.
    if MJPJAY.applies_to_state(matching_state):
        normalization_note = ""
        if state_normalization.was_normalized:
            normalization_note = (
                f' (interpreted "{state_normalization.original_input}" as Maharashtra'
                f" based on {'a known spelling/Devanagari variant' if state_normalization.normalization_basis == 'devanagari_or_spelling_variant' else 'the city name you entered'})"
            )
        results.append(
            SchemeResult(
                scheme_name=MJPJAY.scheme_name,
                estimated_eligibility="eligible",
                reason=(
                    f"Stated residence is Maharashtra{normalization_note}. {MJPJAY.official_basis} "
                    f"Residence was not verified against documents. {income_note}"
                ),
                claim_guide_steps=list(MJPJAY.verification_steps),
                criteria_evaluated=["state_of_residence"],
                criteria_not_evaluated=MJPJAY.criteria_not_evaluated + UNUSED_INPUTS,
                criteria_provenance=MJPJAY.provenance,
                sources=MJPJAY.citations,
            )
        )

    return results
