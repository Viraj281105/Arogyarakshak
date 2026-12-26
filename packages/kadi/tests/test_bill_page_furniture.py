"""What a bill repeats on every page is not a charge: running totals, page numbers, and the date in front of a line."""

import time

import pytest

from kadi import line_items
from kadi.bill_facts import read_bill_facts
from kadi.extraction import run_heuristic_extraction_fallback
from kadi.line_items import extract_total_amount, has_unread_amounts, is_summary_line, looks_like_medicine, names_a_section_total, parse_line_items, without_leading_date


def _items(text):
    return [(i["item"], i["charged"]) for i in parse_line_items(text)]


def test_running_totals_between_pages_are_not_charges():
    text = ("CBC 500\nLFT 1000\nCarried forward 1500\nBrought forward 1500\nX Ray 700\nC/F 2200\nB/F 2200\nECG 300\n"
            "Amount carried over 2500\nTotal c/f 2500\nBrought Fwd. 2,500.00\nMRI 4000\n")
    assert _items(text) == [("CBC", 500), ("LFT", 1000), ("X Ray", 700), ("ECG", 300), ("MRI", 4000)]


def test_an_amount_brought_forward_stays_when_the_pages_before_it_are_missing():
    assert _items("Brought forward 19060\nCBC 500") == [("Brought forward", 19060), ("CBC", 500)]


@pytest.mark.parametrize("line", [
    "Page 1 of 3", "SAMPLE HOSPITAL    Page 2 of 3", "Computer generated bill Page 1/3", "Printed by desk 4, Page No. 2 of 12", "City Hospital Page 1 0f 1",
    "Page of 1", "City Hospital Page 0i 1", "NOT REAL Paqo 1 0 1", "NOT REAL Page 10 1", "NOT REAL Page ! 0i 1", "NoT REAL Pago T0 1",
])
def test_a_page_number_is_not_a_charge(line):
    assert _items(line) == []


@pytest.mark.parametrize("line", ["Palient Name: Test Person  Bill No: SYN2026 0417", "Bed 007", "Admission: 03/09/2026  Discharge 09/09 2026"])
def test_a_number_that_cannot_be_a_price_is_not_a_charge(line):
    assert _items(line) == []


@pytest.mark.parametrize("line, item", [("Swab 0.50", ("Swab", 0.5)), ("Pharmacy bill no: 1234  500.00", ("Pharmacy bill no: 1234", 500.0)), ("Ward 09/09 2,026", ("Ward 09/09", 2026))])
def test_a_price_beside_such_a_number_stays(line, item):
    assert _items(line) == [item]


@pytest.mark.parametrize("line, item", [("Homepage charge 3", ("Homepage charge", 3)), ("Record copy per page 20", ("Record copy per page", 20)), ("Record copy per page 10 90", ("Record copy per page 10", 90)), ("B/F Catheter 900", ("B/F Catheter", 900))])
def test_a_charge_that_mentions_a_page_stays(line, item):
    assert _items(line) == [item]


@pytest.mark.parametrize("name, bare", [
    ("06/09/2026 Lipid Profile", "Lipid Profile"), ("12 06/09/2026 Lipid Profile", "Lipid Profile"), ("06-Sep-26 ECG", "ECG"), ("06 Sep 2026 ECG", "ECG"),
    ("2026-09-06 ECG", "ECG"), ("06.09.26 10:45 AM ECG", "ECG"), ("06/09/2026", "06/09/2026"), ("ECG 06/09/2026", "ECG 06/09/2026"),
    ("2D Echo", "2D Echo"), ("24 Hour Holter", "24 Hour Holter"), ("5 Fluorouracil", "5 Fluorouracil"), ("3 Sep Dressing", "3 Sep Dressing"),
])
def test_the_date_in_front_of_a_line_can_be_looked_past(name, bare):
    assert without_leading_date(name) == bare


def test_the_date_stays_in_the_name_that_is_shown():
    # The same test on two days is not a repeated line; the date is what tells them apart.
    assert _items("06/09/2026 ECG 300\n07/09/2026 ECG 300") == [("06/09/2026 ECG", 300), ("07/09/2026 ECG", 300)]


