"""
Unit tests for BimaNyay insurance dispute analysis and grievance engine.
"""

from bimanyay.models import ClaimDenialInput
from bimanyay import (
    analyze_insurance_denial,
    audit_claim_denial,
    calculate_grievance_timeline,
    draft_gro_appeal_letter,
    draft_bimabharosa_summary,
    draft_ombudsman_statement,
)


def test_5_year_moratorium_protection():
    payload = ClaimDenialInput(
        policy_number="POL-998822",
        insurer_name="Star Health & Allied Insurance",
        policy_age_years=6.0,
        claimed_amount=150000.0,
        denied_or_deducted_amount=150000.0,
        denial_category="PED_NON_DISCLOSURE",
        denial_reason_raw="Claim repudiated due to non-disclosure of hypertension at policy inception.",
        diagnosis="Acute Myocardial Infarction",
        fraud_alleged=False,
        insurer_letter_date="2026-11-04",
    )
    result = analyze_insurance_denial(payload)
    assert result.outcome == "GROUNDS_FOUND"
    assert "60 months" in result.primary_dispute_grounds
    assert any("Moratorium" in v.clause_reference for v in result.regulatory_violations)


def test_room_rent_deduction_asks_for_the_clause_and_cites_nothing_unread():
    payload = ClaimDenialInput(
        policy_number="POL-441122",
        insurer_name="Care Health Insurance",
        policy_age_years=2.0,
        claimed_amount=200000.0,
        denied_or_deducted_amount=75000.0,
        denial_category="ROOM_RENT_CAPPING",
        denial_reason_raw="Proportionate deduction applied across ICU and surgical charges due to higher room category.",
        diagnosis="Cholecystectomy",
    )
    result = analyze_insurance_denial(payload)
    assert result.outcome == "NEEDS_MORE_INFORMATION" and result.regulatory_violations == []
    everything = result.model_dump_json()
    # IRDAI/HLT/REG/CIR/194/07/2020 has no proportionate-deduction clause and must not be cited.
    assert "194/07/2020" not in everything


def test_ombudsman_tier_cites_award_limit():
    timeline = calculate_grievance_timeline(insurer_name="Star Health", date_initiated="2026-03-01")
    instructions = timeline.timeline_events[2].instructions
    # Rule 17(3)(ii) cap raised from thirty to fifty lakh by G.S.R. 828(E) dated 09.11.2023.
    assert "INR 50 lakh" in instructions
    assert "rule 17(3)(ii)" in instructions
    assert "G.S.R. 828(E)" in instructions
    # The Ombudsman passes an award under rule 17; it is not arbitration.
    assert "arbitration" not in instructions.lower()


def test_delayed_intimation_denial():
    payload = ClaimDenialInput(
        policy_number="POL-773311",
        insurer_name="HDFC ERGO General Insurance",
        policy_age_years=3.0,
        claimed_amount=95000.0,
        denied_or_deducted_amount=95000.0,
        denial_category="DELAYED_INTIMATION",
        denial_reason_raw="Claim submitted 35 days post discharge, violating the 30-day intimation limit.",
        diagnosis="Dengue Hemorrhagic Fever",
    )
    result = analyze_insurance_denial(payload)
    assert result.outcome == "NEEDS_MORE_INFORMATION"
    assert any("IRDAI/PP&GR/CIR/MISC/117/9/2024" in q for q in result.questions_for_insurer)


def test_drafter_output_format():
    payload = ClaimDenialInput(
        policy_number="POL-123456",
        insurer_name="Niva Bupa Health Insurance",
        policy_age_years=5.5,
        claimed_amount=120000.0,
        denied_or_deducted_amount=120000.0,
        denial_category="PED_NON_DISCLOSURE",
        denial_reason_raw="Pre-existing diabetes condition not declared.",
        diagnosis="Diabetic Ketoacidosis",
    )
    finding = audit_claim_denial(payload)
    gro_letter = draft_gro_appeal_letter(payload, finding)
    bima_text = draft_bimabharosa_summary(payload, finding)
    ombuds_text = draft_ombudsman_statement(payload, finding)

    assert "The Grievance Redressal Officer (GRO)" in gro_letter
    assert "Niva Bupa Health Insurance" in gro_letter
    assert len(bima_text) <= 2000
    assert "STATEMENT OF FACTS FOR COMPLAINT TO INSURANCE OMBUDSMAN" in ombuds_text


