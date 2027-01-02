"""
SchemeSetu — Scheme Eligibility Agent.

Reports provisional eligibility for government healthcare schemes (PMJAY, MJPJAY) against the
cited official criteria in `schemesetu.thresholds`. Annual income is recorded and echoed back
but never decides a verdict: neither scheme defines an income ceiling in those sources.
"""

import logging
from datetime import date
from typing import List, Literal, Optional
from pydantic import BaseModel, Field

from schemesetu import rules
from schemesetu.dialect_normalizer import normalize_state_name
from schemesetu.places import place_of, takes_part_in_pmjay
from schemesetu.source_pages import as_of
from schemesetu.thresholds import MJPJAY, PMJAY, PMJAY_ANTYODAYA, Citation, format_inr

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
    # Asked by the household check (ADR-068). None = the app did not ask, which counts the same as "not sure" (ADR-073).
    on_pmjay_list: Optional[ThreeWay] = Field(None, description="What the official PM-JAY check or a help desk said about the family")
    maharashtra_ration_card: Optional[ThreeWay] = Field(None, description="The family has a ration card issued by Maharashtra")
    antyodaya_ration_card: Optional[ThreeWay] = Field(
        None, description="That ration card is an Antyodaya card. Counts only for a family that lives in Maharashtra (ADR-082)"
    )
    maharashtra_special_group: Optional[ThreeWay] = Field(
        None, description="Someone belongs to a special group of the Maharashtra order of 28 July 2023 (page 3, group C)"
    )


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


_ORDER = "The Maharashtra order of 28 July 2023"
_ANTYODAYA_CRITERION = "Antyodaya ration card, for a family in Maharashtra"


def _pmjay_result(request: EligibilityRequest, income_note: str) -> SchemeResult:
    """PM-JAY from what the person said. The app cannot look at the official list, so without an answer about it a "no" to the
    other two questions stays "ambiguous" and is never "ineligible"."""
    senior = request.has_member_aged_70_or_above
    worker = request.is_asha_or_anganwadi_family
    listed = _KNOWN.get(request.on_pmjay_list)
    takes_part, place = takes_part_in_pmjay(request.location_state), place_of(request.location_state)
    antyodaya = rules.antyodaya_in_maharashtra(
        place, _KNOWN.get(request.maharashtra_ration_card), _KNOWN.get(request.antyodaya_ration_card)
    )
    rulings = [
        rules.pmjay_where_it_runs(ruling, takes_part)
        for ruling in (rules.pmjay_family(worker, listed, antyodaya), rules.pmjay_aged_70(senior))
    ]
    outcome = next(o for o in ("QUALIFIES", "ONE_STEP", "DOES_NOT_QUALIFY") if o in {r.outcome for r in rulings})
    because = {r.because for r in rulings}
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
    if antyodaya:
        decided.append("antyodaya_ration_card")
        grounds.append(
            f"You live in Maharashtra and have an Antyodaya ration card; {_ORDER[0].lower()}{_ORDER[1:]} (page 3) counts such families as "
            "AB PM-JAY families."
        )

    unchecked: List[str] = []
    if listed is None:
        unchecked.append(listing)
    if worker is None:
        unchecked.append(worker_criterion)
    if senior is None:
        unchecked.append(age_criterion)
    if place == "MAHARASHTRA" and antyodaya is None:
        unchecked.append(_ANTYODAYA_CRITERION)

    in_maharashtra = " In Maharashtra, families with an Antyodaya ration card are covered too." if place == "MAHARASHTRA" and antyodaya is None else ""
    if outcome == "QUALIFIES":
        reason = f"{' '.join(grounds)} Your answers were not verified against documents. {income_note}"
    elif outcome == "DOES_NOT_QUALIFY":
        decided = ["beneficiary_identification", "family_member_aged_70_or_above", "asha_anganwadi_family"]
        decided += ["antyodaya_ration_card"] if place == "MAHARASHTRA" else []
        reason = (
            "You said the official check did not find your family on the beneficiary list, nobody in it is aged 70 or above, "
            "and nobody is an ASHA, Anganwadi Worker or Anganwadi Helper. "
            f"{'You have no Antyodaya ration card from Maharashtra. ' if place == 'MAHARASHTRA' else ''}The cited sources name no other way to qualify. "
            f"If you think the list is wrong, ask a help desk to check it again. {income_note}"
        )
    elif "STATE_NOT_TAKING_PART" in because:
        decided = []
        reason = (
            f"{' '.join(grounds)} But the National Health Authority wrote in its 2026 FAQ (page 5) that West Bengal has not "
            f"participated in PM-JAY thus far and that a card cannot be made there as of now. Ask on 14555 whether that has changed. {income_note}"
        )
    elif "PMJAY_STATE_NOT_KNOWN" in because:
        decided = []
        reason = (
            f"{' '.join(grounds)} But one state does not take part in PM-JAY, and the place you gave is not clearly one state. {income_note}"
        )
    elif listed is None:
        unanswered = " A question not answered here could still decide it." if None in (senior, worker, antyodaya) else ""
        reason = (
            f"AB PM-JAY eligibility is not income-based. {PMJAY.official_basis} Whether your family is on the "
            f"beneficiary list is not checked here, so eligibility cannot be determined.{in_maharashtra}{unanswered} {income_note}"
        )
    else:
        reason = (
            "You said the official check did not find your family on the beneficiary list. A question not answered here "
            f"could still decide it. {PMJAY.official_basis}{in_maharashtra} {income_note}"
        )

    return SchemeResult(
        scheme_name=PMJAY.scheme_name,
        estimated_eligibility=_VERDICT[outcome],
        reason=reason,
        claim_guide_steps=list(PMJAY.verification_steps),
        criteria_evaluated=decided,
        criteria_not_evaluated=unchecked + UNUSED_INPUTS,
        criteria_provenance=PMJAY.provenance,
        sources=PMJAY.citations + ([PMJAY_ANTYODAYA] if place == "MAHARASHTRA" else []),
    )


