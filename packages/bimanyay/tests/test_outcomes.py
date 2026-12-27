"""The denial check returns one of three outcomes and cites only provisions read from the regulator.

Primary sources (read 2026-11-25 from irdai.gov.in):
* Master Circular on Health Insurance Business, IRDAI/HLT/CIR/PRO/84/5/2024 of 29.05.2024,
  Chapter I paragraph 13 (moratorium) and paragraph 17 (settlement of claims).
* Circular IRDA/NL/CIR/MISC/149/06/2017: insurers to comply with the 20.09.2011 guidelines on
  delayed intimation and documents (the 2011 text itself was not read).
"""

import pytest

from bimanyay import analyze_insurance_denial
from bimanyay.models import ClaimDenialInput

FOUND, MORE, NONE = "GROUNDS_FOUND", "NEEDS_MORE_INFORMATION", "NO_GROUNDS_FOUND"
CIRCULAR = "IRDAI/HLT/CIR/PRO/84/5/2024"


def run(category, years=6.0, language="en", insurer_letter_date="2026-11-04", **facts):
    return analyze_insurance_denial(ClaimDenialInput(
        policy_number="SYN-1", insurer_name="Synthetic Insurer", policy_age_years=years, claimed_amount=100000.0,
        denied_or_deducted_amount=60000.0, denial_category=category, denial_reason_raw="Synthetic reason", diagnosis="Fever",
        insurer_letter_date=insurer_letter_date, **facts), language=language)


def test_moratorium_applies_after_sixty_months_when_no_fraud_is_alleged():
    result = run("PED_NON_DISCLOSURE", years=5.0, fraud_alleged=False)
    assert result.outcome == FOUND
    assert [v.clause_reference for v in result.regulatory_violations] == ["Chapter I, paragraph 13 (Moratorium Period)"]
    assert CIRCULAR in result.regulatory_violations[0].statute_or_circular
    assert "fraud" in result.primary_dispute_grounds.lower()


@pytest.mark.parametrize("fraud", [None, True])
def test_moratorium_is_not_claimed_when_fraud_is_alleged_or_unknown(fraud):
    result = run("PED_NON_DISCLOSURE", years=8.0, fraud_alleged=fraud)
    assert result.outcome == MORE and result.regulatory_violations == []
    assert any("fraud" in item.lower() for item in result.information_needed)


@pytest.mark.parametrize("category", ["PED_NON_DISCLOSURE", "INVESTIGATION_ONLY", "ROOM_RENT_CAPPING", "DELAYED_INTIMATION"])
def test_no_category_alone_is_enough_for_grounds(category):
    result = run(category, years=2.0)
    assert result.outcome == MORE
    assert result.regulatory_violations == [] and result.information_needed


def test_a_letter_that_names_no_policy_term_is_a_ground_in_any_category():
    result = run("ROOM_RENT_CAPPING", policy_clause_cited=False)
    assert result.outcome == FOUND
    assert [v.clause_reference for v in result.regulatory_violations] == ["Chapter I, paragraph 17(b) (Settlement of Claims)"]


def test_other_denials_with_a_cited_term_report_no_ground_without_calling_the_decision_right():
    result = run("OTHER", policy_clause_cited=True)
    assert result.outcome == NONE and result.regulatory_violations == []
    assert "does not mean" in result.primary_dispute_grounds


def test_other_denials_with_unknown_wording_ask_about_it():
    result = run("OTHER")
    assert result.outcome == MORE
    assert any("policy" in item.lower() for item in result.information_needed)


@pytest.mark.parametrize("category", ["PED_NON_DISCLOSURE", "ROOM_RENT_CAPPING", "EXCLUSION_CLAUSE"])
def test_the_review_committee_record_is_always_a_question_never_a_ground(category):
    result = run(category, fraud_alleged=False)
    assert any("17(a)" in q for q in result.questions_for_insurer)
    assert not any("Committee" in v.violation_summary for v in result.regulatory_violations)


def test_delay_points_to_the_circular_that_was_read_without_claiming_a_breach():
    result = run("DELAYED_INTIMATION")
    assert result.outcome == MORE
    assert any("IRDAI/PP&GR/CIR/MISC/117/9/2024" in q for q in result.questions_for_insurer)


def test_results_carry_no_score_or_wrongful_flag():
    dumped = run("PED_NON_DISCLOSURE", fraud_alleged=False).model_dump()
    assert not {"reversal_probability_score", "probability_basis", "is_wrongful_denial"} & set(dumped)


@pytest.mark.parametrize("language", ["en", "hi", "mr"])
def test_a_letter_without_grounds_asks_for_review_and_alleges_nothing(language):
    result = run("INVESTIGATION_ONLY", language=language)
    letters = result.level_1_gro_appeal + result.level_2_bimabharosa_text + result.level_3_ombudsman_grounds
    for claim in ("wrongful", "arbitrary", "VIOLATED", "penal interest", "अनुचित", "उल्लंघन", "अवाजवी", "दंडात्मक", "2% above", "२%"):
        assert claim not in letters, claim
    assert "17(b)" in result.level_1_gro_appeal


@pytest.mark.parametrize("language", ["en", "hi", "mr"])
def test_a_letter_with_grounds_cites_them_and_claims_no_unread_penalty(language):
    result = run("PED_NON_DISCLOSURE", fraud_alleged=False, language=language)
    assert CIRCULAR in result.level_1_gro_appeal
    for claim in ("penal interest", "दंडात्मक", "2% above", "२%"):
        assert claim not in result.level_1_gro_appeal + result.level_2_bimabharosa_text + result.level_3_ombudsman_grounds


def test_the_bima_bharosa_text_does_not_assert_that_a_deadline_was_missed():
    text = run("PED_NON_DISCLOSURE", fraud_alleged=False).level_2_bimabharosa_text
    assert "failed to resolve" not in text and len(text) <= 2000


@pytest.mark.parametrize("language", ["en", "hi", "mr"])
def test_the_letter_names_the_circular_with_its_date_and_the_next_steps(language):
    letter = run("EXCLUSION_CLAUSE", language=language).level_1_gro_appeal
    dated = {"en": "29 May 2024", "hi": "29 मई 2024", "mr": "29 मे 2024"}[language]
    assert dated in letter and CIRCULAR in letter
    for name in {"en": ("Bima Bharosa", "Ombudsman"), "hi": ("बीमा भरोसा", "लोकपाल"), "mr": ("विमा भरोसा", "लोकपाल")}[language]:
        assert name in letter


@pytest.mark.parametrize("language", ["en", "hi", "mr"])
def test_only_a_letter_with_grounds_asks_for_the_refused_amount(language):
    found = run("PED_NON_DISCLOSURE", fraud_alleged=False, language=language).level_1_gro_appeal
    asking = run("PED_NON_DISCLOSURE", language=language).level_1_gro_appeal
    assert found.count("60,000.00") == 2 and asking.count("60,000.00") == 1
