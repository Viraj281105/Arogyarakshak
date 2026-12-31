"""Invented households against the cited rules (plan item S3, ADR-068; the orders read for ADR-073). No answer may be wrongly certain."""

from itertools import product

import pytest

from schemesetu.agent import EligibilityRequest, check_eligibility
from schemesetu.household import HouseholdAnswers, _scheme_answers, check_household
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
    ("grandmother of 74 in West Bengal, which has no PM-JAY", "West Bengal", False, True, False, False, "N", "S", "N"),
    ("told it is listed, lives in West Bengal", "West Bengal", False, False, False, True, "S", "-", "N"),
    ("grandmother of 74, state not said", None, None, True, False, False, "N", "S", "S"),
    ("everything yes", "Maharashtra", True, True, True, True, "Q", "Q", "Q"),
]
LETTER = {"QUALIFIES": "Q", "DOES_NOT_QUALIFY": "N", "ONE_STEP": "S"}


@pytest.mark.parametrize("name,state,card,senior,worker,listed,family,aged,mjpjay", PROFILES, ids=[p[0] for p in PROFILES])
def test_each_household_gets_the_answer_the_rules_give(name, state, card, senior, worker, listed, family, aged, mjpjay):
    found = outcomes(
        location_state=state, has_maharashtra_ration_card=card, has_member_aged_70_or_above=senior,
        is_asha_or_anganwadi_family=worker, on_pmjay_list=listed, in_maharashtra_special_group=False,
        has_antyodaya_ration_card=False,
    )
    shown = {key: LETTER[found[key][0]] if key in found else "-" for key in (FAMILY, SENIOR, STATE_SCHEME)}
    assert shown == {FAMILY: family, SENIOR: aged, STATE_SCHEME: mjpjay}


STATES = ("Maharashtra", "Goa", "West Bengal")


def every_household():
    for state, card, special, senior, worker, listed, antyodaya in product((*STATES, None), *[YES_NO_UNKNOWN] * 6):
        yield HouseholdAnswers(
            location_state=state, has_maharashtra_ration_card=card, in_maharashtra_special_group=special,
            has_member_aged_70_or_above=senior, is_asha_or_anganwadi_family=worker, on_pmjay_list=listed,
            has_antyodaya_ration_card=antyodaya,
        )


def answers_of(a):
    """The results only: the questions, which run the rules many times over, have their own tests."""
    return _scheme_answers(a)


def test_no_household_is_told_something_the_cited_rules_do_not_say():
    """The rules written out a second time, straight from the citations, for all 2916 households."""
    for a in every_household():
        got = {s.key: s.outcome for s in answers_of(a)}
        # Order of 28 July 2023, page 3: a family of the Antyodaya scheme, in the state.
        three = (None if a.location_state is None else a.location_state == "Maharashtra", a.has_maharashtra_ration_card, a.has_antyodaya_ration_card)
        antyodaya, not_antyodaya = all(x is True for x in three), any(x is False for x in three)
        covered = a.is_asha_or_anganwadi_family is True or a.on_pmjay_list is True or antyodaya
        ruled_out = a.is_asha_or_anganwadi_family is False and a.on_pmjay_list is False and not_antyodaya
        runs = a.location_state in ("Maharashtra", "Goa")  # West Bengal has no PM-JAY, and an unknown state may be West Bengal
        assert (got[FAMILY] == "QUALIFIES") == (covered and runs), a
        assert (got[FAMILY] == "DOES_NOT_QUALIFY") == ruled_out, a
        assert (got.get(SENIOR) == "QUALIFIES") == (a.has_member_aged_70_or_above is True and runs), a
        both = a.location_state == "Maharashtra" and a.has_maharashtra_ration_card is True
        special = a.in_maharashtra_special_group
        neither = a.location_state in ("Goa", "West Bengal") and a.has_maharashtra_ration_card is False and special is False
        assert (got[STATE_SCHEME] == "QUALIFIES") == (both or special is True), a
        assert (got[STATE_SCHEME] == "DOES_NOT_QUALIFY") == neither, a


FACTS = (
    "location_state", "has_maharashtra_ration_card", "has_antyodaya_ration_card", "in_maharashtra_special_group", "has_member_aged_70_or_above", "is_asha_or_anganwadi_family", "on_pmjay_list",
)


def test_an_unknown_answer_never_counts_for_or_against():
    """What is certain while a fact is unknown stays the same whichever answer that fact turns out to have."""
    for a in every_household():
        sure = {s.key: s.outcome for s in answers_of(a) if s.outcome != "ONE_STEP"}
        for fact in FACTS:
            if getattr(a, fact) is not None:
                continue
            for answer in STATES if fact == "location_state" else (True, False):
                later = {s.key: s.outcome for s in answers_of(a.model_copy(update={fact: answer}))}
                assert {key: later[key] for key in sure} == sure, (a, fact, answer)


