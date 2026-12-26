"""Figures as the OCR engine writes them, put back into the form that is printed (ADR-051)."""

import time

import pytest

from kadi.line_items import parse_line_items
from kadi.ocr.figures import tidy_figures, tidy_row


@pytest.mark.parametrize("read, printed", [
    ("1, 500 . 00", "1,500.00"), ("68 , 000.00", "68,000.00"), ("3 , 96, 910 . 00", "3,96,910.00"), ("4 ,500 . 00", "4,500.00"), ("4, 500", "4,500"),
    ("250 . 50", "250.50"), ("163, 000.00", "163,000.00"),
    ("2.100.00", "2,100.00"), ("6.500,00", "6,500.00"), ("1.63.000.00", "1,63,000.00"), ("1,500,00", "1,500.00"), ("1. 500.00", "1,500.00"),
    ("2.04,000", "2,04,000"), ("2,04.000", "2,04,000"), ("3.40, 000", "3,40,000"),
    ("300,00", "300.00"), ("90,00", "90.00"), ("90 _ 00", "90.00"), ("4500,00", "4500.00"), ("1,.500", "1,500"), ("900,.00", "900.00"),
    ("900 _ 00", "900.00"), ("120 00", "120.00"), ("7900 00", "7900.00"), ("1,500 00", "1,500.00"), ("9.990 00", "9,990.00"),
    ("Rs 1, 500 . 00", "Rs 1,500.00"), ("₹1, 500.00", "₹1,500.00"), ("१, ५०० . ००", "१,५००.००"), ("१२० ००", "१२०.००"),
])
def test_a_price_gets_its_printed_form(read, printed):
    assert tidy_figures(read) == printed


@pytest.mark.parametrize("read, printed", [
    ("250.00|", "250.00"), ("500.00 |", "500.00"), ("1,500.00|", "1,500.00"), ("|1,500.00", "1,500.00"), ("| 1, 500.00 |", "1,500.00"), ("| Rs 500.00", "Rs 500.00"),
    ("250.00l", "250.00"), ("1,500.00 I", "1,500.00"), ("ECG 900.00 |", "ECG 900.00"), ("250.50|", "250.50"), ("230|", "230"),
])
def test_a_table_rule_at_the_edge_is_taken_off(read, printed):
    assert tidy_figures(read) == printed


@pytest.mark.parametrize("read, printed", [("1,5OO.00", "1,500.00"), ("2l0.00", "210.00"), ("1,2I0.00", "1,210.00"), ("99,O00", "99,000"), ("2l,500.00", "21,500.00")])
def test_a_letter_inside_a_figure_is_a_digit(read, printed):
    assert tidy_figures(read) == printed


@pytest.mark.parametrize("text", [
    "S1,500.00", "S00.00", "S500.00", "S.500", "l,500.00", "l1,500.00", "I.12", "O.500", "1,50O", "1,500.0O", "46O",  # at the edge: a sign, a rule or a digit
    "2l500.00", "2I5.00", "2l0.50", "2l1l0.00", "2|500.00", "1|500.00",  # the rule between a quantity and a rate
    "2O0", "IO", "S00", "5O2",
])
def test_a_letter_that_may_be_something_else_is_left_alone(text):
    assert tidy_figures(text) == text


@pytest.mark.parametrize("text", [
    "1,500.00", "1500.00", "230", "0.500", "03/09/2026", "03.09.2026", "7.5", "2 40", "1 500", "HIV I & II", "Plot 12, Sample Nagar", "98.6", "10.5", "12 000", "|", "",
    "300.001", "50 ,001", "14,.001", "20,O01", "8,500.001", "25,000.001", "68.000", "2.100", "225.000", "72.500", "8,500,001", "1.63.000", "12,500.000", "2.04,001", "192.168.100", "1. 500", "162.77I",
    "5000|", "| 20000",  # 50.00 and 200.00 whose point was not seen, or 50001 "10.12.100",
    "10 00", "90 00", "2 500 00",  # "10 00" is a quantity and a rate, or a time
    "3, 4", "3, 4, 5", "650, 30", "650,30", "100, 200", "100, 200, 30", "3, 100, 200", "12, 05", "11,12", "3,45", "1,50", "1,50,00", "03 . 09 . 2026", "05 . 12",
    "(500.00)", "(1, 500 . 00)", "- 1, 500.00", "-1, 500.00", "1, 500.00-", "(500.00|", "1, " * 40, "9" * 60, "9" * 60 + ".00",
])
def test_what_may_be_something_else_is_left_alone(text):
    assert tidy_figures(text) == text