_MJPJAY_REASONS = {
    "MAHARASHTRA_FAMILY": f"You live in Maharashtra and have a ration card from there. {_ORDER} covers every such family, whatever the colour of the card.",
    "MAHARASHTRA_SPECIAL_GROUP": (
        f"Someone belongs to a special group that {_ORDER[0].lower()}{_ORDER[1:]} names (page 3). For journalists and registered "
        "construction workers it names the family too; for the others only the person."
    ),
    "LIVES_ELSEWHERE": (
        "The scheme covers families in Maharashtra. You live in another state, have no ration card from Maharashtra and belong to "
        "none of its special groups. If you have a domicile certificate from Maharashtra, ask the Arogyamitra. "
        "People hurt in a road accident in the border area of Maharashtra are covered up to Rs 1 lakh, wherever they live."
    ),
    "STATE_NOT_KNOWN": "The scheme covers families in Maharashtra. The place you gave is not clearly one state.",
    "RATION_CARD_NOT_KNOWN": (
        f"You live in Maharashtra. {_ORDER} covers families with a ration card, and families without one who show a domicile "
        "certificate or a certificate from the tahsildar. Find out which of these your family has."
    ),
    "NO_RATION_CARD": (
        f"You live in Maharashtra without a ration card from there. {_ORDER} covers such families too, when they show a domicile "
        "certificate or a certificate from the tahsildar, and a photo identity card."
    ),
    "CARD_STATE_NOT_KNOWN": "The scheme covers families in Maharashtra. A ration card issued by Maharashtra could still matter.",
    "CARD_BUT_LIVES_ELSEWHERE": (
        f"You have a ration card from Maharashtra but live in another state. {_ORDER} speaks of families in the state and does not "
        "say whether you are covered, so ask the Arogyamitra."
    ),
    "SPECIAL_GROUP_NOT_KNOWN": (
        "The scheme covers families in Maharashtra, and a few special groups wherever they live, for example construction workers "
        "registered with the Maharashtra welfare board. You did not say whether someone belongs to one."
    ),
}


def _how_the_place_was_read(typed: str) -> str:
    """A city, a Devanagari name or a misspelling that was taken for Maharashtra is said back to the person."""
    read = normalize_state_name(typed)
    if not read.was_normalized:
        return ""
    known = read.normalization_basis == "devanagari_or_spelling_variant"
    return f' (Interpreted "{read.original_input}" as Maharashtra, from {"a known spelling" if known else "the city name you entered"}.)'


def _mjpjay_result(request: EligibilityRequest, income_note: str) -> SchemeResult:
    """MJPJAY by the same rule as the household check. A fact the app did not ask about counts as not known (ADR-073)."""
    place = place_of(request.location_state)
    ruling = rules.mjpjay_family(place, _KNOWN.get(request.maharashtra_ration_card), _KNOWN.get(request.maharashtra_special_group))
    decided = {
        "MAHARASHTRA_FAMILY": ["state_of_residence", "maharashtra_ration_card"],
        "MAHARASHTRA_SPECIAL_GROUP": ["maharashtra_special_group"],
        "LIVES_ELSEWHERE": ["state_of_residence", "maharashtra_ration_card", "maharashtra_special_group"],
    }
    note = _how_the_place_was_read(request.location_state) if place == "MAHARASHTRA" else ""
    return SchemeResult(
        scheme_name=MJPJAY.scheme_name,
        estimated_eligibility=_VERDICT[ruling.outcome],
        reason=f"{_MJPJAY_REASONS[ruling.because]}{note} Your answers were not verified against documents. {income_note}",
        claim_guide_steps=[] if ruling.outcome == "DOES_NOT_QUALIFY" else list(MJPJAY.verification_steps),
        criteria_evaluated=decided.get(ruling.because, []),
        criteria_not_evaluated=MJPJAY.criteria_not_evaluated + UNUSED_INPUTS,
        criteria_provenance=MJPJAY.provenance,
        sources=MJPJAY.citations,
    )


def check_eligibility(request: EligibilityRequest, today: Optional[date] = None) -> List[SchemeResult]:
    """Both schemes, by the same rules as the household check."""
    logger.info("[SchemeSetu] Assessing eligibility")
    income_note = _income_note(request.income)
    results = [_pmjay_result(request, income_note), _mjpjay_result(request, income_note)]
    for result in results:
        result.sources = [as_of(source, today or date.today()) for source in result.sources]
    return results
