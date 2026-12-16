"""PM-JAY: age 70+ and ASHA/Anganwadi families qualify on the cited sources, so both are asked (plan item S1)."""

from schemesetu.agent import EligibilityRequest, check_eligibility
from schemesetu.reasoning_agent import reason_about_eligibility
from schemesetu.transition_adviser import advise_transition

SENIOR = "family_member_aged_70_or_above"
WORKER = "asha_anganwadi_family"


def intake(**facts):
    return EligibilityRequest(income=900000, location_state="Karnataka", medical_need="Knee replacement", **facts)


def pmjay(**facts):
    return next(r for r in check_eligibility(intake(**facts)) if r.scheme_name.startswith("PMJAY"))


def test_a_member_aged_70_or_above_is_eligible_whatever_the_income():
    result = pmjay(has_member_aged_70_or_above=True)
    assert result.estimated_eligibility == "eligible"
    assert result.criteria_evaluated == [SENIOR]
    assert result.is_provisional is True


def test_the_senior_answer_is_about_that_member_not_the_whole_family():
    assert "that member" in pmjay(has_member_aged_70_or_above=True).reason


def test_an_asha_or_anganwadi_family_is_eligible():
    result = pmjay(is_asha_or_anganwadi_family=True)
    assert result.estimated_eligibility == "eligible"
    assert result.criteria_evaluated == [WORKER]


def test_both_answers_no_is_still_ambiguous_because_listing_can_apply():
    result = pmjay(has_member_aged_70_or_above=False, is_asha_or_anganwadi_family=False)
    assert result.estimated_eligibility == "ambiguous"
    assert result.criteria_evaluated == []
    assert len([c for c in result.criteria_not_evaluated if "70" in c or "ASHA" in c]) == 0
    assert any("SECC-2011" in c for c in result.criteria_not_evaluated)


def test_unanswered_questions_stay_listed_as_not_checked():
    result = pmjay()
    assert result.estimated_eligibility == "ambiguous"
    assert any("70" in c for c in result.criteria_not_evaluated)
    assert any("ASHA" in c for c in result.criteria_not_evaluated)
    assert "not answered" in result.reason


def test_the_reasoning_trace_shows_both_questions_and_the_answers():
    trace = reason_about_eligibility(intake(has_member_aged_70_or_above=True, is_asha_or_anganwadi_family=False))
    steps = {s.criterion: s for s in trace.reasoning_trace}
    assert (steps[SENIOR].applicant_value, steps[SENIOR].satisfied) == ("Yes", True)
    assert (steps[WORKER].applicant_value, steps[WORKER].satisfied) == ("No", False)
    assert SENIOR in trace.criteria_considered and WORKER in trace.criteria_considered


def test_an_unanswered_question_is_not_decided_in_the_trace():
    steps = {s.criterion: s for s in reason_about_eligibility(intake()).reasoning_trace}
    assert steps[SENIOR].applicant_value == "not answered" and steps[SENIOR].satisfied is None


def test_turning_70_shows_as_gaining_pmjay():
    advice = advise_transition(intake(has_member_aged_70_or_above=False), intake(has_member_aged_70_or_above=True))
    assert advice.transition_detected is True
    assert "PMJAY" in advice.to_schemes
