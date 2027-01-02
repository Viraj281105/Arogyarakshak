"""
A few answers about a household in, one clear answer for each scheme out (plan items S3 and S7, ADR-068).

The result holds keys, not sentences: the apps have the wording in each language. Nothing here identifies a person, and
nothing is stored.
"""

from datetime import date
from typing import List, Literal, Optional

from pydantic import BaseModel, Field

from schemesetu import rules
from schemesetu.desk_visit import CarryItem, DeskQuestion, IfRefused, carry_list, desk_questions, if_refused
from schemesetu.household_questions import QuestionKey, open_questions
from schemesetu.official_check import OFFICIAL_LIST_CHECK
from schemesetu.places import place_of, takes_part_in_pmjay
from schemesetu.source_pages import as_of
from schemesetu.source_words import with_words
from schemesetu.thresholds import MJPJAY, PMJAY, PMJAY_ANTYODAYA, PMJAY_STATE_NOT_IN, RETRIEVED_ON, Citation

SchemeKey = Literal["PMJAY_FAMILY", "PMJAY_AGED_70", "MJPJAY_FAMILY"]
Step = Literal[
    "CHECK_OFFICIAL_LIST", "ASK_ABOUT_HEALTH_WORKER", "FIND_OUT_AGE", "SAY_STATE", "LOOK_FOR_RATION_CARD",
    "LOOK_AT_CARD_STATE", "BRING_DOMICILE_CERTIFICATE", "ASK_LIVING_ELSEWHERE", "ASK_ABOUT_SPECIAL_GROUP",
    "ASK_WHETHER_STATE_TAKES_PART", "LOOK_FOR_ANTYODAYA",
]
_STEPS: dict[rules.Because, Step] = {
    "LIST_NOT_CHECKED": "CHECK_OFFICIAL_LIST",
    "HEALTH_WORKER_NOT_KNOWN": "ASK_ABOUT_HEALTH_WORKER",
    "ANTYODAYA_NOT_KNOWN": "LOOK_FOR_ANTYODAYA",
    "AGE_NOT_KNOWN": "FIND_OUT_AGE",
    "STATE_NOT_KNOWN": "SAY_STATE",
    "RATION_CARD_NOT_KNOWN": "LOOK_FOR_RATION_CARD",
    "CARD_STATE_NOT_KNOWN": "LOOK_AT_CARD_STATE",
    "NO_RATION_CARD": "BRING_DOMICILE_CERTIFICATE",
    "CARD_BUT_LIVES_ELSEWHERE": "ASK_LIVING_ELSEWHERE",
    "SPECIAL_GROUP_NOT_KNOWN": "ASK_ABOUT_SPECIAL_GROUP",
    "PMJAY_STATE_NOT_KNOWN": "SAY_STATE",
    "STATE_NOT_TAKING_PART": "ASK_WHETHER_STATE_TAKES_PART",
}
_STEP_LINKS: dict[Step, Citation] = {
    "CHECK_OFFICIAL_LIST": OFFICIAL_LIST_CHECK, "ASK_WHETHER_STATE_TAKES_PART": PMJAY_STATE_NOT_IN,
}


class HouseholdAnswers(BaseModel):
    """What the person said. None means "I don't know" or "not asked yet"; both are treated the same way."""

    location_state: Optional[str] = Field(None, max_length=64, description="State the family lives in")
    has_maharashtra_ration_card: Optional[bool] = Field(None, description="The family has a ration card issued by Maharashtra")
    has_antyodaya_ration_card: Optional[bool] = Field(
        None, description="That ration card is an Antyodaya card. Counts only for a family that lives in Maharashtra"
    )
    in_maharashtra_special_group: Optional[bool] = Field(
        None,
        description="Someone lives in a Maharashtra ashram school, orphanage, women's home or old-age home that the government runs "
        "or recognises, is a journalist recognised by the state information office, or is a construction worker registered there",
    )
    has_member_aged_70_or_above: Optional[bool] = Field(None, description="A family member is aged 70 or above")
    is_asha_or_anganwadi_family: Optional[bool] = Field(
        None, description="A family member is an ASHA, Anganwadi Worker or Anganwadi Helper"
    )
    on_pmjay_list: Optional[bool] = Field(
        None, description="What the official PM-JAY check or a hospital help desk said: the family is on the list, or it is not"
    )


class SchemeAnswer(BaseModel):
    key: SchemeKey
    scheme_name: str
    outcome: rules.Outcome
    because: rules.Because
    step: Optional[Step] = Field(None, description="The one step that can decide it. Set exactly when the outcome is ONE_STEP")
    step_link: Optional[Citation] = Field(None, description="The official check for that step, where a source for it is recorded")
    warning: Optional[Literal["TOLD_NOT_LISTED", "CHOOSE_ONE_SCHEME", "PMJAY_CHECKED_FIRST"]] = Field(
        None,
        description="TOLD_NOT_LISTED: two of the answers do not fit together. CHOOSE_ONE_SCHEME: who has another government health "
        "scheme must give one up, for good. PMJAY_CHECKED_FIRST: the family fits both schemes, but is only ever in one of them",
    )
    sources: List[Citation]


