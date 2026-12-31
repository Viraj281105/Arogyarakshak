"""
What to carry to the hospital desk, what to ask there, and what to do when refused (plan item S7, ADR-068, ADR-073).

Only papers, places and rules that a source recorded in this repository names. A paper without such a source is not listed
as one to carry; the person is told to ask the desk for the rest. What is left out, and why, is in `source_gaps`.
"""

from typing import TYPE_CHECKING, List, Literal, Optional, Sequence

from pydantic import BaseModel

from schemesetu.official_check import OFFICIAL_LIST_CHECK
from schemesetu.places import place_of
from schemesetu.thresholds import (
    MJPJAY_AROGYAMITRA,
    MJPJAY_COMPLAINTS,
    MJPJAY_ORDER_2023,
    MJPJAY_PAPERS,
    PMJAY,
    PMJAY_HELPLINE,
    Citation,
)

if TYPE_CHECKING:
    from schemesetu.household import HouseholdAnswers, SchemeAnswer

DeskQuestion = Literal[
    "ARE_WE_LISTED", "CHECK_LIST_AGAIN", "WHY_NOT_LISTED", "HEALTH_WORKER_PROOF", "CARD_AGED_70", "WITHOUT_RATION_CARD",
    "ANTYODAYA_PMJAY_CARD", "CARD_FROM_MAHARASHTRA", "OTHER_PAPERS", "TREATMENT_COVERED",
]
WrittenRequest = Literal["REASON", "RULE_OR_LIST_USED", "WHAT_IS_MISSING", "WHERE_TO_COMPLAIN", "DATE"]


class CarryItem(BaseModel):
    key: Literal[
        "RATION_CARD", "DOMICILE_CERTIFICATE", "INSTITUTION_CARD", "PHOTO_ID", "GOVERNMENT_EMPLOYEE_DECLARATION",
        "AADHAAR_AGED_70", "PMJAY_CARD_AGED_70", "LIST_RESULT",
    ]
    source: Citation


class PlaceToGo(BaseModel):
    key: Literal["OFFICIAL_LIST", "PMJAY_HELP_DESK", "PMJAY_HELPLINE", "AROGYAMITRA", "DISTRICT_COMMITTEE", "STATE_COMMITTEE"]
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
    listing_source, aged_70_source, senior_card_faq = PMJAY.citations
    card, senior = answers.has_maharashtra_ration_card, answers.has_member_aged_70_or_above
    because = {s.because for s in schemes}
    # The order's three ways to show who you are (page 3): the ration card, a certificate instead of it, the institution's card.
    # Someone in a special group shows their own card; without a ration card the rest of the family still needs the certificate.
    no_card = card is False and place_of(answers.location_state) == "MAHARASHTRA"
    ways = no_card or bool(because & {"MAHARASHTRA_FAMILY", "RATION_CARD_NOT_KNOWN", "CARD_BUT_LIVES_ELSEWHERE"})
    special = answers.in_maharashtra_special_group is True
    listed: List[tuple[bool, CarryItem]] = [
        (card is True, CarryItem(key="RATION_CARD", source=MJPJAY_ORDER_2023)),
        (no_card, CarryItem(key="DOMICILE_CERTIFICATE", source=MJPJAY_PAPERS)),
        (special, CarryItem(key="INSTITUTION_CARD", source=MJPJAY_PAPERS)),
        (ways or special, CarryItem(key="PHOTO_ID", source=MJPJAY_PAPERS)),
        (ways, CarryItem(key="GOVERNMENT_EMPLOYEE_DECLARATION", source=MJPJAY_PAPERS)),
        (senior is True, CarryItem(key="AADHAAR_AGED_70", source=senior_card_faq)),
        (senior is True, CarryItem(key="PMJAY_CARD_AGED_70", source=aged_70_source)),
        (answers.on_pmjay_list is True, CarryItem(key="LIST_RESULT", source=listing_source)),
    ]
    return [item for applies, item in listed if applies]


def desk_questions(answers: "HouseholdAnswers", schemes: Sequence["SchemeAnswer"]) -> List[DeskQuestion]:
    because = {s.because for s in schemes}
    health_worker, listed = answers.is_asha_or_anganwadi_family, answers.on_pmjay_list
    asked: List[tuple[bool, DeskQuestion]] = [
        ("LIST_NOT_CHECKED" in because, "ARE_WE_LISTED"),
        (listed is False and not health_worker, "CHECK_LIST_AGAIN"),
        (listed is False and health_worker is True, "WHY_NOT_LISTED"),
        (health_worker is True, "HEALTH_WORKER_PROOF"),
        ("ANTYODAYA_FAMILY" in because, "ANTYODAYA_PMJAY_CARD"),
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
    if _still_possible(schemes, "PMJAY"):
        places.append(PlaceToGo(key="PMJAY_HELPLINE", link=PMJAY_HELPLINE))
    if _still_possible(schemes, "MJPJAY"):
        places += [
            PlaceToGo(key="AROGYAMITRA", link=MJPJAY_AROGYAMITRA),
            PlaceToGo(key="DISTRICT_COMMITTEE", link=MJPJAY_COMPLAINTS),
            PlaceToGo(key="STATE_COMMITTEE", link=MJPJAY_COMPLAINTS),
        ]
    return IfRefused(
        ask_in_writing=["REASON", "RULE_OR_LIST_USED", "WHAT_IS_MISSING", "WHERE_TO_COMPLAIN", "DATE"],
        rules_to_show=[RuleToShow(scheme=s.key, source=s.sources[0]) for s in schemes if s.outcome == "QUALIFIES"],
        where_to_go=places,
    )
