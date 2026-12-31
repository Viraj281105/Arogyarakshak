"""
The scheme rules, each as one small function with three possible outcomes (ADR-068).

Every rule restates a source cited in `schemesetu.thresholds`; nothing here is a rule of our own. An argument that is None
is a fact the person does not know, and never counts for or against them: an outcome is only certain when no answer to the
unknown fact could change it.
"""

from typing import Literal, NamedTuple, Optional

from schemesetu.places import Place

Outcome = Literal["QUALIFIES", "DOES_NOT_QUALIFY", "ONE_STEP"]
Because = Literal[
    "ON_OFFICIAL_LIST", "HEALTH_WORKER_FAMILY", "ANTYODAYA_FAMILY", "NO_ROUTE_FOR_FAMILY", "LIST_NOT_CHECKED",
    "HEALTH_WORKER_NOT_KNOWN", "ANTYODAYA_NOT_KNOWN",
    "MEMBER_AGED_70", "NO_MEMBER_AGED_70", "AGE_NOT_KNOWN", "PMJAY_STATE_NOT_KNOWN", "STATE_NOT_TAKING_PART",
    "MAHARASHTRA_FAMILY", "MAHARASHTRA_SPECIAL_GROUP", "LIVES_ELSEWHERE", "STATE_NOT_KNOWN", "RATION_CARD_NOT_KNOWN", "CARD_STATE_NOT_KNOWN",
    "NO_RATION_CARD", "CARD_BUT_LIVES_ELSEWHERE", "SPECIAL_GROUP_NOT_KNOWN",
]


class Ruling(NamedTuple):
    outcome: Outcome
    because: Because


def pmjay_where_it_runs(ruling: Ruling, state_takes_part: Optional[bool]) -> Ruling:
    """A yes for AB PM-JAY holds only where the state takes part. One state does not, says the FAQ on the card for people of 70
    (page 5, question 23): "this state has not participated in PMJAY thus far, so your card cannot be made as of now"."""
    if ruling.outcome != "QUALIFIES" or state_takes_part:
        return ruling
    return Ruling("ONE_STEP", "PMJAY_STATE_NOT_KNOWN" if state_takes_part is None else "STATE_NOT_TAKING_PART")


def antyodaya_in_maharashtra(place: Optional[Place], ration_card: Optional[bool], antyodaya: Optional[bool]) -> Optional[bool]:
    """A family in Maharashtra whose ration card from there is an Antyodaya card. One "no" is enough for a no."""
    facts = (None if place is None else place == "MAHARASHTRA", ration_card, antyodaya)
    return False if False in facts else None if None in facts else True


def pmjay_family(health_worker: Optional[bool], on_list: Optional[bool], antyodaya: Optional[bool]) -> Ruling:
    """AB PM-JAY for the whole family: on the official list, a health worker's family (PIB 2116209), or in Maharashtra a family
    of the Antyodaya food scheme (order of 28 July 2023, page 3, AB PM-JAY column; ADR-082). The last comes from
    `antyodaya_in_maharashtra`, because no source says it for another state."""
    if on_list:
        return Ruling("QUALIFIES", "ON_OFFICIAL_LIST")
    if health_worker:
        return Ruling("QUALIFIES", "HEALTH_WORKER_FAMILY")
    if antyodaya:
        return Ruling("QUALIFIES", "ANTYODAYA_FAMILY")
    if on_list is None:
        return Ruling("ONE_STEP", "LIST_NOT_CHECKED")
    if health_worker is None:
        return Ruling("ONE_STEP", "HEALTH_WORKER_NOT_KNOWN")
    if antyodaya is None:
        return Ruling("ONE_STEP", "ANTYODAYA_NOT_KNOWN")
    return Ruling("DOES_NOT_QUALIFY", "NO_ROUTE_FOR_FAMILY")


def pmjay_aged_70(has_member: Optional[bool]) -> Ruling:
    """AB PM-JAY for a member aged 70 or above, irrespective of income (PIB 2053883; FAQ, page 1, questions 1 and 3)."""
    if has_member is None:
        return Ruling("ONE_STEP", "AGE_NOT_KNOWN")
    return Ruling("QUALIFIES", "MEMBER_AGED_70") if has_member else Ruling("DOES_NOT_QUALIFY", "NO_MEMBER_AGED_70")


def mjpjay_family(place: Optional[Place], ration_card: Optional[bool], special_group: Optional[bool]) -> Ruling:
    """MJPJAY, from the order of 28 July 2023 (ADR-073).

    Page 2, clause 1(6): every family in the state with a ration card, and every family with a domicile certificate. Page 3 names
    every colour of card, so the colour does not matter here. It also names families without any card, who show a domicile certificate or
    one from the tahsildar: that is their one step. Page 3, group C: people in some institutions, journalists and registered
    construction workers, wherever they live. Whether a family with a card that lives in another state is covered, it does not say.
    """
    if place == "MAHARASHTRA" and ration_card:
        return Ruling("QUALIFIES", "MAHARASHTRA_FAMILY")
    if special_group:
        return Ruling("QUALIFIES", "MAHARASHTRA_SPECIAL_GROUP")
    if place is None:
        return Ruling("ONE_STEP", "STATE_NOT_KNOWN")
    if place == "MAHARASHTRA":
        return Ruling("ONE_STEP", "RATION_CARD_NOT_KNOWN" if ration_card is None else "NO_RATION_CARD")
    if ration_card is None:
        return Ruling("ONE_STEP", "CARD_STATE_NOT_KNOWN")
    if ration_card:
        return Ruling("ONE_STEP", "CARD_BUT_LIVES_ELSEWHERE")
    if special_group is None:
        return Ruling("ONE_STEP", "SPECIAL_GROUP_NOT_KNOWN")
    return Ruling("DOES_NOT_QUALIFY", "LIVES_ELSEWHERE")
