"""Task 3.5: the claim number and the date of the insurer's letter reach all three drafts.

They are optional. A value the person gave is printed exactly; one they did not give is never made up
(the policy number is not a claim number), and the two letters that need a claim number say so in a
placeholder the person fills in.
"""

import pytest
from pydantic import ValidationError

from bimanyay import analyze_insurance_denial
from bimanyay.clause_auditor import audit_claim_denial
from bimanyay.drafter import draft_bimabharosa_summary, draft_gro_appeal_letter, draft_ombudsman_statement
from bimanyay.models import ClaimDenialInput


def _input(**extra) -> ClaimDenialInput:
    fields = dict(
        policy_number="POL-77", insurer_name="Example Insurance", policy_age_years=2, claimed_amount=100000,
        denied_or_deducted_amount=40000, denial_category="INVESTIGATION_ONLY",
        denial_reason_raw="Admitted for investigations only.", diagnosis="Fever",
    )
    return ClaimDenialInput(**{**fields, **extra})


def _drafts(data, lang="en"):
    finding = audit_claim_denial(data)
    return (
        draft_gro_appeal_letter(data, finding, lang),
        draft_bimabharosa_summary(data, finding, lang),
        draft_ombudsman_statement(data, finding, lang),
    )


@pytest.mark.parametrize("lang", ["en", "hi", "mr"])
def test_all_three_drafts_carry_the_claim_number_and_letter_date(lang):
    for text in _drafts(_input(claim_number="CLM-2026-004417", insurer_letter_date="2026-11-04"), lang):
        assert "CLM-2026-004417" in text
        assert "2026-11-04" in text


def test_without_them_nothing_is_invented_and_the_letters_ask_for_the_claim_number():
    gro, portal, ombudsman = _drafts(_input())
    assert "[CLAIM NUMBER]" in gro and "[CLAIM NUMBER]" in ombudsman
    for text in (gro, portal, ombudsman):
        assert "None" not in text
    # The portal summary never prints a placeholder: it is pasted into a web form as it stands.
    assert "[CLAIM NUMBER]" not in portal
    for text in (gro, portal, ombudsman):
        assert "Date of the insurer's letter" not in text


def test_the_policy_number_is_never_printed_as_the_claim_number():
    gro, _, ombudsman = _drafts(_input())
    assert "Claim No: POL-77" not in gro and "Claim Number: POL-77" not in ombudsman


def test_the_portal_summary_stays_within_its_limit_and_keeps_the_request_with_the_reference():
    text = draft_bimabharosa_summary(
        _input(claim_number="CLM-1", insurer_letter_date="2026-11-04", denial_reason_raw="x" * 5000),
        audit_claim_denial(_input()),
    )
    assert len(text) <= 2000
    assert "CLM-1" in text and "2026-11-04" in text and "policy terms" in text


def test_an_impossible_or_future_letter_date_is_refused():
    for bad in ("04/11/2026", "2026-02-30", "2999-01-01", "yesterday"):
        with pytest.raises(ValidationError):
            _input(insurer_letter_date=bad)


def test_blank_values_count_as_not_given():
    data = _input(claim_number="   ", insurer_letter_date="")
    assert data.claim_number is None and data.insurer_letter_date is None


def test_the_analysis_result_still_builds_with_the_new_fields():
    result = analyze_insurance_denial(_input(claim_number="C1", insurer_letter_date="2026-11-04"))
    assert "C1" in result.level_1_gro_appeal