def test_grievance_timeline_deadlines():
    timeline = calculate_grievance_timeline(
        insurer_name="Star Health",
        date_initiated="2026-03-01",
        claim_number="CLM-00123",
        current_tier="LEVEL_1_GRO"
    )
    assert timeline.claim_number == "CLM-00123"
    assert timeline.insurer_name == "Star Health"
    assert len(timeline.timeline_events) == 3
    assert timeline.timeline_events[0].tier == "LEVEL_1_GRO"
    assert timeline.timeline_events[0].deadline_date == "2026-03-15"
    assert timeline.timeline_events[1].tier == "LEVEL_2_BIMA_BHAROSA"
    assert timeline.timeline_events[1].deadline_date == "2026-03-29"
    assert timeline.timeline_events[2].tier == "LEVEL_3_OMBUDSMAN"
    assert timeline.timeline_events[2].deadline_date == "2027-03-01"


def test_ombudsman_year_counts_from_the_insurer_reply_date_when_given():
    """Audit 2026-12-11 (REG-01): rule 14(3)(b) runs one year from the insurer's rejection
    or reply, not from when the user opened the dispute in the app."""
    timeline = calculate_grievance_timeline(
        insurer_name="Star Health",
        date_initiated="2026-03-01",
        insurer_reply_date="2026-01-10",
    )
    ombudsman = timeline.timeline_events[2]
    assert ombudsman.deadline_date == "2027-01-10"
    codes = {u.code for u in ombudsman.explanation.undetermined}
    assert "REJECTION_DATE_NOT_USED" not in codes
    assert "2026-01-10" in ombudsman.explanation.headline


def test_without_a_reply_date_the_ombudsman_deadline_warns_it_may_be_earlier():
    timeline = calculate_grievance_timeline(insurer_name="Star Health", date_initiated="2026-03-01")
    ombudsman = timeline.timeline_events[2]
    codes = {u.code for u in ombudsman.explanation.undetermined}
    assert "REJECTION_DATE_NOT_USED" in codes
    assert "earlier" in ombudsman.instructions


def test_a_passed_ombudsman_limit_is_overdue_even_before_reaching_that_tier():
    timeline = calculate_grievance_timeline(
        insurer_name="Star Health", date_initiated="2026-03-01", insurer_reply_date="2020-01-10"
    )
    assert timeline.timeline_events[2].status == "OVERDUE"


def test_an_unreadable_reply_date_is_not_silently_used():
    timeline = calculate_grievance_timeline(
        insurer_name="Star Health", date_initiated="2026-03-01", insurer_reply_date="10/01/2026"
    )
    ombudsman = timeline.timeline_events[2]
    assert ombudsman.deadline_date == "2027-03-01"
    assert "REJECTION_DATE_NOT_USED" in {u.code for u in ombudsman.explanation.undetermined}


def test_drafter_hindi_output():
    payload = ClaimDenialInput(
        policy_number="POL-HI-123456",
        insurer_name="स्टार हेल्थ इंश्योरेंस",
        policy_age_years=6.0,
        claimed_amount=180000.0,
        denied_or_deducted_amount=180000.0,
        denial_category="PED_NON_DISCLOSURE",
        denial_reason_raw="उच्च रक्तचाप का गैर-प्रकटीकरण",
        diagnosis="हार्ट अटैक",
    )
    result = analyze_insurance_denial(payload, language="hi")
    assert "प्रति:" in result.level_1_gro_appeal
    assert "शिकायत निवारण अधिकारी (GRO)" in result.level_1_gro_appeal
    assert "समीक्षा का अनुरोध" in result.level_1_gro_appeal
    assert "स्टार हेल्थ इंश्योरेंस" in result.level_1_gro_appeal
    assert len(result.level_2_bimabharosa_text) <= 2000
    assert "IRDAI" in result.level_2_bimabharosa_text
    assert "बीमा लोकपाल के समक्ष शिकायत हेतु तथ्यों का विवरण" in result.level_3_ombudsman_grounds


