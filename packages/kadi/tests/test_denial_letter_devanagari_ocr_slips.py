"""Hindi and Marathi photographs: slips the Devanagari OCR model makes in labels, dates and amounts.

Every line below is taken from what the engine returned for a generated letter (2026-12-15): a dropped anusvara
in a label ("क्रमांक" read "क्रमाक" or "कमाक"), spaces around the date separators, the rupee sign read as "र" or
"रे", and a comma read as a dot. Values are repaired only where the digits are all present.
"""

import pytest

from kadi.denial_letter import FactState, quote_appears_in
from kadi.denial_letter.fields import read_fields


@pytest.mark.parametrize(
    "line, expected",
    [
        ("दिनांक  ०६ / ०५ / २०२६", "2026-05-06"),
        ("दिनांक : 11 .03.2026", "2026-03-11"),
        ("दिनांक: ०५/१२/२०२६", "2026-12-05"),
    ],
)
def test_spaces_around_date_separators(line, expected):
    fact = read_fields(f"{line}\n").letter_date
    assert fact.state is FactState.FOUND and fact.value == expected


@pytest.mark.parametrize("label", ["पॉलिसी क्रमांक", "पॉलिसी क्रमाक", "पॉलिसी कमाक", "पॉलिसी क्र.", "पॉलिसी संख्या", "पॉलिसी सख्या"])
def test_policy_label_with_a_dropped_anusvara(label):
    text = f"{label} : SH-MED-2025-261250\n"
    fact = read_fields(text).policy_number
    assert fact.state is FactState.FOUND and fact.value == "SH-MED-2025-261250"
    assert quote_appears_in(fact.quote, text)


@pytest.mark.parametrize("label", ["दावा क्रमांक", "दावा क्रमाक", "दावा सख्या", "दावा संख्या"])
def test_claim_label_with_a_dropped_anusvara(label):
    fact = read_fields(f"{label} : SH/CL/26/8924242\n").claim_number
    assert fact.state is FactState.FOUND and fact.value == "SH/CL/26/8924242"


@pytest.mark.parametrize(
    "line, expected",
    [
        ("दावा रक्कम : रे१ , २० , ०००", "120000"),
        ("दावा की गईं  राशि  र९५ . ०००", "95000"),
        ("दावा की गई राशि : ₹95,000", "95000"),
        ("दावा रक्कम: र1,20,000", "120000"),
    ],
)
def test_claimed_amount_with_the_rupee_sign_misread(line, expected):
    text = f"{line}\n"
    fact = read_fields(text).claimed_amount
    assert fact.state is FactState.FOUND and fact.value == expected
    assert quote_appears_in(fact.quote, text)


def test_the_paid_label_with_a_dropped_vowel_sign():
    assert read_fields("मंजर   रक्कम : रु. 25,000\n").paid_amount.value == "25000"


def test_a_lone_ra_inside_a_word_is_not_a_currency_sign():
    # "क्र" in "क्र. 5" and the "र" ending a word must not turn the next number into an amount.
    assert read_fields("दावा क्र. 5\n").claimed_amount.state is FactState.NOT_FOUND
    assert read_fields("दावा रक्कम बाजार 5\n").claimed_amount.state is FactState.NOT_FOUND


def test_a_dot_between_groups_needs_spaces_on_both_sides():
    # "95.000" is not read as 95000 (it could be a decimal); only the garbled "95 . 000" is.
    assert read_fields("Amount claimed: Rs 95.000\n").claimed_amount.value == "95.000"


# --- a second round, from the raw OCR text of 16 more generated letters --------------------------------


@pytest.mark.parametrize(
    "line, field, expected",
    [
        ("दावा रक्कम  35, 500", "claimed_amount", "35500"),
        ("दावा की गई राशि :  ३५ , o०0", "claimed_amount", "35000"),
        ("स्वीकृत   राशिः  3९, 0०0", "paid_amount", "39000"),
        ("Amount claimed  235, 000", "claimed_amount", "235000"),
    ],
)
def test_an_amount_right_after_its_label_is_read_when_the_rupee_sign_is_gone(line, field, expected):
    text = f"{line}\n"
    fact = getattr(read_fields(text), field)
    assert fact.state is FactState.FOUND and fact.value == expected
    assert quote_appears_in(fact.quote, text)


@pytest.mark.parametrize(
    "line",
    [
        "दावा रक्कम 3",  # one digit: not an amount
        "Claim 12345 was reviewed",  # "claim" alone is not an amount label
        "Amount claimed: 3 items",
        "दावा क्रमांक 12345",
    ],
)
def test_a_bare_number_is_not_taken_without_an_amount_label_and_real_size(line):
    assert read_fields(f"{line}\n").claimed_amount.state is FactState.NOT_FOUND


@pytest.mark.parametrize("label", ["दावा करमाक", "दावा क़माक"])
def test_claim_label_with_more_dropped_letters(label):
    fact = read_fields(f"{label} : SH/CL/26/8924242\n").claim_number
    assert fact.value == "SH/CL/26/8924242"


def test_policy_label_with_a_nukta_on_ka():
    assert read_fields("पॉलिसी क़माक  1ML-MED-2025-724502\n").policy_number.state is FactState.FOUND


@pytest.mark.parametrize("line, expected", [("दिनांक : २५-0८ २०२६", "2026-08-25"), ("दिनांक : 25 08-2026", "2026-08-25")])
def test_one_separator_may_be_a_space(line, expected):
    assert read_fields(f"{line}\n").letter_date.value == expected


def test_two_spaces_are_not_a_date():
    assert read_fields("दिनांक : 25 08 2026\n").letter_date.state is FactState.NOT_FOUND