def test_every_unclear_answer_names_its_step_and_only_those_do():
    for a in every_household():
        for s in answers_of(a):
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
        s for s in check_household(HouseholdAnswers(location_state="Bihar", is_asha_or_anganwadi_family=True, on_pmjay_list=False)).schemes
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
        new = {s.key: s.outcome for s in answers_of(a)}
        old = {
            r.scheme_name.split(" ")[0]: said[r.estimated_eligibility]
            for r in check_eligibility(EligibilityRequest(
                income=1, location_state=a.location_state or "", medical_need="", on_pmjay_list=word[a.on_pmjay_list],
                has_member_aged_70_or_above=a.has_member_aged_70_or_above,
                is_asha_or_anganwadi_family=a.is_asha_or_anganwadi_family,
                maharashtra_ration_card=word[a.has_maharashtra_ration_card],
                maharashtra_special_group=word[a.in_maharashtra_special_group], antyodaya_ration_card=word[a.has_antyodaya_ration_card],
            ))
        }
        assert old["MJPJAY"] == new[STATE_SCHEME], a
        pmjay = {new[FAMILY], new.get(SENIOR, "DOES_NOT_QUALIFY")}
        assert old["PMJAY"] == next(o for o in ("QUALIFIES", "ONE_STEP", "DOES_NOT_QUALIFY") if o in pmjay), a


def test_an_app_that_does_not_ask_about_the_card_never_hears_a_yes_the_household_check_would_not_give():
    """The phone app and the background run on a case send no answer about the card. Until ADR-073 they were told "eligible"."""
    def older(state):
        return {
            r.scheme_name.split(" ")[0]: (r.estimated_eligibility, r.reason)
            for r in check_eligibility(EligibilityRequest(income=1, location_state=state, medical_need=""))
        }
    for state in ("Maharashtra", "Mumbai", "Goa", "somewhere"):
        assert older(state)["MJPJAY"][0] == "ambiguous"
    assert "domicile certificate" in older("Maharashtra")["MJPJAY"][1]


@pytest.mark.parametrize("state", [None, "Karnataka", "Maharashtra"])
def test_a_registered_construction_worker_is_covered_wherever_the_family_lives(state):
    assert outcomes(location_state=state, has_maharashtra_ration_card=False, in_maharashtra_special_group=True)[STATE_SCHEME] == (
        "QUALIFIES", "MAHARASHTRA_SPECIAL_GROUP"
    )


def test_a_family_without_a_ration_card_is_told_the_paper_that_decides_it():
    answer = next(
        s for s in check_household(HouseholdAnswers(
            location_state="Maharashtra", has_maharashtra_ration_card=False, in_maharashtra_special_group=False,
        )).schemes if s.key == STATE_SCHEME
    )
    assert (answer.outcome, answer.step) == ("ONE_STEP", "BRING_DOMICILE_CERTIFICATE")


def test_where_the_state_takes_no_part_the_step_carries_the_page_that_says_so():
    senior = next(
        s for s in check_household(HouseholdAnswers(location_state=" west  bengal ", has_member_aged_70_or_above=True)).schemes
        if s.key == SENIOR
    )
    assert (senior.outcome, senior.because, senior.step_link.pages) == ("ONE_STEP", "STATE_NOT_TAKING_PART", "5")
    assert senior.warning is None


def test_a_member_of_70_is_warned_that_giving_up_another_government_scheme_is_for_good():
    senior = next(
        s for s in check_household(HouseholdAnswers(location_state="Goa", has_member_aged_70_or_above=True)).schemes if s.key == SENIOR
    )
    assert (senior.outcome, senior.warning) == ("QUALIFIES", "CHOOSE_ONE_SCHEME")


def test_not_on_the_list_and_no_other_route_reads_as_a_reasoned_no():
    result = check_eligibility(EligibilityRequest(
        income=1, location_state="Goa", medical_need="", on_pmjay_list="no",
        has_member_aged_70_or_above=False, is_asha_or_anganwadi_family=False,
    ))[0]
    assert result.estimated_eligibility == "ineligible"
    assert "ask a help desk to check it again" in result.reason
    assert result.sources


def test_the_rule_trace_shows_which_answers_were_asked():
    def trace(**facts):
        request = EligibilityRequest(income=1, location_state="Maharashtra", medical_need="", **facts)
        return {s.criterion: (s.applicant_value, s.satisfied) for s in reason_about_eligibility(request).reasoning_trace}
    old = trace()
    assert old["beneficiary_identification"] == ("not collected", None) and old["maharashtra_ration_card"] == ("not asked", None)
    assert "maharashtra_special_group" not in old
    new = trace(on_pmjay_list="no", maharashtra_ration_card="not_sure")
    assert new["beneficiary_identification"] == ("No", False)
    assert new["maharashtra_ration_card"] == ("Not sure", None)


def test_a_family_in_both_schemes_hears_that_pmjay_is_checked_first():
    """Order of 28 July 2023, page 3, note 2: a family is checked for AB PM-JAY first; page 4, clause 3: never in both."""
    for a in every_household():
        found = {s.key: s for s in answers_of(a)}
        both = found[FAMILY].outcome == "QUALIFIES" and found[STATE_SCHEME].outcome != "DOES_NOT_QUALIFY"
        assert (found[STATE_SCHEME].warning == "PMJAY_CHECKED_FIRST") == both, a


def test_the_detailed_check_says_it_too():
    results = check_eligibility(EligibilityRequest(income=1, location_state="Maharashtra", medical_need="", maharashtra_ration_card="yes"))
    steps = next(r for r in results if r.scheme_name.startswith("MJPJAY")).claim_guide_steps
    assert any("AB PM-JAY first" in step for step in steps)