def test_drafter_marathi_output():
    payload = ClaimDenialInput(
        policy_number="POL-MR-987654",
        insurer_name="केअर हेल्थ इन्शुरन्स",
        policy_age_years=5.5,
        claimed_amount=220000.0,
        denied_or_deducted_amount=220000.0,
        denial_category="PED_NON_DISCLOSURE",
        denial_reason_raw="मधुमेहाची पूर्व माहिती लपविल्याचा आरोप",
        diagnosis="बायपास सर्जरी",
    )
    result = analyze_insurance_denial(payload, language="mr")
    assert "प्रति:" in result.level_1_gro_appeal
    assert "तक्रार निवारण अधिकारी (GRO)" in result.level_1_gro_appeal
    assert "पुनर्विचाराची विनंती" in result.level_1_gro_appeal
    assert "केअर हेल्थ इन्शुरन्स" in result.level_1_gro_appeal
    assert len(result.level_2_bimabharosa_text) <= 2000
    assert "विमा लोकपाल यांच्याकडे तक्रारीसाठी वस्तुस्थितीचे विवरण" in result.level_3_ombudsman_grounds



# --- Audit 2026-12-11, BimaNyay red-team batch 2 -------------------------------------

import math

import pytest
from pydantic import ValidationError


def _denial(**overrides):
    fields = dict(
        policy_number="P-1", insurer_name="Demo Insurer", policy_age_years=6.0,
        claimed_amount=100000.0, denied_or_deducted_amount=50000.0,
        denial_category="PED_NON_DISCLOSURE", denial_reason_raw="Non-disclosure.",
        diagnosis="Stroke", fraud_alleged=False, insurer_letter_date="2026-11-04",
    )
    fields.update(overrides)
    return ClaimDenialInput(**fields)


@pytest.mark.parametrize("age", [math.nan, math.inf, -1.0, 101.0])
def test_impossible_policy_tenure_is_rejected(age):
    """RT-01: NaN tenure produced a GROUNDS_FOUND letter saying "nan years"."""
    with pytest.raises(ValidationError):
        _denial(policy_age_years=age)


@pytest.mark.parametrize(
    "claimed, denied",
    [(1000.0, 5000.0), (-1.0, 0.0), (1000.0, -500.0), (math.nan, 0.0), (1000.0, math.inf), (0.0, 0.0)],
)
def test_impossible_amounts_are_rejected(claimed, denied):
    """RT-06: the letter said "INR 5,000 out of claimed INR 1,000"."""
    with pytest.raises(ValidationError):
        _denial(claimed_amount=claimed, denied_or_deducted_amount=denied)


@pytest.mark.parametrize("category", ["pre-existing disease", "Pre Existing", "non-disclosure"])
def test_free_text_pre_existing_category_is_recognised(category):
    """RT-02: "pre-existing disease" fell through every rule and read as NO_GROUNDS_FOUND."""
    result = analyze_insurance_denial(
        _denial(denial_category=category, policy_age_years=2.0, policy_clause_cited=True)
    )
    assert result.outcome == "NEEDS_MORE_INFORMATION"


@pytest.mark.parametrize("lang, marker", [("en", "as I read"), ("hi", "मेरी समझ"), ("mr", "माझ्या समजुतीनुसार")])
def test_moratorium_ground_states_the_patients_facts_as_their_own_account(lang, marker):
    """RT-08: tenure and "no fraud alleged" are the patient's answers, not checked facts,
    so the letter must not assert them as established."""
    result = analyze_insurance_denial(_denial(), language=lang)
    assert result.outcome == "GROUNDS_FOUND"
    assert marker in result.primary_dispute_grounds
    assert marker in result.regulatory_violations[0].violation_summary
    if lang == "en":
        assert "and no fraud is alleged" not in result.level_1_gro_appeal


@pytest.mark.parametrize("lang", ["en", "hi", "mr"])
def test_portal_text_keeps_the_request_when_the_insurer_reason_is_long(lang):
    """RT-07: a long insurer reason pushed the request off the end of the 2,000-character text."""
    payload = _denial(denial_reason_raw="Repudiated. " * 400)
    finding = audit_claim_denial(payload, language=lang)
    text = draft_bimabharosa_summary(payload, finding, language=lang)
    assert len(text) <= 2000
    assert "17(b)" in text
    assert "…" in text  # the shortened quote says it was shortened
