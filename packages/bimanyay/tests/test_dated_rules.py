"""A rule is used only for a letter it was in force for (ADR-042)."""

import re
from datetime import date
from pathlib import Path

import pytest

import bimanyay
from bimanyay import FollowUpInput, analyze_insurance_denial, draft_follow_up
from bimanyay.dated_rules import (
    CLAIMS_2024,
    DELAY_2017,
    MORATORIUM_60_MONTHS,
    ROOM_DEDUCTION_2020,
    RULES,
    SETTLEMENT_2024,
    is_superseded,
    status,
)
from bimanyay.models import ClaimDenialInput

FOUND, MORE = "GROUNDS_FOUND", "NEEDS_MORE_INFORMATION"


def facts(letter=None, years=6.0, category="PED_NON_DISCLOSURE", fraud=False, clause=True):
    return ClaimDenialInput(
        policy_number="SYN-1", insurer_name="Synthetic Insurer", policy_age_years=years, claimed_amount=100000.0,
        denied_or_deducted_amount=60000.0, denial_category=category, denial_reason_raw="Synthetic reason",
        diagnosis="Fever", fraud_alleged=fraud, policy_clause_cited=clause, insurer_letter_date=letter,
    )


def run(language="en", **kw):
    return analyze_insurance_denial(facts(**kw), language=language)


@pytest.mark.parametrize("rule, day, expected", [
    (MORATORIUM_60_MONTHS, None, "unknown_date"),
    (MORATORIUM_60_MONTHS, date(2024, 3, 31), "not_yet"),
    (MORATORIUM_60_MONTHS, date(2024, 4, 1), "transition"),
    (MORATORIUM_60_MONTHS, date(2024, 9, 30), "transition"),
    (MORATORIUM_60_MONTHS, date(2024, 10, 1), "in_force"),
    (SETTLEMENT_2024, date(2024, 5, 28), "not_yet"),
    (SETTLEMENT_2024, date(2024, 5, 29), "in_force"),
    (ROOM_DEDUCTION_2020, date(2024, 5, 28), "in_force"),
    (ROOM_DEDUCTION_2020, date(2024, 5, 29), "superseded"),
    (DELAY_2017, date(2024, 9, 4), "in_force"),
    (DELAY_2017, date(2024, 9, 5), "superseded"),
    (CLAIMS_2024, date(2024, 9, 4), "not_yet"),
    (CLAIMS_2024, date(2024, 9, 5), "in_force"),
])
def test_status_of_a_rule_on_a_day(rule, day, expected):
    assert status(rule, day) == expected


def test_the_sixty_month_ground_needs_a_letter_from_when_it_applied_to_every_product():
    assert run(letter="2024-10-01").outcome == FOUND
    for letter in ("2024-09-30", "2024-04-01", "2023-06-01"):
        result = run(letter=letter)
        assert result.outcome == MORE and result.regulatory_violations == []
        assert any("eight years" in item for item in result.information_needed)
        assert "60 months" not in result.level_1_gro_appeal


def test_without_a_date_the_app_asks_for_it_and_claims_nothing():
    result = run()
    assert result.outcome == MORE and result.regulatory_violations == []
    assert sum("date on the insurer's letter" in item for item in result.information_needed) == 1


def test_an_unknown_date_is_not_asked_for_when_it_would_change_nothing():
    for result in (run(years=2.0), run(category="ROOM_RENT_CAPPING")):
        assert not any("date on the insurer's letter" in item for item in result.information_needed)


def test_a_ground_says_what_the_sixty_months_may_not_cover():
    result = run(letter="2026-11-04")
    assert any("sum insured was raised" in item for item in result.information_needed)


def test_paragraph_17_is_used_only_for_letters_since_the_circular():
    assert run(letter="2024-05-29", category="OTHER", clause=False).outcome == FOUND
    before = run(letter="2024-05-28", category="OTHER", clause=False)
    assert before.outcome == MORE and before.regulatory_violations == []
    assert not any("84/5/2024" in q for q in before.questions_for_insurer)
    assert any("specific policy terms" in q for q in before.questions_for_insurer)
    assert run(category="OTHER", clause=False).outcome == MORE


def test_an_old_delay_letter_keeps_only_the_question_that_applied_then():
    questions = run(letter="2023-06-01", category="DELAYED_INTIMATION").questions_for_insurer
    assert any("149/06/2017" in q for q in questions) and not any("84/5/2024" in q for q in questions)


@pytest.mark.parametrize("language", ["hi", "mr"])
@pytest.mark.parametrize("letter", [None, "2023-06-01", "2026-11-04"])
def test_the_language_never_changes_the_outcome(language, letter):
    english, other = run(letter=letter), run(letter=letter, language=language)
    assert other.outcome == english.outcome
    assert len(other.information_needed) == len(english.information_needed)
    assert not set(other.information_needed) & set(english.information_needed)


def test_a_follow_up_without_the_newest_letters_date_keeps_the_ground():
    # The newest letter came after the first one, so a rule in force then is still the right one to use.
    result = draft_follow_up(FollowUpInput(earlier=facts(letter="2026-11-04"), now=facts(), reply_kind="REJECTED_AGAIN"))
    assert result.no_longer_relied_on == [] and "60 months" in result.letter


def test_every_rule_names_its_source_and_admits_that_no_lawyer_reviewed_it():
    assert len({rule.id for rule in RULES}) == len(RULES)
    for rule in RULES:
        assert rule.reference and rule.read_from and rule.read_on <= date(2026, 12, 27)
        assert rule.reviewed_by is None  # change this only with the name of the lawyer who did


@pytest.mark.parametrize("reference, replaced", [
    ("IRDAI/HLT/REG/CIR/151/06/2020", True), ("IRDAI/HLT/CIR/MISC/102/05/2022", True), ("IRDAI/HLT/REG/CIR/152/06/2020", True),
    ("IRDAI/HLT/REG/CIR/177/09/2019", False), ("IRDA/NL/CIR/MISC/149/06/2017", True), ("IRDA/HLTH/MISC/CIR/216/09/2011", True),
    ("IRDAI/PP&GR/CIR/MISC/117/9/2024", False), ("IRDAI/HLT/CIR/PRO/84/5/2024", False),
])
def test_the_list_of_circulars_replaced_in_2024(reference, replaced):
    assert is_superseded(reference) is replaced


def test_no_message_or_letter_cites_a_replaced_or_unlisted_circular():
    known = {rule.reference for rule in RULES}
    for path in Path(bimanyay.__file__).parent.glob("*.py"):
        if path.name == "dated_rules.py":
            continue
        for reference in re.findall(r"IRDAI?/[A-Z&]+(?:/[A-Z&]+)*/\d+/\d+/\d{4}", path.read_text(encoding="utf-8")):
            if reference != DELAY_2017.reference:  # asked about only for older letters: test_late_claims_and_papers.py
                assert not is_superseded(reference), f"{path.name} cites {reference}, replaced in 2024"
            assert any(reference in entry for entry in known), f"{path.name} cites {reference}, which is not in dated_rules.py"
