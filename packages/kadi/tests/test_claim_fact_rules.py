"""The rules of the shared claim record (ADR-041)."""

from datetime import date

import pytest

from kadi.claim_facts import FactError, FactKey, FactSource, clean_quote, clean_value

TODAY = date(2026, 12, 20)


def value(key, raw):
    return clean_value(FactKey(key), raw, TODAY)


@pytest.mark.parametrize("raw, stored", [("125000", "125000"), (" 1250.50 ", "1250.5"), ("0", "0"), ("100", "100")])
def test_amounts_are_stored_one_way(raw, stored):
    assert value("claimed_amount", raw) == stored


@pytest.mark.parametrize("raw", ["-1", "NaN", "Infinity", "1e400", "abc", "1,25,000", "10000000001", "1.234"])
def test_an_amount_that_cannot_be_true_is_refused(raw):
    with pytest.raises(FactError):
        value("denied_amount", raw)


@pytest.mark.parametrize("raw", ["2026-12-21", "2026-02-30", "20/12/2026", "2026-1-5", "20261220"])
def test_a_letter_date_must_be_real_and_not_in_the_future(raw):
    with pytest.raises(FactError):
        value("letter_date", raw)


def test_todays_letter_is_accepted():
    assert value("letter_date", "2026-12-20") == "2026-12-20"


@pytest.mark.parametrize("raw, ok", [("2.5", True), ("0", True), ("100", True), ("101", False), ("-1", False)])
def test_years_held_are_between_0_and_100(raw, ok):
    if ok:
        assert value("policy_age_years", raw) == raw
    else:
        with pytest.raises(FactError):
            value("policy_age_years", raw)


def test_only_a_known_rejection_type_is_kept():
    assert value("denial_category", "OTHER") == "OTHER"
    with pytest.raises(FactError):
        value("denial_category", "MADE_UP")


@pytest.mark.parametrize("raw", ["", "   ", "\n"])
def test_an_empty_value_is_not_a_fact(raw):
    with pytest.raises(FactError):
        value("insurer_name", raw)


def test_a_value_that_is_too_long_is_refused_not_cut():
    with pytest.raises(FactError):
        value("policy_number", "P" * 61)
    with pytest.raises(FactError):
        value("stated_reason", "x" * 4001)


@pytest.mark.parametrize("key", ["stated_reason", "clause_cited", "diagnosis"])
def test_a_persons_name_is_masked_in_free_text(key):
    stored = value(key, "Mr. Ramesh Kulkarni did not disclose hypertension")
    assert "Ramesh" not in stored and "hypertension" in stored


def test_an_ordinary_reason_and_clause_are_kept_word_for_word():
    reason = "The claim is repudiated under clause 4.1, as the room rent was above Rs. 4,000 per day."
    assert value("stated_reason", reason) == reason
    assert value("clause_cited", "Clause 4.1 (b)") == "Clause 4.1 (b)"


def test_policy_and_claim_numbers_are_not_masked():
    assert value("policy_number", "P/161130/01/2026/012345") == "P/161130/01/2026/012345"
    assert value("claim_number", "9876543210") == "9876543210"


def test_only_the_reason_and_the_clause_may_carry_a_quote():
    for key in FactKey:
        if key in (FactKey.STATED_REASON, FactKey.CLAUSE_CITED):
            assert clean_quote(key, FactSource.INSURER_LETTER, "As per clause 4.1 of the policy", "x")
        else:
            with pytest.raises(FactError):
                clean_quote(key, FactSource.INSURER_LETTER, "Policy No: 12", "12")


def test_a_quote_needs_a_letter_and_is_masked_and_not_stored_twice():
    key = FactKey.CLAUSE_CITED
    with pytest.raises(FactError):
        clean_quote(key, FactSource.TYPED, "As per clause 4.1", "4.1")
    assert "Ramesh" not in clean_quote(key, FactSource.INSURER_LETTER, "Mr. Ramesh Kulkarni, see clause 4.1", "4.1")
    assert clean_quote(key, FactSource.INSURER_LETTER, "Clause 4.1", "Clause 4.1") is None
    assert clean_quote(key, FactSource.TYPED, None, "4.1") is None


@pytest.mark.parametrize("key, good, bad", [
    ("hospital_accreditation", "NOT_ACCREDITED", "nabh"), ("ward_type", "SEMI_PRIVATE", "Deluxe"),
])
def test_hospital_answers_are_one_of_the_known_ones(key, good, bad):
    assert value(key, good) == good
    with pytest.raises(FactError):
        value(key, bad)


@pytest.mark.parametrize("key, good, bad", [
    ("waiting_period_kind", "SPECIFIC_DISEASE", "24 months"), ("treatment_after_accident", "YES", "yes"),
    ("condition_declared", "NO", "false"), ("missing_papers_from_hospital", "YES", "maybe"),
    ("denial_category", "WAITING_PERIOD", "WAITING"), ("denial_category", "MISSING_DOCUMENTS", "DOCUMENTS"),
    ("denial_category", "NON_PAYABLE_ITEMS", "CONSUMABLES"), ("denial_category", "REASONABLE_CHARGES", "HIGH"),
    ("denial_category", "CASHLESS_REFUSED", "CASHLESS"), ("denial_category", "SUB_LIMIT_OR_COPAY", "COPAY"),
    ("policy_limit_kind", "CO_PAYMENT", "10%"), ("policy_limit_value", "40000", "40,000"), ("policy_limit_value", "12.5", "12.5%"),
    ("limit_is_only_reason", "YES", "only"), ("repayment_claim_sent", "NO", "not yet"),
])
def test_answers_about_the_rejection_are_one_of_the_known_ones(key, good, bad):
    assert value(key, good) == good
    with pytest.raises(FactError):
        value(key, bad)


def test_a_city_is_a_short_name():
    assert value("hospital_city", " Nashik ") == "Nashik"
    with pytest.raises(FactError):
        value("hospital_city", "x" * 61)


def test_the_day_of_the_complaint_is_a_day_that_has_passed():
    assert value("complaint_sent_on", " 2026-12-01 ") == "2026-12-01"
    for raw in ("2099-01-01", "01/12/2026", "2026-02-30"):
        with pytest.raises(FactError):
            value("complaint_sent_on", raw)


def test_a_state_is_a_short_name():
    assert value("home_state", " Maharashtra ") == "Maharashtra"
    with pytest.raises(FactError, match="too long"):
        value("home_state", "x" * 61)
