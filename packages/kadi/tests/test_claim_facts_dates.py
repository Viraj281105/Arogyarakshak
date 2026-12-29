"""The dates of the stay and of the policy in the claim record (ADR-077)."""

from datetime import date

import pytest

from kadi.claim_facts import FactError, FactKey, FactSource, clean_quote, clean_value

TODAY = date(2026, 12, 29)
DATES = [FactKey.ADMISSION_DATE, FactKey.DISCHARGE_DATE, FactKey.POLICY_START, FactKey.POLICY_END]


@pytest.mark.parametrize("key", DATES)
def test_a_real_date_is_kept_and_may_lie_ahead(key):
    assert clean_value(key, " 2027-03-31 ", TODAY) == "2027-03-31"


@pytest.mark.parametrize("raw", ["31/03/2027", "2027-02-30", "0202-01-01", "2620-01-01", "soon"])
def test_anything_else_is_refused(raw):
    with pytest.raises(FactError, match="real calendar date"):
        clean_value(FactKey.POLICY_END, raw, TODAY)


def test_a_paper_that_is_not_the_letter_gives_no_quote():
    with pytest.raises(FactError):
        clean_quote(FactKey.STATED_REASON, FactSource.DISCHARGE_SUMMARY, "some words", "other words")
