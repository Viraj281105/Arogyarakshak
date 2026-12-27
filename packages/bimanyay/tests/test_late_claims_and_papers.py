"""Since 5 September 2024 no claim may be rejected or closed for missing documents or late reporting.

IRDAI/PP&GR/CIR/MISC/117/9/2024 (irdai.gov.in, read 2026-12-27). It also replaced the 2011, 2016 and 2017 circulars on delay.
"""

import pytest

from bimanyay import analyze_insurance_denial
from bimanyay.models import ClaimDenialInput

FOUND, MORE = "GROUNDS_FOUND", "NEEDS_MORE_INFORMATION"
NEW, OLD = "117/9/2024", "149/06/2017"
BOTH = ["DELAYED_INTIMATION", "MISSING_DOCUMENTS"]


def run(category, letter="2026-11-04", denied=100000.0, language="en", **kw):
    return analyze_insurance_denial(ClaimDenialInput(
        policy_number="SYN-1", insurer_name="Synthetic Insurer", policy_age_years=2.0, claimed_amount=100000.0,
        denied_or_deducted_amount=denied, denial_category=category, denial_reason_raw="Synthetic reason", diagnosis="Fever",
        policy_clause_cited=True, insurer_letter_date=letter, **kw), language=language)


def cited(result):
    return [v.statute_or_circular for v in result.regulatory_violations]


@pytest.mark.parametrize("language", ["en", "hi", "mr"])
@pytest.mark.parametrize("category", BOTH)
def test_a_claim_refused_in_full_is_a_ground(category, language):
    result = run(category, letter="2024-09-05", language=language)
    assert result.outcome == FOUND
    assert len(cited(result)) == 1 and NEW in cited(result)[0]
    assert NEW in result.level_1_gro_appeal


@pytest.mark.parametrize("category", BOTH)
def test_a_part_deduction_is_not_a_rejected_claim(category):
    result = run(category, denied=60000.0)
    assert result.outcome == MORE and cited(result) == []
    assert any(NEW in q for q in result.questions_for_insurer)


@pytest.mark.parametrize("category", BOTH)
def test_without_the_letters_date_nothing_is_claimed_and_the_date_is_asked(category):
    result = run(category, letter=None)
    assert result.outcome == MORE and cited(result) == []
    assert any("date on the insurer's letter" in item for item in result.information_needed)


@pytest.mark.parametrize("category", BOTH)
def test_an_older_letter_never_meets_the_new_rule(category):
    result = run(category, letter="2024-09-04")
    assert result.outcome == MORE and NEW not in result.model_dump_json()


@pytest.mark.parametrize("letter, asked", [("2024-09-04", True), ("2024-09-05", False), ("2026-11-04", False), (None, False)])
def test_the_replaced_delay_circular_is_cited_only_for_letters_it_applied_to(letter, asked):
    assert (OLD in run("DELAYED_INTIMATION", letter=letter).model_dump_json()) is asked


def test_papers_held_by_the_hospital_rest_on_both_rules():
    assert len(cited(run("MISSING_DOCUMENTS", missing_papers_from_hospital=True))) == 2


@pytest.mark.parametrize("category", BOTH)
def test_a_ground_still_says_what_to_check(category):
    asked = " ".join(run(category).information_needed)
    assert "other reason" in asked
