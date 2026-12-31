"""An Antyodaya ration card decides AB PM-JAY in Maharashtra (plan item S3, ADR-082; order of 28 July 2023, page 3)."""

import pytest

from schemesetu.agent import EligibilityRequest, check_eligibility
from schemesetu.household import HouseholdAnswers, check_household
from schemesetu.reasoning_agent import reason_about_eligibility

IN_MAHARASHTRA = {"location_state": "Maharashtra", "has_maharashtra_ration_card": True}
NO_OTHER_WAY = {"on_pmjay_list": False, "is_asha_or_anganwadi_family": False}


def check(**answers):
    return check_household(HouseholdAnswers(**answers))


def family(**answers):
    return next(s for s in check(**answers).schemes if s.key == "PMJAY_FAMILY")


def test_an_antyodaya_family_in_maharashtra_is_covered_by_pmjay():
    answer = family(**IN_MAHARASHTRA, has_antyodaya_ration_card=True)
    assert (answer.outcome, answer.because, answer.step) == ("QUALIFIES", "ANTYODAYA_FAMILY", None)
    assert answer.sources[0].url.startswith("https://gr.maharashtra.gov.in/") and answer.sources[0].pages == "3"


def test_told_not_on_the_list_it_keeps_its_answer_and_is_warned():
    """Until ADR-082 this family heard "you do not qualify"."""
    answer = family(**IN_MAHARASHTRA, **NO_OTHER_WAY, has_antyodaya_ration_card=True)
    assert (answer.outcome, answer.warning) == ("QUALIFIES", "TOLD_NOT_LISTED")


def test_while_the_kind_of_card_is_not_known_nobody_hears_a_no():
    answer = family(**IN_MAHARASHTRA, **NO_OTHER_WAY)
    assert (answer.outcome, answer.because, answer.step) == ("ONE_STEP", "ANTYODAYA_NOT_KNOWN", "LOOK_FOR_ANTYODAYA")
    assert family(**IN_MAHARASHTRA, **NO_OTHER_WAY, has_antyodaya_ration_card=False).outcome == "DOES_NOT_QUALIFY"


@pytest.mark.parametrize("answers", [
    {"location_state": "Goa", "has_maharashtra_ration_card": True},  # the order speaks of families in the state
    {"location_state": "Maharashtra", "has_maharashtra_ration_card": False},
])
def test_the_card_decides_nothing_elsewhere_or_without_a_ration_card_from_the_state(answers):
    assert family(**answers, **NO_OTHER_WAY, has_antyodaya_ration_card=True).outcome == "DOES_NOT_QUALIFY"
    assert family(**answers, **NO_OTHER_WAY).outcome == "DOES_NOT_QUALIFY"


def test_it_is_asked_only_after_the_state_and_the_ration_card():
    key = "has_antyodaya_ration_card"
    assert key not in check().open_questions
    assert key not in check(location_state="Maharashtra").open_questions
    assert key not in check(location_state="Goa", has_maharashtra_ration_card=True).open_questions
    assert check(**IN_MAHARASHTRA).open_questions[0] == key
    assert key not in check(**IN_MAHARASHTRA, on_pmjay_list=True).open_questions


def test_with_the_card_nothing_more_is_asked_about_the_list():
    assert check(**IN_MAHARASHTRA, has_antyodaya_ration_card=True).open_questions == ["has_member_aged_70_or_above"]


def test_the_family_is_told_it_is_in_one_scheme_only_and_asks_for_its_card():
    found = check(**IN_MAHARASHTRA, has_antyodaya_ration_card=True)
    assert next(s for s in found.schemes if s.key == "MJPJAY_FAMILY").warning == "PMJAY_CHECKED_FIRST"
    assert "ANTYODAYA_PMJAY_CARD" in found.ask_at_desk
    assert found.if_refused.rules_to_show[0].source.pages == "3"
    assert "ANTYODAYA_PMJAY_CARD" not in check(**IN_MAHARASHTRA, has_antyodaya_ration_card=False).ask_at_desk


def older(**facts):
    return EligibilityRequest(income=1, location_state="Maharashtra", medical_need="", maharashtra_ration_card="yes", **facts)


def test_the_older_check_says_the_same():
    result = check_eligibility(older(antyodaya_ration_card="yes"))[0]
    assert result.estimated_eligibility == "eligible" and result.criteria_evaluated == ["antyodaya_ration_card"]
    assert "Antyodaya" in result.reason and any(c.pages == "3" for c in result.sources)
    no = {"on_pmjay_list": "no", "is_asha_or_anganwadi_family": False, "has_member_aged_70_or_above": False}
    unknown = check_eligibility(older(**no))[0]
    assert unknown.estimated_eligibility == "ambiguous" and "Antyodaya" in unknown.reason
    assert any("Antyodaya" in c for c in unknown.criteria_not_evaluated)
    refused = check_eligibility(older(**no, antyodaya_ration_card="no"))[0]
    assert refused.estimated_eligibility == "ineligible" and "antyodaya_ration_card" in refused.criteria_evaluated
    assert "covered too" not in refused.reason


def test_the_trace_shows_the_answer_only_when_it_was_asked():
    def trace(**facts):
        return {s.criterion: (s.applicant_value, s.satisfied) for s in reason_about_eligibility(older(**facts)).reasoning_trace}
    assert trace(antyodaya_ration_card="yes")["antyodaya_ration_card"] == ("Yes", True)
    assert "antyodaya_ration_card" not in trace()