def _charges(text):
    return [i["charged"] for i in parse_line_items(text)]


# --- a figure that is part of a date or of a number ---


@pytest.mark.parametrize("line, charged", [
    ("Room Rent 03/09 2000", 2000), ("Room Rent 2026-09-03 2000", 2000), ("Vicryl 2-0 2050", 2050), ("Prolene 3-0 2015", 2015), ("Surgical Gloves 7.5 2000", 2000),
    ("Room Rent 4 500.00 2000", 2000), ("Meropenem 1g MR2010 11/27 2 1000.00 2000", 2000), ("Infusion pump 24/7 2000", 2000), ("खोली भाडे 12/09 2000", 2000),
    ("Doctor Visit 03/09 2026", 2026), ("Admission charges 03/09 2026", 2026), ("Room Rent from date 03/09 2026", 2026), ("Medicines on discharge 09/09 2026", 2026),
    ("ECG on discharge 09/09 2026", 2026), ("Nursing from 03/09 to date 05/09 2015", 2015), ("Admission 03/09 2000", 2000), ("Discharge 45/19 2026", 2026),
    ("Pharmacy: Medicines Discharge 09/09 2026", 2026), ("Discharge summary 09/09 2026", 2026),
])
def test_a_price_that_looks_like_a_year_stays(line, charged):
    assert _charges(line) == [charged]


@pytest.mark.parametrize("line", [
    "Discharge 09/09 2026", "DOA 03/09/2026 DOD 09/09 2026", "Admitted on 03.09 2026", "Bill date 03/09 2026", "Date: 03/09 2026", "Operation date 05/09 2026",
    "Patient Name: Test Person  Discharge Date: 09-09 2026", "UHID 1234 Discharged on 09/09 2026", "Consultant Dr Rao  Discharge 09/09 2026", "Room 302 Discharge 09/09 2026", "Ward 3  DOA: 03/09/2026  DOD: 09/09 2026", "दिनांक 03/09 2026",
])
def test_a_date_whose_last_slash_was_not_read_is_not_a_charge(line):
    assert _items(line) == []


@pytest.mark.parametrize("line, item", [
    ("Consultation Rs 0500", ("Consultation", 500)), ("ECG 0300", ("ECG", 300)), ("Registration 0100", ("Registration", 100)), ("UHID 12345 ECG 0300", ("UHID 12345 ECG", 300)),
    ("Pharmacy bill no: 1234 0500", ("Pharmacy bill no: 1234", 500)), ("Session no 3 0500", ("Session no 3", 500)), ("Bill No: SYN2026 Rs 0417", ("Bill No: SYN2026", 417)),
    ("Ward 0500", ("Ward", 500)), ("CBC 0045  250", ("CBC 0045", 250)),
])
def test_a_price_with_a_zero_in_front_stays(line, item):
    assert _items(line) == [item]


@pytest.mark.parametrize("line", [
    "Bill No: SYN2026 0417", "Bill No: SYN 2026 0417", "IP No: 2026 0417", "Invoice No INV-26 00123", "UHID: AB12 0099", "Reg. No. 26 0123", "Receipt no 0045",
    "Service code 0045", "Ward 3  Bill No: SYN2026  0417", "Room 012", "Bed No 007",
])
def test_the_end_of_a_bill_or_patient_number_is_not_a_charge(line):
    assert _items(line) == []


# --- page numbers ---


@pytest.mark.parametrize("line, item", [
    ("Photocopy charges 5/page 10 50", ("Photocopy charges 5/page 10", 50)), ("Xerox page 10 50", ("Xerox page 10", 50)), ("Record copies page 10 90", ("Record copies page 10", 90)),
    ("Photocopy page 1015", ("Photocopy page", 1015)), ("X-ray copy page 10 5", ("X-ray copy page 10", 5)), ("ICU chart page 10 25", ("ICU chart page 10", 25)),
    ("Photocopy page 5", ("Photocopy page", 5)), ("MRD page 20 40", ("MRD page 20", 40)), ("Page charges 100", ("Page charges", 100)), ("Copies 10 page 50", ("Copies 10 page", 50)),
    ("Unlisted thing page 10 90", ("Unlisted thing page 10", 90)), ("Record copies page 3 / 60", ("Record copies page 3 /", 60)),
])
def test_a_charge_for_copied_pages_stays(line, item):
    assert _items(line) == [item]