class HouseholdCheck(BaseModel):
    schemes: List[SchemeAnswer]
    open_questions: List[QuestionKey] = Field(..., description="Questions whose answer can still change a result, first one first")
    carry: List[CarryItem]
    ask_at_desk: List[DeskQuestion]
    if_refused: IfRefused
    rules_read_on: str = Field(RETRIEVED_ON, description="Earliest day on which one of the official sources was read")


def _answer(key: SchemeKey, name: str, ruling: rules.Ruling, sources: List[Citation]) -> SchemeAnswer:
    step = _STEPS.get(ruling.because)
    return SchemeAnswer(
        key=key, scheme_name=name, outcome=ruling.outcome, because=ruling.because, sources=sources, step=step,
        step_link=_STEP_LINKS.get(step) if step else None,
    )


def _scheme_answers(answers: HouseholdAnswers) -> List[SchemeAnswer]:
    listing_source, aged_70_source, senior_card_faq = PMJAY.citations
    takes_part, place = takes_part_in_pmjay(answers.location_state), place_of(answers.location_state)
    antyodaya = rules.antyodaya_in_maharashtra(place, answers.has_maharashtra_ration_card, answers.has_antyodaya_ration_card)
    ruling = rules.pmjay_family(answers.is_asha_or_anganwadi_family, answers.on_pmjay_list, antyodaya)
    # The source that decides comes first: it is also the rule to show after a refusal.
    family_sources = {"ANTYODAYA_FAMILY": [PMJAY_ANTYODAYA], "ANTYODAYA_NOT_KNOWN": [listing_source, PMJAY_ANTYODAYA]}
    family = _answer(
        "PMJAY_FAMILY", PMJAY.scheme_name, rules.pmjay_where_it_runs(ruling, takes_part),
        family_sources.get(ruling.because, [listing_source]),
    )
    if family.because in ("HEALTH_WORKER_FAMILY", "ANTYODAYA_FAMILY") and answers.on_pmjay_list is False:
        family.warning = "TOLD_NOT_LISTED"
    found = [family]
    aged_70 = rules.pmjay_where_it_runs(rules.pmjay_aged_70(answers.has_member_aged_70_or_above), takes_part)
    if aged_70.outcome != "DOES_NOT_QUALIFY":  # "nobody is 70" needs no card of its own
        senior = _answer("PMJAY_AGED_70", PMJAY.scheme_name, aged_70, [aged_70_source, senior_card_faq])
        if aged_70.outcome == "QUALIFIES":
            senior.warning = "CHOOSE_ONE_SCHEME"
        found.append(senior)
    mjpjay = rules.mjpjay_family(place, answers.has_maharashtra_ration_card, answers.in_maharashtra_special_group)
    state_scheme = _answer("MJPJAY_FAMILY", MJPJAY.scheme_name, mjpjay, list(MJPJAY.citations))
    # The order: a family is checked for AB PM-JAY first (page 3, note 2) and is never in both schemes (page 4, clause 3).
    if family.outcome == "QUALIFIES" and mjpjay.outcome != "DOES_NOT_QUALIFY":
        state_scheme.warning = "PMJAY_CHECKED_FIRST"
    found.append(state_scheme)
    return found


def _outcomes(answers: HouseholdAnswers) -> tuple:
    return tuple((s.key, s.outcome) for s in _scheme_answers(answers))


def _dated(check: HouseholdCheck, today: date) -> HouseholdCheck:
    """Every source named in the answer, with what is known about its page today. Only the sources of the answers bring their words."""
    for scheme in check.schemes:
        scheme.sources = [with_words(as_of(source, today)) for source in scheme.sources]
        scheme.step_link = as_of(scheme.step_link, today) if scheme.step_link else None
    for item in check.carry + check.if_refused.rules_to_show:
        item.source = as_of(item.source, today)
    for place in check.if_refused.where_to_go:
        place.link = as_of(place.link, today) if place.link else None
    return check


def check_household(answers: HouseholdAnswers, today: Optional[date] = None) -> HouseholdCheck:
    schemes = _scheme_answers(answers)
    check = HouseholdCheck(
        schemes=schemes,
        open_questions=open_questions(answers, _outcomes),
        carry=carry_list(answers, schemes),
        ask_at_desk=desk_questions(answers, schemes),
        if_refused=if_refused(schemes),
    )
    return _dated(check, today or date.today())
