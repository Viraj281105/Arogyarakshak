"""Only questions whose answer can still change a result are asked, one after another (ADR-068)."""

from itertools import product

import pytest

from schemesetu.household import HouseholdAnswers, _scheme_answers, check_household

ANTYODAYA = "has_antyodaya_ration_card"  # asked only once the state and the ration card are known to be from Maharashtra
ALL = [
    "location_state", "has_maharashtra_ration_card", "in_maharashtra_special_group", "has_member_aged_70_or_above",
    "is_asha_or_anganwadi_family", "on_pmjay_list",
]


def asked(**answers):
    return check_household(HouseholdAnswers(**answers)).open_questions


def test_at_the_start_everything_is_open_in_a_fixed_order():
    assert asked() == ALL


def test_a_listed_family_is_not_asked_about_health_workers():
    assert "is_asha_or_anganwadi_family" not in asked(on_pmjay_list=True)


def test_a_health_worker_family_is_not_asked_about_the_list():
    assert "on_pmjay_list" not in asked(is_asha_or_anganwadi_family=True)


def test_a_member_of_70_does_not_end_the_questions_for_the_rest_of_the_family():
    left = asked(has_member_aged_70_or_above=True)
    assert "on_pmjay_list" in left and "is_asha_or_anganwadi_family" in left


def test_an_unreadable_state_is_asked_again():
    assert asked(location_state="Baramati side")[0] == "location_state"


def test_a_family_in_maharashtra_with_a_card_is_not_asked_about_special_groups():
    assert "in_maharashtra_special_group" not in asked(location_state="Maharashtra", has_maharashtra_ration_card=True)
    assert "in_maharashtra_special_group" in asked(location_state="Goa", has_maharashtra_ration_card=False)


@pytest.mark.parametrize("state", ["Maharashtra", "Goa", "West Bengal", None])
def test_a_question_whose_answer_changes_a_result_is_always_open(state):
    for values in product((True, False, None), repeat=6):
        a = HouseholdAnswers(location_state=state, **dict(zip([*ALL[1:], ANTYODAYA], values)))
        check = check_household(a)
        now = [(s.key, s.outcome) for s in check.schemes]
        for fact in [*ALL, ANTYODAYA]:
            if getattr(a, fact) is not None:
                assert fact not in check.open_questions
                continue
            answers = ("Maharashtra", "Goa", "West Bengal") if fact == "location_state" else (True, False)
            changes = any(
                [(s.key, s.outcome) for s in _scheme_answers(a.model_copy(update={fact: x}))] != now for x in answers
            )
            if changes and fact == ANTYODAYA and not (state == "Maharashtra" and a.has_maharashtra_ration_card):
                assert {"location_state", "has_maharashtra_ration_card"} & set(check.open_questions), a  # one of these comes first
            elif changes:
                assert fact in check.open_questions, (a, fact)


STEPS_OUTSIDE_THE_APP = ("NO_RATION_CARD", "CARD_BUT_LIVES_ELSEWHERE", "STATE_NOT_TAKING_PART")


def test_every_way_through_ends_and_at_the_end_nothing_is_left_unasked():
    """Each next question is answered in every way; there are never more than six."""
    def walk(answers, depth):
        check = check_household(HouseholdAnswers(**answers))
        if not check.open_questions:
            assert all(s.outcome != "ONE_STEP" or s.because in STEPS_OUTSIDE_THE_APP for s in check.schemes)
            return
        assert depth < 6
        key = check.open_questions[0]
        for x in ("Maharashtra", "Goa", "West Bengal") if key == "location_state" else (True, False):
            walk({**answers, key: x}, depth + 1)
    walk({}, 0)
