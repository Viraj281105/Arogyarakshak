"""Invented households against the cited rules (plan item S3, ADR-068). No answer may be wrongly certain."""

from itertools import product

import pytest

from schemesetu.agent import EligibilityRequest, check_eligibility
from schemesetu.household import HouseholdAnswers, check_household
from schemesetu.reasoning_agent import reason_about_eligibility

FAMILY, SENIOR, STATE_SCHEME = "PMJAY_FAMILY", "PMJAY_AGED_70", "MJPJAY_FAMILY"
YES_NO_UNKNOWN = (True, False, None)


def outcomes(**answers):
    return {s.key: (s.outcome, s.because) for s in check_household(HouseholdAnswers(**answers)).schemes}


# state, Maharashtra ration card, aged 70, health worker, on the list -> family, aged 70, Maharashtra scheme
# Q: qualifies, N: does not qualify, S: one step can decide, -: not shown
PROFILES = [
    ("nothing answered", None, None, None, None, None, "S", "S", "S"),
    ("Pune family, card, nobody listed", "Maharashtra", True, False, False, False, "N", "-", "Q"),
    ("Nagpur family with a grandmother of 74", "Maharashtra", True, True, False, None, "S", "Q", "Q"),
    ("grandmother of 74, family told it is not on the list", "Goa", False, True, False, False, "N", "Q", "N"),
    ("ASHA worker in Bihar", "Bihar", False, False, True, None, "Q", "-", "N"),
    ("listed family in Kerala", "Kerala", False, False, False, True, "Q", "-", "N"),
    ("Karnataka, no route at all", "Karnataka", False, False, False, False, "N", "-", "N"),
    ("Karnataka, list never checked", "Karnataka", False, False, False, None, "S", "-", "N"),
    ("told not listed, does not know about a health worker", "Assam", False, False, None, False, "S", "-", "N"),
    ("told not listed, nobody knows the oldest member's age", "Assam", False, None, False, False, "N", "S", "N"),
    # Contradictory or unusual answers.
    ("ASHA family that was told it is not on the list", "Bihar", False, False, True, False, "Q", "-", "N"),
    ("lives in Gujarat, ration card from Maharashtra", "Gujarat", True, False, False, False, "N", "-", "S"),
    ("lives in Maharashtra, no ration card from there", "Maharashtra", False, False, False, False, "N", "-", "S"),
    ("lives in Maharashtra, does not know about a card", "Maharashtra", None, False, False, False, "N", "-", "S"),
    ("lives in Delhi, does not know which state gave the card", "Delhi", None, False, False, False, "N", "-", "S"),
    ("a state nobody can read", "Baramati side", True, False, False, False, "N", "-", "S"),
    ("everything yes", "Maharashtra", True, True, True, True, "Q", "Q", "Q"),
]
LETTER = {"QUALIFIES": "Q", "DOES_NOT_QUALIFY": "N", "ONE_STEP": "S"}


@pytest.mark.parametrize("name,state,card,senior,worker,listed,family,aged,mjpjay", PROFILES, ids=[p[0] for p in PROFILES])
def test_each_household_gets_the_answer_the_rules_give(name, state, card, senior, worker, listed, family, aged, mjpjay):
    found = outcomes(
        location_state=state, has_maharashtra_ration_card=card, has_member_aged_70_or_above=senior,
        is_asha_or_anganwadi_family=worker, on_pmjay_list=listed,
    )
    shown = {key: LETTER[found[key][0]] if key in found else "-" for key in (FAMILY, SENIOR, STATE_SCHEME)}
    assert shown == {FAMILY: family, SENIOR: aged, STATE_SCHEME: mjpjay}


def every_household():
    for state, card, senior, worker, listed in product(("Maharashtra", "Goa", None), *[YES_NO_UNKNOWN] * 4):
        yield HouseholdAnswers(
            location_state=state, has_maharashtra_ration_card=card, has_member_aged_70_or_above=senior,
            is_asha_or_anganwadi_family=worker, on_pmjay_list=listed,
        )


def test_no_household_is_told_something_the_cited_rules_do_not_say():
    """The rules written out a second time, straight from the citations, for all 243 households."""
    for a in every_household():
        got = {s.key: s.outcome for s in check_household(a).schemes}
        covered = a.is_asha_or_anganwadi_family is True or a.on_pmjay_list is True
        ruled_out = a.is_asha_or_anganwadi_family is False and a.on_pmjay_list is False
        assert (got[FAMILY] == "QUALIFIES") == covered, a
        assert (got[FAMILY] == "DOES_NOT_QUALIFY") == ruled_out, a
        assert (got.get(SENIOR) == "QUALIFIES") == (a.has_member_aged_70_or_above is True), a
        both = a.location_state == "Maharashtra" and a.has_maharashtra_ration_card is True
        neither = a.location_state == "Goa" and a.has_maharashtra_ration_card is False
        assert (got[STATE_SCHEME] == "QUALIFIES") == both, a
        assert (got[STATE_SCHEME] == "DOES_NOT_QUALIFY") == neither, a


FACTS = ("location_state", "has_maharashtra_ration_card", "has_member_aged_70_or_above", "is_asha_or_anganwadi_family", "on_pmjay_list")