@pytest.mark.parametrize("line", [
    "Page: 1 of 2", "Page No: 1 of 2", "Page - 2 of 3", "Pg 1 of 3", "Pg. 2/3", "Page 1", "Page No 2", "पेज 1 of 3", "पेज 1", "पृष्ठ 1 of 3", "SAMPLE HOSPITAL Page: 1 of 2",
    "SAMPLE HOSPITAL Page 2", "Page 1 | 3", "Page 1 / 3", "Page 1of3", "PAGE 2 OF 13", "Lab Report Page 1 of 3", "Page 10 12", "City Hospital Page 1 01 3", "06/09/2026  Page 1",
])
def test_other_ways_to_write_a_page_number_are_not_charges(line):
    assert _items(line) == []


# --- running totals ---

_RUNNING = [
    "Brought forward from page 1", "Carried forward to page 2", "Total B/F from page 1", "Carry forward", "C/Fwd", "B/Fwd", "c.f.", "Balance C/D", "Total (carried forward)",
    "Cumulative Total", "Running Total", "Carried Forward to next page", "Brought forward from previous page", "Total carried forward to next page", "Balance C/F", "C/O", "B.F.",
    "Carried-forward", "Sub Total C/F", "C/F Total", "06/09/2026 Carried forward", "06/09/2026 C/F",
]


@pytest.mark.parametrize("label", _RUNNING)
def test_every_wording_of_a_running_total_is_left_out(label):
    text = f"CBC 500\nLFT 1000\n{label} 1500\nPage 1 of 2\n{label} 1,500.00\nX Ray 700\nTotal 2200"
    assert _items(text) == [("CBC", 500), ("LFT", 1000), ("X Ray", 700)]


def test_a_running_total_under_a_quantity_heading_is_left_out():
    text = "Description Qty Amount\nCBC 1 500\nLFT 1 1000\nBrought forward from page 1 1500\nX Ray 1 700"
    assert _charges(text) == [500, 1000, 700]


@pytest.mark.parametrize("label", ["Brought forward", "B/F", "Brought forward from page 1", "Total B/F", "Balance B/F", "C/F"])
@pytest.mark.parametrize("junk", ["SAMPLE HOSPITAL Ward 3", "No of days 4\nBed 12", "Consultation 500"])
def test_an_amount_for_pages_that_were_not_given_stays_after_another_line(label, junk):
    assert (label, 19060) in _items(f"{junk}\n{label} 19060\nCBC 500\nTotal 19560")


def test_only_the_first_mention_of_the_missing_pages_stays():
    text = "SAMPLE HOSPITAL Ward 3\nBrought forward 19060\nCBC 500\nCarried forward 19560\nBrought forward 19560\nLFT 1000\nTotal 20560"
    assert _items(text)[1:] == [("Brought forward", 19060), ("CBC", 500), ("LFT", 1000)]


def test_a_running_total_that_fits_the_page_or_an_earlier_one_is_left_out():
    each_page = "CBC 500\nLFT 9000\nC/F 9500\nX Ray 700\nECG 300\nC/F 1000\nMRI 4000"
    assert _charges(each_page) == [500, 9000, 700, 300, 4000]
    at_the_end = "CBC 500\nLFT 1000\nX Ray 7000\nB/F 1500\nTotal 8500"
    assert _charges(at_the_end) == [500, 1000, 7000]


def test_a_running_total_beside_a_line_that_was_not_read_is_left_out():
    # LFT 1000 is missing. Counting the running total would nearly double the bill.
    assert _charges("CBC 500\nMRI 4000\nCarried forward 5500\nBrought forward 5500\nX Ray 700") == [500, 4000, 700]


