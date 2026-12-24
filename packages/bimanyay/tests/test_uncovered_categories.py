"""A rejection type no rule covers must not read as "we looked and found nothing" (plan item I7)."""

import pytest

from bimanyay import catalogue
from bimanyay.clause_auditor import audit_claim_denial
from bimanyay.models import ClaimDenialInput


def run(category, language="en"):
    return audit_claim_denial(
        ClaimDenialInput(
            policy_number="SYN-1", insurer_name="Synthetic Insurer Ltd", policy_age_years=3.0, claimed_amount=50000,
            denied_or_deducted_amount=50000, denial_category=category, denial_reason_raw="not stated",
            diagnosis="Synthetic diagnosis", policy_clause_cited=True,
        ),
        language=language,
    )


@pytest.mark.parametrize("category", ["OTHER", "POLICY_LAPSED", "DUPLICATE_CLAIM"])
def test_an_uncovered_category_says_the_rules_cannot_assess_it(category):
    result = run(category)
    assert result.outcome == "NO_GROUNDS_FOUND"  # the wire value is unchanged
    assert "do not cover" in result.grounds and "cannot say" in result.grounds
    assert "found no ground" not in result.grounds
    assert "does not mean" in result.grounds


@pytest.mark.parametrize(
    "category",
    ["PED_NON_DISCLOSURE", "INVESTIGATION_ONLY", "ROOM_RENT_CAPPING", "DELAYED_INTIMATION", "EXCLUSION_CLAUSE",
     "NOT_MEDICALLY_NECESSARY", "WAITING_PERIOD", "MISSING_DOCUMENTS", "NON_PAYABLE_ITEMS", "REASONABLE_CHARGES", "CASHLESS_REFUSED", "SUB_LIMIT_OR_COPAY"],
)
def test_a_covered_category_never_gets_that_result(category):
    assert run(category).outcome != "NO_GROUNDS_FOUND"


@pytest.mark.parametrize("language", ["hi", "mr"])
def test_the_new_wording_exists_in_each_language(language):
    assert run("OTHER", language).grounds == catalogue.grounds("none_found", language)
    assert run("OTHER", language).grounds != run("OTHER", "en").grounds
