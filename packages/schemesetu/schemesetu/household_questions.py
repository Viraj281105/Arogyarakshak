"""
Which questions are still worth asking (ADR-068, the pattern of ADR-060).

There is no second copy of the rules here: every possible set of answers goes through the rules, and a question is open only
when changing its answer alone changes a result.
"""

from itertools import product
from typing import TYPE_CHECKING, Callable, Dict, List, Literal

from schemesetu.places import place_of

if TYPE_CHECKING:
    from schemesetu.household import HouseholdAnswers

QuestionKey = Literal[
    "location_state", "has_maharashtra_ration_card", "in_maharashtra_special_group", "has_member_aged_70_or_above",
    "is_asha_or_anganwadi_family", "on_pmjay_list",
]
# In the order to ask them. Three states stand for all: Maharashtra, one that has only PM-JAY, and one that does not take part in it.
_ANSWERS: Dict[QuestionKey, tuple] = {
    "location_state": ("Maharashtra", "Goa", "West Bengal"),
    "has_maharashtra_ration_card": (True, False),
    "in_maharashtra_special_group": (True, False),
    "has_member_aged_70_or_above": (True, False),
    "is_asha_or_anganwadi_family": (True, False),
    "on_pmjay_list": (True, False),
}


def _is_unknown(answers: "HouseholdAnswers", key: QuestionKey) -> bool:
    return place_of(answers.location_state) is None if key == "location_state" else getattr(answers, key) is None


def open_questions(answers: "HouseholdAnswers", outcomes: Callable[["HouseholdAnswers"], tuple]) -> List[QuestionKey]:
    unknown = [key for key in _ANSWERS if _is_unknown(answers, key)]
    results = {
        given: outcomes(answers.model_copy(update=dict(zip(unknown, given))))
        for given in product(*(_ANSWERS[key] for key in unknown))
    }
    questions: List[QuestionKey] = []
    for i, key in enumerate(unknown):
        by_the_rest: Dict[tuple, tuple] = {}
        if any(by_the_rest.setdefault(g[:i] + g[i + 1:], result) != result for g, result in results.items()):
            questions.append(key)
    return questions
