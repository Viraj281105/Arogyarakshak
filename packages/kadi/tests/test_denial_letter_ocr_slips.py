"""Photographed letters: spacing slips the OCR engine makes inside numbers and dates (found on the 2026-12-15
stress run, where every wrong amount on a photo or scan was one of these truncations).

A value is only ever repaired when the digits are all there and the only damage is a stray space. Nothing is
guessed: where a digit is missing the fact stays not found.
"""

import pytest

from kadi.denial_letter import FactState, quote_appears_in
from kadi.denial_letter.fields import canonical_amount, read_fields


@pytest.mark.parametrize(
    "line, expected",
    [
        ("Amount claimed: Rs 95 , 000", "95000"),
        ("Amount claimed  INR 62 ,000", "62000"),
        ("Amount claimed: Rs 48, 000", "48000"),
        ("Amount deducted: Rs 1,37 ,900", "137900"),
        ("Amount claimed: Rs 1 , 20 , 000", "120000"),
        ("Amount claimed: Rs 1,20,000", "120000"),
        ("Amount claimed: Rs 9,400", "9400"),
    ],
)
def test_a_space_around_the_thousands_comma_does_not_cut_the_amount(line, expected):
    text = f"Claim Decision Notice\n{line}\n"
    fact = read_fields(text).claimed_amount if "claimed" in line else read_fields(text).denied_amount
    assert fact.state is FactState.FOUND and fact.value == expected
    assert quote_appears_in(fact.quote, text)


def test_only_a_group_of_three_digits_is_joined_across_a_space():
    # "5, 25" is two figures in a list, not 525; the first one is read, the second is not glued on.
    fact = read_fields("Amount claimed: Rs 5, 25 and 30\n").claimed_amount
    assert fact.value == "5"


def test_a_number_with_a_missing_digit_is_not_repaired():
    fact = read_fields("Amount paid: Rs .\n").paid_amount
    assert fact.state is FactState.NOT_FOUND


def test_canonical_amount_drops_the_stray_spaces():
    assert canonical_amount("95 , 000") == "95000"
    assert canonical_amount("1 , 20 , 000.50") == "120000.50"


@pytest.mark.parametrize("line", ["Date: 07 06.2026", "Date: 07/06.2026"])
def test_a_date_with_a_missing_dot_is_read(line):
    fact = read_fields(f"{line}\n").letter_date
    assert fact.state is FactState.FOUND and fact.value == "2026-06-07"


def test_a_garbled_day_is_not_guessed():
    # "4th" came out as "Ach": the day is gone, so the date must not be invented.
    assert read_fields("Date  Ach June 2026\n").letter_date.state is FactState.NOT_FOUND


def test_a_lost_comma_leaves_a_group_of_three_digits_that_is_joined():
    # "95,000" came back as "95 000": the digits are all there.
    assert read_fields("Amount claimed  INR 95 000\n").claimed_amount.value == "95000"
    assert read_fields("Amount claimed: Rs 85 500\n").claimed_amount.value == "85500"


def test_a_space_before_two_digits_is_not_a_thousands_group():
    assert read_fields("Amount claimed: Rs 95 12\n").claimed_amount.value == "95"


def test_an_amount_cut_short_by_a_garbled_group_is_not_shown():
    # "32,800" read as "32,BO0": showing 32 would be a confident wrong value, so the amount is left unread.
    fact = read_fields("Amount deducted: Rs 32,BO0\n").denied_amount
    assert fact.state is FactState.NOT_FOUND


def test_a_comma_followed_by_a_word_still_ends_the_amount():
    fact = read_fields("Amount claimed: Rs 5, and the rest was paid\n").claimed_amount
    assert fact.value == "5"


def test_a_word_that_merely_contains_a_digit_is_not_a_policy_number():
    # "Officer" read as "Of4icer" right after the word "policy".
    text = "excluded under the policy Of4icer if you wish to dispute this decision\n"
    assert read_fields(text).policy_number.state is FactState.NOT_FOUND