def test_the_total_of_the_bill_settles_a_doubtful_running_total():
    # 4300 on this page and 6000 on pages that were not given make the stated 10,300.
    text = "ECG 300\nMRI 4000\nBrought forward 6000\nCBC 700\n{} 11,000\n"
    assert _charges(text.format("Grand Total")) == [300, 4000, 6000, 700]
    assert _charges(text.replace("11,000", "7,000").format("Grand Total")) == [300, 4000, 700]


def test_old_dues_brought_forward_are_kept():
    assert _items("CBC 500\nBalance B/F 3000\nTotal 3500") == [("CBC", 500), ("Balance B/F", 3000)]
    assert _items("CBC 2000\nBalance brought forward 3000\nTotal 5000") == [("CBC", 2000), ("Balance brought forward", 3000)]
    assert _items("CBC 500\nPrevious dues B/F 3000\nTotal 3500") == [("CBC", 500), ("Previous dues B/F", 3000)]


@pytest.mark.parametrize("name", ["C/O chest pain", "B/F Catheter", "C/O Dr Rao Visit", "C/F Lens", "B/O Sunita NICU", "Baby B/O Rao", "Cumulative Dose Study"])
def test_a_charge_that_opens_like_a_running_total_stays(name):
    assert _items(f"CBC 500\n{name} 500") == [("CBC", 500), (name, 500)]


@pytest.mark.parametrize("line", ["B/F 19060", "C/F 19060", "B/F: Rs 19,060.00"])
def test_a_short_wording_on_the_first_line_stands_for_the_missing_pages_too(line):
    assert _charges(f"{line}\nCBC 500") == [19060, 500]


@pytest.mark.parametrize("row", ["Room 1 {0} {0}", "Room  {0}  {0}", "Room 1 {0}"])
def test_a_table_row_with_thousands_of_digits_does_not_stop_the_bill(row):
    for heading in ("Item Rate Amount", "Item Qty Amount", "Item Qty Rate Amount"):
        for digits in ("1" * 400, "9" * 5000):
            assert _items(f"CBC 500\n{heading}\n{row.format(digits)}")[0] == ("CBC", 500)
            assert extract_total_amount(f"Total 500\nTotal {digits}") == 500


# --- a date in front of the name ---


@pytest.mark.parametrize("line", [
    "06/09/2026 Discount 500", "06/09/2026 Advance paid 5000", "06/09/2026 Total 5000", "06-Sep-26 Grand Total 5000", "12 06/09/2026 Balance due 500", "06/09/2026 GST 90",
])
def test_a_dated_total_or_payment_is_not_a_charge(line):
    assert _items(line) == []


def test_the_rules_about_a_name_look_past_the_date():
    assert is_summary_line("06/09/2026 Discount") and not is_summary_line("06/09/2026 Dressing")
    assert names_a_section_total("06/09/2026 Lab Total") and names_a_section_total("06/09/2026 Carried forward")
    assert not names_a_section_total("06/09/2026 Bilirubin Total")
    assert looks_like_medicine("06/09/2026 Dolo 650") and looks_like_medicine("1 06/09/2026 Pan 40")
    assert not looks_like_medicine("06/09/2026 Room 302") and not looks_like_medicine("06/09/2026 ECG")


def test_a_dated_section_total_is_left_out_and_a_dated_medicine_is_one():
    assert _items("06/09/2026 CBC 500\n06/09/2026 LFT 1000\n06/09/2026 Lab Total 1500") == [("06/09/2026 CBC", 500), ("06/09/2026 LFT", 1000)]
    found = run_heuristic_extraction_fallback("06/09/2026 Dolo 650 30.00\n06/09/2026 ECG 300.00")
    assert [m["name"] for m in found.medicines] == ["06/09/2026 Dolo 650"] and [p["name"] for p in found.procedures] == ["06/09/2026 ECG"]


@pytest.mark.parametrize("name", [
    "5 Decadron 20 mg", "1 Novorapid 10 ml", "1 Augmentin 30 ml", "2 Marcaine 20 ml", "1 Septran 20 ml", "1 Octagam 50 ml", "10/20/30 Needle set", "06/09/2026 500", "24 Hour Holter",
])
def test_a_medicine_is_not_taken_for_a_month(name):
    assert without_leading_date(name) == name


