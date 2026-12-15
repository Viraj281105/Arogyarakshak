"""The insurer's name is read from the letterhead, as written, with the line as its quote; ambiguity is `unclear`."""

import pytest

from kadi.denial_letter import read_letter
from kadi.denial_letter.insurer import read_insurer_name
from kadi.denial_letter.models import FactState, quote_appears_in


def test_a_letterhead_line_is_the_name_and_its_own_quote():
    text = "EXAMPLE GENERAL INSURANCE CO. LTD.\nPolicy No: A-1\n"
    f = read_insurer_name(text)
    assert f.state is FactState.FOUND and f.value == "EXAMPLE GENERAL INSURANCE CO. LTD." and quote_appears_in(f.quote, text)


def test_text_after_a_wide_gap_such_as_a_page_marker_is_not_part_of_the_name():
    f = read_insurer_name("SILVERLEAF HEALTH INSURANCE LIMITED          Page 1 of 1\nDate : 1.1.2026")
    assert f.value == "SILVERLEAF HEALTH INSURANCE LIMITED"


@pytest.mark.parametrize("name", ["सागरतट स्वास्थ्य बीमा निगम लिमिटेड", "सह्याद्री आरोग्य विमा कंपनी लिमिटेड", "एग्ज़ाम्पल जनरल इंश्योरेंस कंपनी लिमिटेड"])
def test_hindi_and_marathi_letterheads(name):
    assert read_insurer_name(f"{name}\nदिनांक: १ जनवरी २०२६\n").value == name


def test_the_name_may_come_after_a_re_line():
    f = read_insurer_name("Re: Your hospital claim - decision\n\nGreenfield Mutual Health Insurance Ltd.\nRegistered office: Plot 12\n")
    assert f.value == "Greenfield Mutual Health Insurance Ltd."


@pytest.mark.parametrize("text", [
    "Dear Policyholder,\nWe regret the claim is not payable under your insurance policy.\n",
    "Policy Number: INS-123\nClaim Number: 77\n",
    "Your insurance claim has been declined.\n",
    "",
])
def test_no_letterhead_means_not_found_never_a_guess(text):
    assert read_insurer_name(text).state is FactState.NOT_FOUND


def test_two_different_company_names_in_the_opening_lines_are_unclear():
    f = read_insurer_name("ALPHA HEALTH INSURANCE LTD\nBETA GENERAL INSURANCE LTD\n")
    assert f.state is FactState.UNCLEAR and len(f.candidates) == 2


def test_read_letter_fills_the_insurer_name():
    assert read_letter("EXAMPLE GENERAL INSURANCE CO. LTD.\nPolicy Number: A-1\n").insurer_name.value == "EXAMPLE GENERAL INSURANCE CO. LTD."
