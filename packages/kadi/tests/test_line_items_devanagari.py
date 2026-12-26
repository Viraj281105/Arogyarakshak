"""Bill lines written in Hindi or Marathi become charges; names, dates and totals do not (ADR-049)."""

import pytest

from kadi.bill_facts import read_bill_facts
from kadi.line_categories import categorise_line
from kadi.line_items import extract_total_amount, parse_line_item, parse_line_items

HINDI = """सिटी हॉस्पिटल, पुणे 411001
रोगी का नाम: चाचणी व्यक्ति
आयु: 45
बिल क्रमांक: 2231
भर्ती दिनांक: 03/09/2026
छुट्टी दिनांक: 06/09/2026
कमरा किराया 3 दिन 9000
नर्सिंग शुल्क 3,000
डॉक्टर परामर्श रु. 500
छाती का एक्स-रे: ₹350.00
दवाइयाँ 2500 रुपये
कुल राशि: ₹15,350
छूट: 350
देय राशि: 15,000 रुपये मात्र
मोबाइल: 9876543210
"""
MARATHI = """रुग्णाचे नाव: चाचणी व्यक्ती
वय: ४५
दाखल दिनांक: ०३/०९/२०२६
सुट्टी दिनांक: ०६/०९/२०२६
खोली भाडे ३ दिवस ९०००
परिचारिका शुल्क ३,०००
सोनोग्राफी (पोट) १२००
औषधे २५००
एकूण रक्कम: १५,७००
"""


def test_reads_a_hindi_bill():
    assert [(i["item"], i["charged"]) for i in parse_line_items(HINDI)] == [
        ("कमरा किराया 3 दिन", 9000.0), ("नर्सिंग शुल्क", 3000.0), ("डॉक्टर परामर्श", 500.0), ("छाती का एक्स-रे", 350.0), ("दवाइयाँ", 2500.0),
    ]
    facts = read_bill_facts(HINDI, complete=True)
    assert (facts["totals"], facts["adjustments"], facts["complete"]) == ([15350.0, 15000.0], [350.0], True)
    assert extract_total_amount(HINDI) == 15350.0


def test_reads_a_marathi_bill_with_devanagari_digits():
    assert [(i["item"], i["charged"]) for i in parse_line_items(MARATHI)] == [
        ("खोली भाडे ३ दिवस", 9000.0), ("परिचारिका शुल्क", 3000.0), ("सोनोग्राफी (पोट)", 1200.0), ("औषधे", 2500.0),
    ]
    facts = read_bill_facts(MARATHI, complete=True)
    assert (facts["totals"], facts["complete"]) == ([15700.0], True)
    assert (facts["admission"], facts["discharge"]) == ("2026-09-03", "2026-09-06")


@pytest.mark.parametrize(
    "line",
    [
        "रोगी का नाम रमेश 45", "रुग्ण सुरेश वार्ड 12", "आयु 45", "वय: ४५", "बिल क्रमांक 2231", "कमरा नंबर 302", "खोली क्रमांक 12", "पॉलिसी क्रमांक 8812",
        "कुल राशि 9000", "एकूण 9000", "छूट 500", "अग्रिम जमा 5000", "आगाऊ रक्कम 5000", "जीएसटी 90", "दवा वापसी 200", "औषध परतावा 200",
        "मोबाइल 9876543210", "दिनांक 2026", "निदान: मधुमेह प्रकार 2", "गांधी नगर, पुणे 411001", "राम श्याम 500", "Total राशि 9000",
    ],
)
def test_other_lines_are_not_charges(line):
    assert parse_line_item(line) is None


def test_an_unknown_line_counts_when_it_is_written_as_a_price():
    assert parse_line_item("झकमक वस्तू ₹500")["charged"] == 500.0
    assert parse_line_item("झकमक वस्तू 1,500")["charged"] == 1500.0
    assert parse_line_item("झकमक वस्तू 500") is None


def test_an_amount_that_could_not_be_placed_makes_the_bill_partly_read():
    """Otherwise the lines would seem not to add up to the total."""
    assert read_bill_facts("नर्सिंग शुल्क 3000\nझकमक वस्तू 500\nकुल राशि 3500", complete=True)["complete"] is False
    assert read_bill_facts(HINDI, complete=True)["complete"] is True


def test_a_total_with_an_unknown_word_is_not_taken_as_the_total():
    assert read_bill_facts("कुल झकमक राशि 900", complete=True)["totals"] == []


def test_reads_a_table_with_hindi_headings():
    text = "क्र. विवरण मात्रा दर राशि\n1 छाती का एक्स-रे 2 350 700\n2 ईसीजी 1 200 200\nकुल 900"
    assert [(i["item"], i["charged"]) for i in parse_line_items(text)] == [("छाती का एक्स-रे (Qty 2)", 700.0), ("ईसीजी (Qty 1)", 200.0)]


def test_a_section_total_is_left_out():
    text = "सीबीसी 300\nईसीजी 200\nजाँच कुल 500\nनर्सिंग शुल्क 100"
    assert [i["charged"] for i in parse_line_items(text)] == [300.0, 200.0, 100.0]


@pytest.mark.parametrize(
    "line, kind",
    [
        ("कमरा किराया 3 दिन", "room"), ("खोलीचे भाडे", "room"), ("डॉक्टर परामर्श", "doctor"), ("शस्त्रक्रिया शुल्क", "treatment"), ("रक्त तपासणी", "tests"),
        ("औषधे", "medicines"), ("दवाइयाँ", "medicines"), ("इंजेक्शन", "medicines"), ("सिरिंज", "supplies"), ("स्टेंट", "implants"), ("पंजीकरण शुल्क", "fees"),
        ("रुग्णवाहिका", "fees"), ("कमरा किराया दवा सहित", "room"), ("अज्ञात शुल्क", "unsorted"),
    ],
)
def test_sorts_lines_by_kind(line, kind):
    assert categorise_line(line).value == kind


@pytest.mark.parametrize("line", ["इंजेक्शन सेफ्ट्रियाक्सोन 1 ग्राम 120", "टैबलेट अमुक तमुक फोर्ट 30", "गोळ्या क्रोसिन ६५० ३०", "कैप्सूल अमुक तमुक 90"])
def test_a_medicine_may_have_a_brand_name_we_do_not_know(line):
    assert parse_line_item(line) is not None
    assert categorise_line(parse_line_item(line)["item"]).value == "medicines"