@pytest.mark.parametrize("name, bare", [
    ("06/09/2026 2 D Echo", "2 D Echo"), ("06/09/2026 1 ECG", "1 ECG"), ("06/09/2026 24 Hour Holter", "24 Hour Holter"), ("06/09/2026 3 Sep Dressing", "3 Sep Dressing"),
    ("06/09/2026 1. ECG", "ECG"), ("06/09/2026 2) 2 D Echo", "2 D Echo"), ("06/09/2026 5 Fluorouracil", "5 Fluorouracil"), ("6 September 2026 ECG", "ECG"), ("6 Sept 26 ECG", "ECG"),
    ("6-May-2026 ECG", "ECG"), ("06/09/2026 - 08/09/2026 Room Rent", "Room Rent"), ("06/09/2026 to 08/09/2026 Room Rent", "Room Rent"), ("06/09/2026 कमरे का किराया", "कमरे का किराया"),
])
def test_a_number_that_belongs_to_the_name_stays_when_the_date_goes(name, bare):
    assert without_leading_date(name) == bare


# --- amounts that no bill prints ---

_IMPOSSIBLE = [
    "ECG  36,84", "ECG  3300,001", "ECG  1,2,500", "ECG  25,00", "ECG: Rs 1,50,00", "ECG  5,,500", "ECG  123,45,678", "ECG  9 000.00", "ECG  7900 00", "ECG  000", "ECG  300 . 001",
    "ECG  200, 001", "ECG  300 . 05", "ECG  1  36,84  36,84", "ईसीजी  36,84", "06/09/2026 ECG  9 000.00",
]


@pytest.mark.parametrize("line", _IMPOSSIBLE)
def test_an_amount_that_no_bill_prints_gives_no_charge_and_is_reported(line):
    for heading in ("", "Item Qty Amount\n", "Item Rate Amount\n", "Item Qty Rate Amount\n"):
        text = f"CBC 500\n{heading}{line}\nX Ray 700"
        assert _items(text) == [("CBC", 500), ("X Ray", 700)]
        assert has_unread_amounts(text)
        assert read_bill_facts(text, complete=True)["complete"] is False


@pytest.mark.parametrize("line, charged", [
    ("ECG 1,500", 1500), ("ECG 1,63,000", 163000), ("ECG 163,000.00", 163000), ("ECG 1,234,567", 1234567), ("ECG 12,34,567.50", 1234567.5), ("ECG: 1,500/-", 1500), ("ECG 500,", 500),
    ("ECG 0", 0), ("ECG 0.00", 0), ("ECG 0300", 300), ("CT Scan  1 500.00", 500), ("ECG  2, 500.00", 500), ("Swab 0.50", 0.5), ("Room 5, 0300", 300),
])
def test_an_amount_that_can_be_printed_stays(line, charged):
    assert _charges(line) == [charged]
    assert not has_unread_amounts(line)


def test_a_total_that_cannot_be_read_is_not_the_total_of_the_bill():
    text = "CBC 500\nECG 3184\nTotal 36,84"
    assert extract_total_amount(text) == 0 and has_unread_amounts(text)
    assert extract_total_amount("Sub Total 3,684\nGrand Total 36 , 000") == 3684


@pytest.mark.parametrize("line", ["Page 1 of 2", "Bill No: SYN2026 0417", "Contact: 022 000", "Bed No 00", "Pune 411 001", "Patient: 3,4", "Discharge 09/09 2026"])
def test_a_number_that_is_not_an_amount_is_not_reported_as_unread(line):
    assert not has_unread_amounts(line)


@pytest.mark.parametrize("line", ["Time 10:30", "Bill Time: 10:00", "Printed on 06/09/2026 10:00", "Bill Date: 06/09/2026 10:30:15", "Discharged 06 Sep 2026 at 9:05", "Reported 10:00", "2026-09-06T10:00:00"])
def test_a_time_of_day_is_neither_a_charge_nor_an_unread_amount(line):
    assert _items(line) == [] and not has_unread_amounts(line)


