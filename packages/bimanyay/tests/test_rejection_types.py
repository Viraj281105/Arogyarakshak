"""Waiting periods, missing documents and non-payable items (plan item I2, ADR-045).

A ground is stated only from an official text that was read, only when every fact its text needs was given, and only
for a letter dated when the rule applied. Everything else is a fact to find out and a question for the insurer.
"""

import pytest

from bimanyay import FollowUpInput, analyze_insurance_denial, draft_follow_up
from bimanyay.models import ClaimDenialInput

FOUND, MORE = "GROUNDS_FOUND", "NEEDS_MORE_INFORMATION"
NOW, BEFORE_2024_RULES, BEFORE_2019_RULES = "2026-11-04", "2023-06-01", "2020-09-30"


def facts(category, years=2.0, letter=NOW, clause=True, **more):
    return ClaimDenialInput(
        policy_number="SYN-1", insurer_name="Synthetic Insurer", policy_age_years=years, claimed_amount=100000.0,
        denied_or_deducted_amount=60000.0, denial_category=category, denial_reason_raw="Synthetic reason",
        diagnosis="Hernia", insurer_letter_date=letter, policy_clause_cited=clause, **more,
    )


def run(category, language="en", **more):
    return analyze_insurance_denial(facts(category, **more), language=language)


def waiting(kind=None, **more):
    return run("WAITING_PERIOD", waiting_period_kind=kind, **more)


def cited(result):
    return [v.clause_reference for v in result.regulatory_violations]


def asked(result):
    return " ".join(result.information_needed).lower()


# ---- waiting periods -------------------------------------------------------------------------------------------

def test_without_the_kind_of_waiting_period_nothing_is_claimed():
    result = waiting(years=9.0, treatment_after_accident=True, condition_declared=True)
    assert result.outcome == MORE and cited(result) == []
    assert "which waiting period" in asked(result)


def test_a_disease_waiting_period_cannot_outlast_36_months_of_cover():
    result = waiting("SPECIFIC_DISEASE", years=3.0)
    assert result.outcome == FOUND
    assert len(cited(result)) == 1 and "clause 1.7" in cited(result)[0]
    assert "Regulations, 2024" in result.regulatory_violations[0].statute_or_circular
    assert "36 months" in result.level_1_gro_appeal and "3.0 years" in result.level_1_gro_appeal
    assert "sum insured was raised" in asked(result) and "48 months" in asked(result)


def test_under_36_months_the_policys_own_months_decide():
    result = waiting("SPECIFIC_DISEASE", years=2.99, treatment_after_accident=False)
    assert result.outcome == MORE and cited(result) == []
    assert "how many months" in asked(result)


@pytest.mark.parametrize("letter", [None, "2024-09-30", BEFORE_2024_RULES])
def test_the_36_month_limit_needs_a_letter_from_when_it_applied_to_every_product(letter):
    result = waiting("SPECIFIC_DISEASE", years=5.0, letter=letter, treatment_after_accident=False)
    assert result.outcome == MORE and cited(result) == []
    assert ("date on the insurer's letter" in asked(result)) is (letter is None)
    assert ("48 months" in asked(result)) is (letter is not None)


def test_the_limit_for_a_pre_existing_disease_covers_only_one_that_was_declared():
    found = waiting("PRE_EXISTING", years=4.0, condition_declared=True)
    assert found.outcome == FOUND and "clause 7" in cited(found)[0]
    unknown = waiting("PRE_EXISTING", years=4.0)
    assert unknown.outcome == MORE and "proposal form" in asked(unknown)
    undeclared = waiting("PRE_EXISTING", years=4.0, condition_declared=False)
    assert undeclared.outcome == MORE and cited(undeclared) == [] and "non-disclosure" in asked(undeclared)


def test_an_accident_does_not_help_against_a_pre_existing_disease_waiting_period():
    result = waiting("PRE_EXISTING", years=1.0, treatment_after_accident=True, condition_declared=True)
    assert result.outcome == MORE and cited(result) == []


@pytest.mark.parametrize("kind, code", [("SPECIFIC_DISEASE", "Excl02"), ("INITIAL", "Excl03")])
def test_treatment_after_an_accident_is_outside_these_waiting_periods(kind, code):
    result = waiting(kind, years=0.05, treatment_after_accident=True)
    assert result.outcome == FOUND and code in cited(result)[0]
    assert "177/09/2019" in result.regulatory_violations[0].statute_or_circular
    assert "record" in asked(result)
    assert waiting(kind, years=0.05, treatment_after_accident=True, letter=BEFORE_2019_RULES).outcome == MORE
    assert waiting(kind, years=0.05, treatment_after_accident=True, letter=BEFORE_2024_RULES).outcome == FOUND
    assert waiting(kind, years=0.05, treatment_after_accident=True, letter=None).outcome == MORE


@pytest.mark.parametrize("kind", ["SPECIFIC_DISEASE", "INITIAL"])
def test_an_unknown_accident_is_asked_about_not_assumed(kind):
    unknown = waiting(kind, years=0.5)
    assert unknown.outcome == MORE and "accident" in asked(unknown)
    assert "accident" not in asked(waiting(kind, years=0.5, treatment_after_accident=False))


def test_the_first_30_days_do_not_apply_after_more_than_twelve_months():
    over = waiting("INITIAL", years=1.5, treatment_after_accident=False)
    assert over.outcome == FOUND and "Excl03" in cited(over)[0] and "twelve months" in over.primary_dispute_grounds
    within = waiting("INITIAL", years=1.0, treatment_after_accident=False)
    assert within.outcome == MORE and "first policy" in asked(within)