@pytest.mark.parametrize("text", [
    "Ward 4, 2000", "Dolo 650, 30", "Visits 3, 4, 5, 800", "Nursing day 2, 500.00", "Nursing day 2, 500 . 00", "Date: December 5, 2026", "Room Rent 03/09, 1500",
    "1. 2D Echo", "Plot 12 , Sample Nagar", "Surgical Gloves 7 .5", "Ward 4 500 . 00", "Admitted on 12 . 05", "Seen 12 . 05 . 26", "Refund - 500 . 00", "Dolo 650 |",
    "Hepatitis B | C",
])
def test_figures_beside_words_are_left_alone(text):
    assert tidy_figures(text) == text
    assert tidy_row(text) == text


@pytest.mark.parametrize("read, printed", [
    ("ECG 900 . 00", "ECG 900.00"), ("ECG: 900 .00", "ECG: 900.00"), ("X Ray Chest 1,500. 50", "X Ray Chest 1,500.50"), ("ECG Rs. 900 . 00 |", "ECG Rs. 900.00"),
    ("दवाई 900 . 00", "दवाई 900.00"),
])
def test_only_the_paise_at_the_end_of_a_line_are_closed_up(read, printed):
    assert tidy_figures(read) == printed


def test_a_price_read_in_two_pieces_is_put_together():
    assert tidy_row("Diet Charges  6 , 000") == "Diet Charges  6,000"
    assert tidy_row("Syringe 10ml  2  4 , 500 . 00  9, 000.00") == "Syringe 10ml  2  4,500.00  9,000.00"


def test_a_table_rule_in_a_cell_of_its_own_is_taken_off_behind_a_price():
    assert tidy_row("ECG  900.00  |") == "ECG  900.00"
    assert tidy_row("Dolo 650  |") == "Dolo 650  |"


@pytest.mark.parametrize("row, amount", [
    ("CT Scan  5  300.00  1 500.00", "1,500.00"), ("Syringe  1  1,200.00  1 200.00", "1,200.00"), ("Appendectomy  5  68,000.00  3,40,( 000.00", "3,40,000.00"),
    ("X Ray  4  300  1 200", "1,200"), ("X Ray  4  300  1200|", "1,200"), ("X Ray  5  43.00  2l5.00", "215.00"),
    ("Resident Doctor Charges  1,200.00  1 200.00", "1,200.00"),  # the quantity was not read
    ("CT Scan  5  300.00  S1,500.00", "1,500.00"),
    ("Appendectomy  1  68,000.00  68.000", "68,000"), ("Appendectomy  68,000.00  68.000", "68,000"), ("Bed  30  2,100  63.000", "63,000"),
    ("Saline  2  225.00  450.000", "450.00"), ("Saline  3  24.20  72.600", "72.60"),
    ("Dressing  2  150.00  300.001", "300.00"), ("Stent  1  25,000.00  25,000.001", "25,000.00"), ("Oxygen  5  1,700  8,500.001", "8,500.00"),
])
def test_quantity_times_rate_settles_what_was_printed(row, amount):
    assert tidy_row(row).split("  ")[-1] == amount