@pytest.mark.parametrize("line, charged", [("Dolo 650:33", 33), ("Ward 12:500", 500), ("Pan 40:30", 30), ("Room 12:50", 50), ("Visit 06/09/2026: 50", 50), ("Overtime 10: 30", 30)])
def test_a_price_behind_a_colon_is_not_a_time(line, charged):
    assert _charges(line) == [charged]


# --- "/-" behind a price ---


@pytest.mark.parametrize("line, item", [
    ("ICU Bed  4,500.00/-", ("ICU Bed", 4500)), ("ICU Bed 4500/-", ("ICU Bed", 4500)), ("ICU Bed 4,500/=", ("ICU Bed", 4500)), ("ICU Bed  4,500  /-", ("ICU Bed", 4500)),
    ("ICU Bed 4500 /- only", ("ICU Bed", 4500)), ("Dolo 650 30/-", ("Dolo 650", 30)), ("खाट 4,500/-", ("खाट", 4500)), ("06/09/2026 ECG 300/-", ("06/09/2026 ECG", 300)),
])
def test_the_indian_mark_behind_an_amount_makes_it_a_price(line, item):
    assert _items(line) == [item]


@pytest.mark.parametrize("line", ["Total 4,500/-", "ICU Bed 36,84/-", "Dolo 650 paid", "Pan 40 (Strip of 15)", "BP 120/80 -", "Adult/-"])
def test_the_mark_does_not_make_everything_a_charge(line):
    assert _items(line) == []


def test_the_total_of_the_bill_may_carry_the_mark():
    assert extract_total_amount("ECG 300/-\nTotal 4,500/-") == 4500 and extract_total_amount("Grand Total: Rs. 4,500.00/=") == 4500


# --- totals and payments below the lines ---


@pytest.mark.parametrize("line", [
    "Total 6,550.00 Total 20,430.00", "Total 6,550.00  Total  20,430.00", "Total (A) 6,550 Total (B) 20,430", "Sub Total 6,550 Grand Total 26,980", "Total: Rs 6,550 Total: Rs 20,430",
    "Total 6,550 Discount 550 Net 6,000", "Lab Total 1,500 Pharmacy Total 5,000", "Total Qty 12 5,000", "एकूण 6,550 एकूण 20,430",
])
def test_a_line_of_totals_and_figures_only_is_not_a_charge(line):
    assert _items(line) == []


def test_two_totals_on_one_line_are_not_the_total_of_the_bill():
    text = "ECG 6,550\nMRI 20,430\nTotal 6,550.00 Total 20,430.00"
    assert extract_total_amount(text) == 0
    assert read_bill_facts(text, complete=True)["complete"] is False
    assert extract_total_amount(text + "\nGrand Total 26,980") == 26980
    assert read_bill_facts(text + "\nGrand Total 26,980", complete=True)["complete"] is True


@pytest.mark.parametrize("line", [
    "Bill Amount 26,980", "Hospital Bill Amount: 26,980", "Bill Amount (Rs) 26,980", "Bill Amt. 26,980", "Less Advance 5,000", "Less: Advance 5,000", "Less Discount 500", "Less - Amount paid 500",
    "Less advance received on 03/09/2026 5,000", "06/09/2026 Less Advance 5,000",
])
def test_a_bill_amount_or_a_payment_is_not_a_charge(line):
    assert _items(line) == []


@pytest.mark.parametrize("line, item", [
    ("Advance life support 5000", ("Advance life support", 5000)), ("Bill processing charges 100", ("Bill processing charges", 100)), ("Pharmacy Bill Amount 500", ("Pharmacy Bill Amount", 500)),
    ("Less than 24 hours stay 500", ("Less than 24 hours stay", 500)), ("Total T3 500", ("Total T3", 500)), ("Total Bilirubin 300 Total Protein 400", ("Total Bilirubin 300 Total Protein", 400)),
    ("Total Pharmacy Charges 5000", ("Total Pharmacy Charges", 5000)), ("Total Knee Replacement 2 5000", ("Total Knee Replacement 2", 5000)), ("Net 12 inch 500", ("Net 12 inch", 500)),
])
def test_a_charge_with_the_words_of_a_total_or_payment_stays(line, item):
    assert _items(line) == [item]