def test_no_years_of_cover_are_asked_for_not_read_as_none():
    for kind in ("SPECIFIC_DISEASE", "PRE_EXISTING"):
        result = waiting(kind, years=0.0, treatment_after_accident=False, condition_declared=True)
        assert result.outcome == MORE and "continuous coverage does the policy have" in asked(result)


def test_the_insurer_is_asked_how_it_counted_the_waiting_period():
    for kind in (None, "INITIAL", "SPECIFIC_DISEASE", "PRE_EXISTING"):
        assert any("counted" in q and "waiting period" in q for q in waiting(kind).questions_for_insurer)


# ---- missing documents -----------------------------------------------------------------------------------------

def test_papers_the_hospital_holds_are_the_insurers_to_collect():
    result = run("MISSING_DOCUMENTS", missing_papers_from_hospital=True)
    assert result.outcome == FOUND and "paragraph 17(c)" in cited(result)[0]
    assert "84/5/2024" in result.regulatory_violations[0].statute_or_circular
    # The circular does not say who brings an identity proof or bank details, so the answer says that.
    assert "bank" in asked(result)


@pytest.mark.parametrize("held", [None, False])
def test_other_papers_are_no_ground(held):
    result = run("MISSING_DOCUMENTS", missing_papers_from_hospital=held)
    assert result.outcome == MORE and cited(result) == [] and "which papers" in asked(result)


def test_paragraph_17c_needs_a_letter_since_the_circular():
    old = run("MISSING_DOCUMENTS", missing_papers_from_hospital=True, letter="2024-05-28")
    assert old.outcome == MORE and cited(old) == []
    assert not any("84/5/2024" in q for q in old.questions_for_insurer)
    undated = run("MISSING_DOCUMENTS", missing_papers_from_hospital=True, letter=None)
    assert undated.outcome == MORE and "date on the insurer's letter" in asked(undated)


def test_the_insurer_is_asked_which_papers_and_whom_it_asked():
    questions = " ".join(run("MISSING_DOCUMENTS").questions_for_insurer).lower()
    assert "each paper" in questions and "requested from the hospital" in questions


# ---- non-payable items -----------------------------------------------------------------------------------------

def test_non_payable_items_state_no_ground_because_no_list_in_force_was_read():
    result = run("NON_PAYABLE_ITEMS")
    assert result.outcome == MORE and cited(result) == []
    assert "consumables" in asked(result)
    assert any("each item" in q.lower() and "amount" in q.lower() for q in result.questions_for_insurer)


# ---- all three -------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("category", ["WAITING_PERIOD", "MISSING_DOCUMENTS", "NON_PAYABLE_ITEMS"])
def test_a_letter_that_names_no_term_is_a_ground_here_too(category):
    result = run(category, clause=False)
    assert result.outcome == FOUND and "17(b)" in cited(result)[0]


def test_an_answer_that_belongs_to_another_type_changes_nothing():
    answers = dict(waiting_period_kind="INITIAL", treatment_after_accident=True, condition_declared=True, missing_papers_from_hospital=True)
    for category in ("ROOM_RENT_CAPPING", "NON_PAYABLE_ITEMS", "EXCLUSION_CLAUSE", "OTHER"):
        assert run(category, **answers) == run(category)


CASES = [
    ("WAITING_PERIOD", {}),
    ("WAITING_PERIOD", dict(waiting_period_kind="SPECIFIC_DISEASE", years=4.0)),
    ("WAITING_PERIOD", dict(waiting_period_kind="SPECIFIC_DISEASE", years=4.0, letter=BEFORE_2024_RULES)),
    ("WAITING_PERIOD", dict(waiting_period_kind="SPECIFIC_DISEASE", treatment_after_accident=True)),
    ("WAITING_PERIOD", dict(waiting_period_kind="PRE_EXISTING", years=4.0, condition_declared=True)),
    ("WAITING_PERIOD", dict(waiting_period_kind="PRE_EXISTING", years=4.0, condition_declared=False)),
    ("WAITING_PERIOD", dict(waiting_period_kind="INITIAL", years=1.5)),
    ("WAITING_PERIOD", dict(waiting_period_kind="INITIAL", years=0.5)),
    ("WAITING_PERIOD", dict(waiting_period_kind="INITIAL", years=0.5, treatment_after_accident=True)),
    ("MISSING_DOCUMENTS", dict(missing_papers_from_hospital=True)),
    ("MISSING_DOCUMENTS", {}),
    ("NON_PAYABLE_ITEMS", {}),
]


@pytest.mark.parametrize("language", ["hi", "mr"])
@pytest.mark.parametrize("category, more", CASES)
def test_the_language_changes_the_words_and_never_the_answer(category, more, language):
    english, other = run(category, **more), run(category, language=language, **more)
    assert other.outcome == english.outcome and len(cited(other)) == len(cited(english))
    assert len(other.information_needed) == len(english.information_needed)
    assert not set(other.information_needed) & set(english.information_needed)
    assert not set(other.questions_for_insurer) & set(english.questions_for_insurer)


@pytest.mark.parametrize("bad", ["thirty days", "initial", ""])
def test_an_unknown_kind_of_waiting_period_is_refused(bad):
    with pytest.raises(ValueError):
        facts("WAITING_PERIOD", waiting_period_kind=bad)


def test_the_accident_is_no_ground_against_a_new_reason_but_is_not_given_up():
    earlier = facts("WAITING_PERIOD", waiting_period_kind="INITIAL", years=0.5, treatment_after_accident=True)
    now = facts("NON_PAYABLE_ITEMS", years=0.5)
    result = draft_follow_up(FollowUpInput(earlier=earlier, now=now, reply_kind="NEW_REASON"))
    assert result.outcome == MORE and "Excl03" not in result.grounds_now
    assert result.no_longer_relied_on == [] and "Excl03" in result.letter.partition("answers your earlier reason")[2]