def test_an_unknown_answer_never_counts_for_or_against():
    """What is certain while a fact is unknown stays the same whichever answer that fact turns out to have."""
    for a in every_household():
        sure = {s.key: s.outcome for s in check_household(a).schemes if s.outcome != "ONE_STEP"}
        for fact in FACTS:
            if getattr(a, fact) is not None:
                continue
            for answer in ("Maharashtra", "Goa") if fact == "location_state" else (True, False):
                later = {s.key: s.outcome for s in check_household(a.model_copy(update={fact: answer})).schemes}
                assert {key: later[key] for key in sure} == sure, (a, fact, answer)


def test_every_unclear_answer_names_its_step_and_only_those_do():
    for a in every_household():
        for s in check_household(a).schemes:
            assert (s.step is not None) == (s.outcome == "ONE_STEP"), (a, s)
            assert s.because and s.sources, (a, s)


def test_the_official_list_check_carries_its_link():
    family = next(s for s in check_household(HouseholdAnswers()).schemes if s.key == FAMILY)
    assert family.step == "CHECK_OFFICIAL_LIST"
    assert family.step_link.url == "https://beneficiary.nha.gov.in"


def test_income_category_and_illness_are_not_even_accepted():
    assert set(HouseholdAnswers.model_fields) == set(FACTS)


def test_a_health_worker_family_told_it_is_not_listed_keeps_its_answer_and_is_warned():
    family = next(
        s for s in check_household(HouseholdAnswers(is_asha_or_anganwadi_family=True, on_pmjay_list=False)).schemes
        if s.key == FAMILY
    )
    assert (family.outcome, family.because) == ("QUALIFIES", "HEALTH_WORKER_FAMILY")
    assert family.warning == "TOLD_NOT_LISTED"


@pytest.mark.parametrize("text", ["Maharashtra", " mh ", "महाराष्ट्र", "Maharastra", "Mumbai"])
def test_known_ways_to_write_maharashtra(text):
    assert outcomes(location_state=text, has_maharashtra_ration_card=True)[STATE_SCHEME][0] == "QUALIFIES"


@pytest.mark.parametrize("text", ["", "   ", "Aurangabad", "India", "not Maharashtra", "Maharashtra or Goa", "x" * 64])
def test_a_place_that_is_not_clearly_one_state_decides_nothing(text):
    """There is an Aurangabad in Bihar too."""
    for card in YES_NO_UNKNOWN:
        assert outcomes(location_state=text, has_maharashtra_ration_card=card)[STATE_SCHEME] == ("ONE_STEP", "STATE_NOT_KNOWN")


def test_the_detailed_rule_check_never_contradicts_the_household_check():
    """Both screens stand on one page; the older one gets the same answers."""
    said = {"eligible": "QUALIFIES", "ineligible": "DOES_NOT_QUALIFY", "ambiguous": "ONE_STEP"}
    word = {True: "yes", False: "no", None: "not_sure"}
    for a in every_household():
        new = {s.key: s.outcome for s in check_household(a).schemes}
        old = {
            r.scheme_name.split(" ")[0]: said[r.estimated_eligibility]
            for r in check_eligibility(EligibilityRequest(
                income=1, location_state=a.location_state or "", medical_need="", on_pmjay_list=word[a.on_pmjay_list],
                has_member_aged_70_or_above=a.has_member_aged_70_or_above,
                is_asha_or_anganwadi_family=a.is_asha_or_anganwadi_family,
                maharashtra_ration_card=word[a.has_maharashtra_ration_card],
            ))
        }
        assert old["MJPJAY"] == new[STATE_SCHEME], a
        pmjay = {new[FAMILY], new.get(SENIOR, "DOES_NOT_QUALIFY")}
        assert old["PMJAY"] == next(o for o in ("QUALIFIES", "ONE_STEP", "DOES_NOT_QUALIFY") if o in pmjay), a


def test_without_the_new_answers_the_older_check_says_what_it_said_before():
    """The phone app does not ask the two new questions yet."""
    def old(state):
        return [
            (r.scheme_name.split(" ")[0], r.estimated_eligibility)
            for r in check_eligibility(EligibilityRequest(income=1, location_state=state, medical_need=""))
        ]
    assert old("Maharashtra") == [("PMJAY", "ambiguous"), ("MJPJAY", "eligible")]
    assert old("Goa") == [("PMJAY", "ambiguous")]


def test_not_on_the_list_and_no_other_route_reads_as_a_reasoned_no():
    result = check_eligibility(EligibilityRequest(
        income=1, location_state="Goa", medical_need="", on_pmjay_list="no",
        has_member_aged_70_or_above=False, is_asha_or_anganwadi_family=False,
    ))[0]
    assert result.estimated_eligibility == "ineligible"
    assert "ask a help desk to check it again" in result.reason
    assert result.sources


def test_the_rule_trace_shows_the_two_new_answers_only_when_they_were_asked():
    def trace(**facts):
        request = EligibilityRequest(income=1, location_state="Maharashtra", medical_need="", **facts)
        return {s.criterion: (s.applicant_value, s.satisfied) for s in reason_about_eligibility(request).reasoning_trace}
    old = trace()
    assert old["beneficiary_identification"] == ("not collected", None) and "maharashtra_ration_card" not in old
    new = trace(on_pmjay_list="no", maharashtra_ration_card="not_sure")
    assert new["beneficiary_identification"] == ("No", False)
    assert new["maharashtra_ration_card"] == ("Not sure", None)