# --- hostile lines ---


@pytest.mark.parametrize("part", [
    " ", "- ", ":", ":-", ":1", "1 ", " 0", " 01", "0 ", "page ", "Page 1 ", "page:", "page  no.  ", "Page 0 ", "Bill No ", "UHID 1 ", "Discharge ", "Discharge 09/09 ", "06/09/2026 ", "C/F ",
    "Carried ", "carried forward  ", "total ", "(", ". ", "1", "0", "a", "पेज ", ",", ",11", ",111", "1 , ", "/-", "1/- ", "Total 1 ",
])
def test_a_very_long_line_is_read_quickly(part):
    # Names that are stored are looked at again by other packages, so each rule must hold on its own, not only behind _squeeze.
    rules = [without_leading_date, names_a_section_total, is_summary_line, has_unread_amounts, line_items._names_a_running_total, line_items._is_page_number, line_items._ends_in_an_identifier]
    for head in ("", "06/09/2026", "06/09/2026 ", "Page ", "Page 1", "Bill No: ", "Total ", "Carried forward"):
        line = (head + part * 20_000)[:20_000]
        for rule in rules:
            for end in (" 5 ab", " 0417", " 09/09 2026x"):
                start = time.perf_counter()
                rule(line + end)
                assert time.perf_counter() - start < 1, (rule.__name__, head, end)


def test_a_place_with_thousands_of_digits_behind_it_does_not_stop_the_bill():
    for line in ("Pune " + "4" * 4400, "Near Road " + "1" * 100_000, "पुणे " + "4" * 4400):
        assert _items(f"CBC 500\n{line}\nECG 300") == [("CBC", 500), ("ECG", 300)]


@pytest.mark.parametrize("text", ["total " * 17_000, "net " * 25_000, " " * 100_000 + "x", "Total 5\n" + "Total 1 Total 2\n" * 5_000])
def test_the_total_of_a_bill_made_to_be_slow_is_looked_for_quickly(text):
    start = time.perf_counter()
    extract_total_amount(text)
    has_unread_amounts(text)
    assert time.perf_counter() - start < 3


def test_a_total_far_from_its_label_is_still_found():
    assert extract_total_amount("Total" + " " * 500 + "4,500.00") == 4500


@pytest.mark.parametrize(
    "line",
    ["Phone 020 2612 3456", "Phone: 020-2612 3456", "Tel. 020 26123456", "Mobile No 98220 12345", "Mob: 98220 12345", "Fax 020 2612 3457",
     "Contact No. 98220 12345", "Ph 020 2612 3456", "फोन 020 2612 3456", "Helpline 1800 123 4567"],
)
def test_a_phone_number_is_no_charge(line):
    assert parse_line_items(line) == []


@pytest.mark.parametrize(
    ("line", "amount"),
    [("Telemetry monitoring 2500", 2500), ("Phone charges 300", 300), ("Mobile X-Ray 450", 450), ("Contact lens 1200", 1200), ("Telephone consultation 500", 500)],
)
def test_a_charge_that_starts_like_a_phone_label_stays(line, amount):
    assert _items(line) == [(line.rsplit(" ", 1)[0], amount)]


@pytest.mark.parametrize("line", ["Diet Charges  3 180.00 ?", "CBC 500\nECG  1 300 ?\nTotal 800", "Total  1 500.00 ?"])
def test_an_amount_held_back_as_unclear_marks_the_bill(line):
    assert has_unread_amounts(line)
    assert all("?" not in item for item, _ in _items(line))


@pytest.mark.parametrize("line", ["Is the claim payable ?", "CBC 500", "Any allergy ? No"])
def test_a_question_mark_alone_does_not(line):
    assert not has_unread_amounts(line)


