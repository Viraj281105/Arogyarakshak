"""
A few answers about a household in, one clear answer for each scheme out (plan items S3 and S7, ADR-068).

The result holds keys, not sentences: the apps have the wording in each language. Nothing here identifies a person, and
nothing is stored.
"""

from typing import List, Literal, Optional

from pydantic import BaseModel, Field

from schemesetu import rules
from schemesetu.desk_visit import CarryItem, DeskQuestion, IfRefused, carry_list, desk_questions, if_refused
from schemesetu.household_questions import QuestionKey, open_questions
from schemesetu.official_check import OFFICIAL_LIST_CHECK
from schemesetu.places import place_of
from schemesetu.thresholds import MJPJAY, PMJAY, RETRIEVED_ON, Citation

SchemeKey = Literal["PMJAY_FAMILY", "PMJAY_AGED_70", "MJPJAY_FAMILY"]
Step = Literal[
    "CHECK_OFFICIAL_LIST", "ASK_ABOUT_HEALTH_WORKER", "FIND_OUT_AGE", "SAY_STATE", "LOOK_FOR_RATION_CARD",
    "LOOK_AT_CARD_STATE", "ASK_WITHOUT_RATION_CARD", "ASK_LIVING_ELSEWHERE",
]
_STEPS: dict[rules.Because, Step] = {
    "LIST_NOT_CHECKED": "CHECK_OFFICIAL_LIST",
    "HEALTH_WORKER_NOT_KNOWN": "ASK_ABOUT_HEALTH_WORKER",
    "AGE_NOT_KNOWN": "FIND_OUT_AGE",
    "STATE_NOT_KNOWN": "SAY_STATE",
    "RATION_CARD_NOT_KNOWN": "LOOK_FOR_RATION_CARD",
    "CARD_STATE_NOT_KNOWN": "LOOK_AT_CARD_STATE",
    "NO_RATION_CARD": "ASK_WITHOUT_RATION_CARD",
    "CARD_BUT_LIVES_ELSEWHERE": "ASK_LIVING_ELSEWHERE",
}


class HouseholdAnswers(BaseModel):
    """What the person said. None means "I don't know" or "not asked yet"; both are treated the same way."""

    location_state: Optional[str] = Field(None, max_length=64, description="State the family lives in")
    has_maharashtra_ration_card: Optional[bool] = Field(None, description="The family has a ration card issued by Maharashtra")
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
    warning: Optional[Literal["TOLD_NOT_LISTED"]] = Field(None, description="Two of the answers do not fit together")
    sources: List[Citation]


class HouseholdCheck(BaseModel):
    schemes: List[SchemeAnswer]
    open_questions: List[QuestionKey] = Field(..., description="Questions whose answer can still change a result, first one first")
    carry: List[CarryItem]
    ask_at_desk: List[DeskQuestion]
    if_refused: IfRefused
    rules_read_on: str = Field(RETRIEVED_ON, description="Day the official sources were read")


def _answer(key: SchemeKey, name: str, ruling: rules.Ruling, sources: List[Citation]) -> SchemeAnswer:
    step = _STEPS.get(ruling.because)
    return SchemeAnswer(
        key=key, scheme_name=name, outcome=ruling.outcome, because=ruling.because, sources=sources, step=step,
        step_link=OFFICIAL_LIST_CHECK if step == "CHECK_OFFICIAL_LIST" else None,
    )


def _scheme_answers(answers: HouseholdAnswers) -> List[SchemeAnswer]:
    listing_source, aged_70_source = PMJAY.citations
    family = _answer(
        "PMJAY_FAMILY", PMJAY.scheme_name,
        rules.pmjay_family(answers.is_asha_or_anganwadi_family, answers.on_pmjay_list), [listing_source],
    )
    if family.because == "HEALTH_WORKER_FAMILY" and answers.on_pmjay_list is False:
        family.warning = "TOLD_NOT_LISTED"
    found = [family]
    aged_70 = rules.pmjay_aged_70(answers.has_member_aged_70_or_above)
    if aged_70.outcome != "DOES_NOT_QUALIFY":  # "nobody is 70" needs no card of its own
        found.append(_answer("PMJAY_AGED_70", PMJAY.scheme_name, aged_70, [aged_70_source]))
    found.append(_answer(
        "MJPJAY_FAMILY", MJPJAY.scheme_name,
        rules.mjpjay_family(place_of(answers.location_state), answers.has_maharashtra_ration_card), list(MJPJAY.citations),
    ))
    return found


def _outcomes(answers: HouseholdAnswers) -> tuple:
    return tuple((s.key, s.outcome) for s in _scheme_answers(answers))


def check_household(answers: HouseholdAnswers) -> HouseholdCheck:
    schemes = _scheme_answers(answers)
    return HouseholdCheck(
        schemes=schemes,
        open_questions=open_questions(answers, _outcomes),
        carry=carry_list(answers, schemes),
        ask_at_desk=desk_questions(answers, schemes),
        if_refused=if_refused(schemes),
    )