@pytest.mark.parametrize("row", [
    "CT Scan  5  300.00  500.00",
    "CT Scan  9  " + "9" * 60 + "  1500.00",
    "Room  1  500  500",
    "Patient Name: Test Person  Bill No: 1 500",
    "Saline  225.00  225.000",
    "Saline  2  225.000  450.000", "Dressing  1  300.001  300.001", "Body Weight  72.500", "Total Qty  12.000",  # a rate in doubt proves nothing
    "X Ray  2  230  46O",
    "Pan 40 Inj  2  250.00  (500.00)", "Pan 40 Inj  2  750.00  (1 500.00)", "Pan 40 Inj  2  750.00  -1 500.00", "Pan 40 Inj  2  750.00  1 500.00)",
    "Pan 40 Inj  2  750.00  − 1 500.00",
])
def test_a_row_that_settles_nothing_is_left_alone(row):
    assert tidy_row(row) == row


@pytest.mark.parametrize("row", [
    "CT Scan  1 500.00", "CT Scan  5  300.00  1 600.00", "Serum Creatinine  2.200  2 200", "ICU Bed Charges  1,500  4 500", "NS 500ml  200  3 600", "Dressing  3  200 400.00", "Oxygen  1 12,000.00", "ECG  Rs 1 500.00",
    "Syringe  12.00  1 200",  # a quantity of 100 that was not read, not 12.00
    "Tablet  2  6.00  1 200", "Saline  3.20  7 50", "Saline  20,100 87", "Saline  1316, 50", "Saline  1.500 50",
    "ECG  200, 001", "ECG  300 . 001", "ECG  2400 001", "ECG  9 000.00", "Discount  5  0  0 00",
    "CT Scan  9  " + "9" * 60 + "  1 500.00", "CT Scan  " + "9" * 60 + "  300.00  1 500.00",
])
def test_a_price_that_may_be_a_quantity_and_a_price_is_no_charge(row):
    assert tidy_row(row) == row + " ?"
    assert parse_line_items(tidy_row(row)) == []
    assert parse_line_items("Item  Qty  Rate  Amount\n" + tidy_row(row)) == []  # nor is the rate charged instead


@pytest.mark.parametrize("row, amount", [
    ("Liver Function Test  1,200.00  1 1,200.00", 1200), ("Doctor Charges  1,200.00  1, 1,200.00", 1200), ("Dressing  4  0, 600.00", 600), ("ICU Bed  3  1,500  4 4500", 4500),
    ("Appendectomy  68,000.00 3,40,000.00", 340000), ("Saline  12.00 360.00", 360), ("Saline  40.00 500.00", 500), ("Dressing  2  200 400.00", 400), ("CT Scan  5  300.00  1 500.00", 1500), ("ECG  2, 500.00", 2500),
])
def test_two_figures_that_cannot_be_one_price_are_read_as_two(row, amount):
    assert not tidy_row(row).endswith("?")
    assert [item["charged"] for item in parse_line_items(tidy_row(row))] == [amount]


@pytest.mark.parametrize("row", ["Patient Name: Test Person  Bill No: 1 500", "1 500", "Aadhaar  1234 5678 9012", "Phone  022 23456789", "Dolo 650  Strip of 15"])
def test_a_row_without_a_loose_price_gets_no_mark(row):
    assert tidy_row(row) == row


@pytest.mark.parametrize("piece", ["1, ", "1 . ", " ", "|", "9", "a 1 . ", "l", "1,00", "  1", ". ", "S", "| ", "(1"])
def test_a_long_line_takes_no_time(piece):
    text = "ECG " + piece * (100_000 // len(piece)) + "x"
    start = time.perf_counter()
    tidy_figures(text), tidy_row(text), tidy_figures(text[4:]), tidy_row("ECG  2  300.00  " + text[4:-1])
    assert time.perf_counter() - start < 2


@pytest.mark.parametrize(
    "row",
    ["Syringe  20  45 900", "Diet  3  60 180", "Syringe  4 45 180", "Injection  12  8.50 102.00", "Gloves  2 200 400"],
)
def test_a_product_in_narrow_columns_is_clear(row):
    assert tidy_row(row) == row


@pytest.mark.parametrize("row", ["Implant  150  2 300", "Diet  3 180.00", "Diet  4 45 190"])
def test_without_a_product_the_last_figure_stays_unclear(row):
    assert tidy_row(row) == row + " ?"
