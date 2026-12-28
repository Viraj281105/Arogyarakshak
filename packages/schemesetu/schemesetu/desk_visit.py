"""
What to carry to the hospital desk, what to ask there, and what to do when refused (plan item S7, ADR-068).

Only papers, places and rules that a source recorded in this repository names. A paper without such a source is not listed
as one to carry; the person is told to ask the desk for the rest. What is left out, and why, is in `source_gaps`.
"""

from typing import TYPE_CHECKING, List, Literal, Optional, Sequence

from pydantic import BaseModel

from schemesetu.official_check import OFFICIAL_LIST_CHECK
from schemesetu.thresholds import MJPJAY, PMJAY, Citation

if TYPE_CHECKING:
    from schemesetu.household import HouseholdAnswers, SchemeAnswer

DeskQuestion = Literal[
    "ARE_WE_LISTED", "CHECK_LIST_AGAIN", "WHY_NOT_LISTED", "HEALTH_WORKER_PROOF", "CARD_AGED_70", "WITHOUT_RATION_CARD",
    "CARD_FROM_MAHARASHTRA", "OTHER_PAPERS", "TREATMENT_COVERED",
]
WrittenRequest = Literal["REASON", "RULE_OR_LIST_USED", "WHAT_IS_MISSING", "WHERE_TO_COMPLAIN", "DATE"]


class CarryItem(BaseModel):
    key: Literal["RATION_CARD", "PMJAY_CARD_AGED_70", "LIST_RESULT"]
    source: Citation


class PlaceToGo(BaseModel):
    key: Literal["OFFICIAL_LIST", "PMJAY_HELP_DESK", "AROGYAMITRA"]
    link: Optional[Citation] = None


class RuleToShow(BaseModel):
    scheme: Literal["PMJAY_FAMILY", "PMJAY_AGED_70", "MJPJAY_FAMILY"]
    source: Citation


class IfRefused(BaseModel):
    ask_in_writing: List[WrittenRequest]
    rules_to_show: List[RuleToShow]
    where_to_go: List[PlaceToGo]


def _still_possible(schemes: Sequence["SchemeAnswer"], prefix: str = "") -> bool:
    return any(s.outcome != "DOES_NOT_QUALIFY" and s.key.startswith(prefix) for s in schemes)


def carry_list(answers: "HouseholdAnswers", schemes: Sequence["SchemeAnswer"]) -> List[CarryItem]:
    listing_source, aged_70_source = PMJAY.citations
    _, ration_card_source = MJPJAY.citations
    items: List[CarryItem] = []
    if answers.has_maharashtra_ration_card and _still_possible(schemes, "MJPJAY"):
        items.append(CarryItem(key="RATION_CARD", source=ration_card_source))
    if answers.has_member_aged_70_or_above:
        items.append(CarryItem(key="PMJAY_CARD_AGED_70", source=aged_70_source))
    if answers.on_pmjay_list:
        items.append(CarryItem(key="LIST_RESULT", source=listing_source))
    return items


def desk_questions(answers: "HouseholdAnswers", schemes: Sequence["SchemeAnswer"]) -> List[DeskQuestion]:
    because = {s.because for s in schemes}
    health_worker, listed = answers.is_asha_or_anganwadi_family, answers.on_pmjay_list
    asked: List[tuple[bool, DeskQuestion]] = [
        ("LIST_NOT_CHECKED" in because, "ARE_WE_LISTED"),
        (listed is False and not health_worker, "CHECK_LIST_AGAIN"),
        (listed is False and health_worker is True, "WHY_NOT_LISTED"),
        (health_worker is True, "HEALTH_WORKER_PROOF"),
        (answers.has_member_aged_70_or_above is True, "CARD_AGED_70"),
        ("NO_RATION_CARD" in because, "WITHOUT_RATION_CARD"),
        ("CARD_BUT_LIVES_ELSEWHERE" in because, "CARD_FROM_MAHARASHTRA"),
        (_still_possible(schemes), "OTHER_PAPERS"),
        (_still_possible(schemes), "TREATMENT_COVERED"),
    ]
    return [question for applies, question in asked if applies]


def if_refused(schemes: Sequence["SchemeAnswer"]) -> IfRefused:
    # The official list and a second help desk stay useful after "not on the list": the first answer can be a mistake.
    places = [PlaceToGo(key="OFFICIAL_LIST", link=OFFICIAL_LIST_CHECK), PlaceToGo(key="PMJAY_HELP_DESK")]
    if _still_possible(schemes, "MJPJAY"):
        places.append(PlaceToGo(key="AROGYAMITRA"))
    return IfRefused(
        ask_in_writing=["REASON", "RULE_OR_LIST_USED", "WHAT_IS_MISSING", "WHERE_TO_COMPLAIN", "DATE"],
        rules_to_show=[RuleToShow(scheme=s.key, source=s.sources[0]) for s in schemes if s.outcome == "QUALIFIES"],
        where_to_go=places,
    )
