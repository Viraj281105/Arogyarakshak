"""Hindi and Marathi bill wording read as the English wording the bill rules know (ADR-049)."""

import pytest

from kadi.bill_words import _CHARGES, read_in_english


@pytest.mark.parametrize(
    "line, english",
    [
        ("कमरा किराया 3 दिन", "room rent 3 days"), ("कमरे का किराया (३ दिन)", "room rent (3 days)"),
        ("खोली भाडे ३ दिवस", "room rent 3 days"), ("खोलीचे भाडे (३ दिवस)", "room rent (3 days)"),
        ("छाती का एक्स-रे", "chest x-ray"), ("छातीचा एक्स रे", "chest x-ray"), ("एक्सरे छाती", "x-ray chest"),
        ("सी.बी.सी.", "cbc"), ("सीबीसी", "cbc"), ("सी टी स्कैन सिर", "ct scan head"), ("ईसीजी", "ecg"),
        ("रक्त जाँच", "blood test"), ("रक्त जांच", "blood test"), ("रक्त तपासणी", "blood test"),
        ("पेट की सोनोग्राफी", "abdomen sonography"), ("सोनोग्राफी (पोट)", "sonography (abdomen)"),
        ("डॉक्टर परामर्श", "doctor consultation"), ("ऑपरेशन थिएटर शुल्क", "operation theatre charges"),
        ("शस्त्रक्रियागृह शुल्क", "operation theatre charges"), ("नर्सिंग शुल्क", "nursing charges"),
        ("कुल राशि", "total amount"), ("एकूण रक्कम", "total amount"), ("छूट", "discount"), ("सूट", "discount"),
    ],
)
def test_reads_common_bill_lines(line, english):
    reading = read_in_english(line)
    assert (reading.text, reading.complete) == (english, True)


def test_english_is_left_as_it_is():
    reading = read_in_english("Room Rent (Private Ward)  3 days")
    assert (reading.text, reading.complete, reading.translated) == ("Room Rent (Private Ward)  3 days", True, False)


def test_an_unknown_word_is_kept_and_reported():
    reading = read_in_english("झकमक छाती एक्स-रे")
    assert reading.text == "झकमक chest x-ray"
    assert not reading.complete


@pytest.mark.parametrize("line, english", [("Room Rent / कमरे का किराया 3 days", "Room Rent 3 days"), ("CBC (सीबीसी)", "CBC"), ("एक्स-रे X-Ray", "X-Ray")])
def test_the_same_words_in_both_languages_are_read_once(line, english):
    assert read_in_english(line).text == english


def test_words_that_add_something_to_the_english_are_kept():
    assert read_in_english("CBC (रक्त तपासणी)").text == "CBC (blood test)"


@pytest.mark.parametrize(
    "line, english",
    [("कमरा किराया भोजन सहित", "room rent including food"), ("ऑपरेशन दवा के बिना", "operation excluding medicine"), ("पॅकेज औषधे वगळून", "package excluding medicine")],
)
def test_including_and_excluding_come_before_what_they_name(line, english):
    assert read_in_english(line).text == english


@pytest.mark.parametrize("line", ["भूल", "सुई 50", "पैर एक्स-रे", "रक्त संक्रमण"])
def test_words_with_two_meanings_are_not_guessed(line):
    """'भूल' is anaesthesia in Marathi and a mistake in Hindi; 'पैर' is a leg or a foot; 'संक्रमण' an infection or a transfusion."""
    assert not read_in_english(line).complete


@pytest.mark.parametrize("value", [None, "", "   ", "१२३", "।", "़ा"])
def test_nothing_to_read(value):
    assert not any("a" <= c <= "z" for c in read_in_english(value).text)


def test_a_very_long_line_is_not_translated():
    assert not read_in_english("कमरा " * 2000).complete


def test_no_wording_is_listed_under_two_meanings():
    listed = [phrase for written in _CHARGES.values() for phrase in written.split("|")]
    assert len(listed) == len(set(listed))
    assert all(read_in_english(phrase).text == english for english, written in _CHARGES.items() for phrase in written.split("|"))