def test_a_running_total_left_out_on_a_guess_marks_the_bill():
    text = "Medicines 9000\nImplant 12000\nBrought forward 19060\n"
    assert _items(text) == [("Medicines", 9000), ("Implant", 12000)]
    assert has_unread_amounts(text)
    assert not has_unread_amounts("Medicines 9000\nImplant 12000\nBrought forward 21000\n")


def test_an_equal_running_total_stays_out_and_marks_the_bill_when_the_total_leaves_room_for_it():
    # The first is a bill with an earlier page that was not given, in the others a tax or an unread charge has that amount.
    for text, left_out in [
        ("Room Rent 4500\nECG 300\nB/F from page 1 4800\nCBC 250\nTotal 9850", 4800),
        ("Room rent 5000\nCarried forward 5000\nMRI 4000\nECG ?00\nTotal 14000", 5000),
        ("Pharmacy 900\nCarried forward 900\nMRI 9000\nCGST 450\nSGST 450\nTotal 10800", 900),
    ]:
        assert not any("orward" in item or "B/F" in item for item, _ in _items(text))
        assert sum(amount for _, amount in _items(text)) + left_out == extract_total_amount(text)
        assert has_unread_amounts(text)
    text = "Room Rent 4500\nECG 300\nB/F 4800\nCBC 250\nTotal 5050"
    assert _items(text) == [("Room Rent", 4500), ("ECG", 300), ("CBC", 250)]
    assert not has_unread_amounts(text)


@pytest.mark.parametrize(
    "text",
    ["Room rent 5000\nGST 250\nCarried forward 5250\nBrought forward 5250\nECG 300\nTotal 5550",
     "Room rent 5000\nDiscount 500\nCarried forward 4500\nECG 300\nNet Payable 4800",
     "Inj Pan 1,000.00\nReturn Inj Pan (96.00)\nCarried forward 904.00\nBrought forward 904.00\nIV Set 100.00\nTotal 1,004.00"],
)
def test_a_tax_or_discount_before_a_running_total_is_no_doubt(text):
    assert not any("forward" in item for item, _ in _items(text))
    assert not has_unread_amounts(text)


@pytest.mark.parametrize(
    "line", ["Telephone 3 1000 3000", "Cell  2  1200  2400", "Contact  10  150  1500", "Fax 10 1500 15000", "Phone 2026-12-01 150"]
)
def test_a_phone_charge_with_quantity_and_rate_stays(line):
    assert [amount for _, amount in _items(line)] == [float(line.split()[-1])]


@pytest.mark.parametrize(
    "line", ["Telephone 01-12-2026 150", "Mobile 01/12/2026 1,200", "Phone 01/12 2000", "Contact No 12 1,50,000", "Fax 01.12.2026 2000"]
)
def test_a_phone_charge_with_a_date_stays(line):
    assert [amount for _, amount in _items(line)] == [float(line.rsplit(" ", 1)[1].replace(",", ""))]


@pytest.mark.parametrize("line", ["Ph. (020) 26123456", "Phone/Fax 020 2612 3456", "Tel No: +91 20 2612 3456"])
def test_more_ways_to_print_a_phone_number(line):
    assert _items(line) == []


@pytest.mark.parametrize(
    "line",
    ["Gross Amount 26,980", "TPA Approved Amount 20,000", "Balance Payable by Patient 6,980", "Advance Received 5,000", "Advance Paid 5,000",
     "Refund Amount 500", "Total Claimed 26,980", "Less Deductions 300", "Less: Deduction 300", "Grand Tocal 392", "Grand Tota1 392", "Grand Totai 392"],
)
def test_lines_about_payment_are_not_charges(line):
    assert _items(line) == []


@pytest.mark.parametrize(
    "line",
    ["Subtotal Thyroidectomy 40000", "Sub-total Gastrectomy 60000", "TPA Processing Fee 500", "Advanced Wound Dressing 900", "Grand Rounds Visit 800",
     "Refundable Kit Charge 200", "Gross Examination 700"],
)
def test_charges_that_share_a_word_with_them_stay(line):
    assert _items(line) == [(line.rsplit(" ", 1)[0], float(line.rsplit(" ", 1)[1]))]
