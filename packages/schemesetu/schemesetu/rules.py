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
    "ON_OFFICIAL_LIST", "HEALTH_WORKER_FAMILY", "NO_ROUTE_FOR_FAMILY", "LIST_NOT_CHECKED", "HEALTH_WORKER_NOT_KNOWN",
    "MEMBER_AGED_70", "NO_MEMBER_AGED_70", "AGE_NOT_KNOWN",
    "MAHARASHTRA_FAMILY", "LIVES_ELSEWHERE", "STATE_NOT_KNOWN", "RATION_CARD_NOT_KNOWN", "CARD_STATE_NOT_KNOWN",
    "NO_RATION_CARD", "CARD_BUT_LIVES_ELSEWHERE",
]


class Ruling(NamedTuple):
    outcome: Outcome
    because: Because


def pmjay_family(health_worker: Optional[bool], on_list: Optional[bool]) -> Ruling:
    """AB PM-JAY for the whole family: on the official list, or a health worker's family (PIB 2116209)."""
    if on_list:
        return Ruling("QUALIFIES", "ON_OFFICIAL_LIST")
    if health_worker:
        return Ruling("QUALIFIES", "HEALTH_WORKER_FAMILY")
    if on_list is None:
        return Ruling("ONE_STEP", "LIST_NOT_CHECKED")
    if health_worker is None:
        return Ruling("ONE_STEP", "HEALTH_WORKER_NOT_KNOWN")
    return Ruling("DOES_NOT_QUALIFY", "NO_ROUTE_FOR_FAMILY")


def pmjay_aged_70(has_member: Optional[bool]) -> Ruling:
    """AB PM-JAY for a member aged 70 or above, irrespective of income (PIB 2053883)."""
    if has_member is None:
        return Ruling("ONE_STEP", "AGE_NOT_KNOWN")
    return Ruling("QUALIFIES", "MEMBER_AGED_70") if has_member else Ruling("DOES_NOT_QUALIFY", "NO_MEMBER_AGED_70")


def mjpjay_family(place: Optional[Place], ration_card: Optional[bool]) -> Ruling:
    """MJPJAY. The two cited portals restate one order differently: "all families in the state" (Jalna) and "all ration card
    holders" (Dharashiv). The order itself was not read, so the answer is certain only where both agree."""
    if place is None:
        return Ruling("ONE_STEP", "STATE_NOT_KNOWN")
    if place == "MAHARASHTRA":
        if ration_card:
            return Ruling("QUALIFIES", "MAHARASHTRA_FAMILY")
        return Ruling("ONE_STEP", "RATION_CARD_NOT_KNOWN" if ration_card is None else "NO_RATION_CARD")
    if ration_card is None:
        return Ruling("ONE_STEP", "CARD_STATE_NOT_KNOWN")
    return Ruling("ONE_STEP", "CARD_BUT_LIVES_ELSEWHERE") if ration_card else Ruling("DOES_NOT_QUALIFY", "LIVES_ELSEWHERE")
