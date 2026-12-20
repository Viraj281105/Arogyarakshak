"""Amounts written as a figure and a unit: "Rs. 6.75 lakh", "रु. ६.७५ लाख".

The reader used to stop at the figure and report 6.75. Every line here is invented. A unit it cannot work out must give no
value at all, never the bare figure: a wrong amount is worse than a held-back one.
"""

import pytest

from kadi.denial_letter import read_letter
from kadi.denial_letter.models import FactState, quote_appears_in


def _fact(line, field):
    return getattr(read_letter("Example Insurance Co. Ltd.\n" + line + "\n"), field)


@pytest.mark.parametrize(
    "line, value",
    [
        ("Claimed amount: Rs. 6.75 lakh", "675000"),
        ("Claimed amount: Rs. 6.75 lakhs only", "675000"),
        ("Claimed amount: INR 3 Lacs", "300000"),
        ("Claimed amount: Rs. 6.75lakh", "675000"),
        ("Claimed amount: Rs. 5lakh", "500000"),
        ("Claimed amount: ₹1.2 crore", "12000000"),
        ("Claimed amount: Rs. 85 thousand", "85000"),
        ("Claimed amount: 6.75 lakh", "675000"),
        ("Claimed amount: Rs. 6.75\nlakh", "675000"),
        ("Claimed amount: Rs. 4 lakh 25 thousand", "425000"),
        ("Claimed amount: Rs. 1 crore 20 lakh", "12000000"),
        ("Claimed amount: Rs. 10 lakh, 50 thousand", "1050000"),
        ("दावा राशि: रु. 2 लाख, 50 हजार", "250000"),
        ("Claimed amount: Rs. 10 lakh, 3 days of treatment", "1000000"),
        ("Claimed amount: Rs. 10 lakh, 12 November 2026", "1000000"),
        ("दावा राशि: रु. 6.75 लाख", "675000"),
        ("दावा राशि: रु. 85 हज़ार", "85000"),
        ("दावा राशि: रु. 85 हजार मात्र", "85000"),
        ("दावा राशि: ₹1.2 करोड़", "12000000"),
        ("दावा रक्कम: रु. ६.७५ लाख", "675000"),
        ("दावा केलेली रक्कम रु. ६.७५ लाख आहे.", "675000"),
        ("दावा रक्कम: रु. 1.2 कोटी", "12000000"),
        ("दावा रक्कम: रु. 4 लाख 25 हजार", "425000"),
        ("आपण रु. ६.७५ लाखांचा दावा केला होता.", "675000"),
    ],
)
def test_the_unit_after_a_claimed_figure_is_applied(line, value):
    fact = _fact(line, "claimed_amount")
    assert (fact.state, fact.value) == (FactState.FOUND, value)


@pytest.mark.parametrize(
    "line, field, value",
    [
        ("Amount paid: Rs. 3.10 lakh", "paid_amount", "310000"),
        ("Amount deducted: Rs. 1.15 lakh", "denied_amount", "115000"),
        ("Rs. 1.15 lakh is not payable.", "denied_amount", "115000"),
    ],
)
def test_the_unit_is_applied_to_paid_and_refused_amounts(line, field, value):
    fact = _fact(line, field)
    assert (fact.state, fact.value) == (FactState.FOUND, value)


def test_the_quote_shown_to_the_person_includes_the_unit():
    line = "Claimed amount: Rs. 6.75 lakh"
    fact = _fact(line, "claimed_amount")
    assert fact.quote.endswith("lakh") and quote_appears_in(fact.quote, line)


@pytest.mark.parametrize(
    "amount",
    [
        "Rs. 6.75 L",
        "Rs. 6.75L",
        "Rs. 1.2 Cr",
        "Rs. 85K",
        "Rs. 2 million",
        "Rs. 4 lakh 25",
        "Rs. 4 lakh twenty-five thousand",
        "Rs. 4 thousand 2 lakh",
        "Rs. 4-5 lakh",
        "Rs. 10 lakh, 20 lakh",
        "Rs. 4 to 5 lakh",
        "Rs. 1,25,000 lakh",
        "Rs. 6.7555555 lakh",
        "रु. 4 लाख पच्चीस हजार",
        "रु. 4 ते 5 लाख",
        "रु. 4 लाखभर",
    ],
)
def test_a_unit_that_cannot_be_worked_out_gives_no_value(amount):
    assert _fact("Claimed amount: " + amount, "claimed_amount").state is not FactState.FOUND


@pytest.mark.parametrize(
    "line, value",
    [
        ("Claimed amount: Rs. 6,75,000/- only", "675000"),
        ("Claimed amount: Rs. 48,300.50", "48300.50"),
        ("Claimed amount: Rs. 5000.Further papers are needed.", "5000"),
        ("Claimed amount: Rs. 95000 Lilavati ward", "95000"),
        ("Claimed amount: Rs. 95000 to be reviewed", "95000"),
        ("Claimed amount: Rs. 5 lakh (Rupees Five Lakh only)", "500000"),
        ("Claimed amount: Rs. 95000\nLate intimation", "95000"),
    ],
)
def test_ordinary_amounts_are_read_as_before(line, value):
    fact = _fact(line, "claimed_amount")
    assert (fact.state, fact.value) == (FactState.FOUND, value)
