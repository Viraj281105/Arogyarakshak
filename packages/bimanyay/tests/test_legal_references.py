"""Rule numbers and periods checked on 2026-12-20.

Ombudsman Rules: read from the CIO consolidated text (as amended to 09.11.2023). Rule 13(1)(b) is the
repudiation ground; rule 14(1) says who may complain and has no clause (b). Grievance period: IRDAI's
policyholder site says two weeks.
Read again on 2026-12-27, with circular 117/9/2024 itself (data/legal_sources).
"""

from datetime import date

import pytest

from bimanyay.clause_auditor import audit_claim_denial
from bimanyay.drafter import draft_ombudsman_statement
from bimanyay.models import ClaimDenialInput
from bimanyay.tracker import calculate_grievance_timeline

LANGUAGES = ["en", "hi", "mr"]


def _statement(language):
    data = ClaimDenialInput(
        policy_number="P-1", insurer_name="Synthetic Insurer", policy_age_years=2, claimed_amount=1000,
        denied_or_deducted_amount=500, denial_category="MEDICAL_NECESSITY", denial_reason_raw="Not necessary",
        diagnosis="Fever")
    return draft_ombudsman_statement(data, audit_claim_denial(data), language)


def _events(language="en", today=date(2026, 1, 10), **kwargs):
    res = calculate_grievance_timeline("Synthetic Insurer", "2026-01-01", language=language, today=today, **kwargs)
    return res, {e.tier: e for e in res.timeline_events}


@pytest.mark.parametrize("language", LANGUAGES)
def test_the_ombudsman_statement_cites_the_repudiation_rule(language):
    text = _statement(language)
    assert ("13(1)(b)" in text) or ("१३(१)(बी)" in text)
    assert "14(1)(b)" not in text and "१४(१)(बी)" not in text


def test_the_insurer_has_fourteen_days():
    res, events = _events()
    assert res.gro_deadline_days == 14
    assert events["LEVEL_1_GRO"].deadline_date == "2026-01-15"
    assert events["LEVEL_2_BIMA_BHAROSA"].deadline_date == "2026-01-29"
    assert res.bimabharosa_deadline_days == 14


@pytest.mark.parametrize("language", LANGUAGES)
def test_the_instructions_agree_with_the_fourteen_days(language):
    _, events = _events(language)
    for tier in ("LEVEL_1_GRO", "LEVEL_2_BIMA_BHAROSA"):
        assert "14" in events[tier].instructions
        assert "15" not in events[tier].instructions


@pytest.mark.parametrize("language", LANGUAGES)
def test_no_acknowledgement_period_is_claimed(language):
    """The old "3 working days" was replaced in 2024: the complaint must be acknowledged at once, which is no deadline."""
    _, events = _events(language)
    assert "3 " not in events["LEVEL_1_GRO"].instructions


@pytest.mark.parametrize("language", LANGUAGES)
def test_a_missed_year_still_shows_a_way_forward(language):
    _, events = _events(language, today=date(2027, 3, 1))
    ombudsman = events["LEVEL_3_OMBUDSMAN"]
    assert ombudsman.status == "OVERDUE"
    assert "14(4)" in ombudsman.instructions


def test_the_late_filing_note_is_shown_only_when_late():
    assert "14(4)" not in _events()[1]["LEVEL_3_OMBUDSMAN"].instructions


@pytest.mark.parametrize("language", LANGUAGES)
def test_the_earliest_filing_date_is_explained(language):
    """Rule 14(3)(a): the insurer must have rejected the representation, or been silent for one month."""
    assert "14(3)(a)" in _events(language)[1]["LEVEL_3_OMBUDSMAN"].instructions


def test_the_two_grievance_periods_name_where_they_were_read():
    _, events = _events()
    assert "117/9/2024" in events["LEVEL_1_GRO"].explanation.rules[0].source
    assert "policyholder.gov.in" in events["LEVEL_2_BIMA_BHAROSA"].explanation.rules[0].source
