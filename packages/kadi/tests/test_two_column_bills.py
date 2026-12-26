"""Two lists of charges printed side by side are read one after the other, and a table with many columns stays whole (ADR-051)."""

import time

import fitz
import pytest

from kadi.layout import rows_from_boxes
from kadi.line_items import parse_line_items
from kadi.ocr.ocr_parser import parse_document

LEFT = [("ICU Bed", "4,500.00"), ("Nursing Care", "900.00"), ("Diet", "350.00"), ("Serum Creatinine", "120.00"), ("Urine Routine", "80.00")]
RIGHT = [("ECG", "300.00"), ("2D Echo", "1,500.00"), ("OT Charges", "18,000.00"), ("IV Set", "150.00")]
XS = (40, 200, 310, 480)
HEADING = ("Description", "Amount", "Description", "Amount")


def _pdf(rows, xs, size=9, step=16):
    """``rows`` of cells at ``xs``. A row may also be ``(its own xs, cells)``."""
    doc = fitz.open()
    page = doc.new_page()
    for index, row in enumerate(rows):
        own, cells = row if row and isinstance(row[0], tuple) else (xs, row)
        for x, cell in zip(own, cells):
            if cell:
                page.insert_text((x, 80 + index * step), cell, fontsize=size)
    data = doc.tobytes()
    doc.close()
    return data


def _text(rows, xs=XS):
    return parse_document(_pdf(rows, xs), "bill.pdf")["full_text_content"]


def _read(rows, xs=XS):
    return [(i["item"], i["charged"]) for i in parse_line_items(_text(rows, xs))]


def _money(pairs):
    return [(n, float(a.replace(",", ""))) for n, a in pairs]


def _whole(rows):
    """The text of a table that is read straight across."""
    return ["  ".join(c for c in (row[1] if row and isinstance(row[0], tuple) else row) if c) for row in rows]


def _side_by_side(heading=HEADING):
    rows = [heading] if heading else []
    rows += [(*left, *right) for left, right in zip(LEFT, [*RIGHT, ("", "")])]
    return [*rows, ("Grand Total", "", "", "25,900.00")]


# --- Two real lists ----------------------------------------------------------------
@pytest.mark.parametrize("heading", [
    HEADING,
    ("Particulars", "Rs.", "Particulars", "Rs."),
    ("Item Name", "Net Amount", "Item Name", "Net Amount"),
    ("Description of Services", "Amt (Rs)", "Description of Services", "Amt (Rs)"),
    ("Charges", "Amount", "Charges", "Amount"),
    ("Investigation", "Charges", "Investigations", "Charges"),
    ("Descriptlon", "Amount", "Description", "Amount"),  # one letter misread
])
def test_the_second_column_follows_the_first(heading):
    assert _read(_side_by_side(heading)) == _money(LEFT + RIGHT)


def test_the_grand_total_below_both_columns_stays_one_line():
    assert "Grand Total  25,900.00" in _text(_side_by_side())


def test_a_section_heading_beside_a_charge_does_not_join_it():
    rows = _side_by_side()
    rows.insert(3, ("LABORATORY", "", "X Ray Chest", "230.00"))
    assert ("X Ray Chest", 230.0) in _read(rows)


def test_a_heading_beside_the_last_charge_does_not_join_it():
    rows = _side_by_side()
    rows.insert(-2, ("RADIOLOGY", "", "Foley Catheter", "75.00"))
    rows[-2:-1] = [("MRI", "4,000.00", "", "")]
    assert _read(rows) == _money(LEFT[:4] + [("MRI", "4,000.00")] + RIGHT + [("Foley Catheter", "75.00")])


def test_two_section_headings_beside_each_other_do_not_end_the_lists():
    rows = _side_by_side()
    rows.insert(3, ("LAB CHARGES", "", "OT CHARGES", ""))
    assert _read(rows) == _money(LEFT + RIGHT)


def test_the_lines_above_the_table_keep_their_order():
    rows = [("Patient Name: Test Person", "", "Bill No: SYN/1", ""), *_side_by_side()]
    assert _text(rows).splitlines()[0] == "Patient Name: Test Person  Bill No: SYN/1"


@pytest.mark.parametrize("lead,before,after", [
    ("Sr", "{}", "{}"),
    ("S.No", "{}.", "{}."),
    ("#", "{}", "{}"),
    ("Code", "102{}", "204{}"),
    ("Item Code", "LB{}", "RD{}"),
    ("Date", "0{}/09/2026", "1{}/09/2026"),
    ("Date", "0{}.09.2026", "1{}.09.2026"),
])
def test_a_serial_a_code_or_a_date_stays_with_the_name_behind_it(lead, before, after):
    xs = (30, 95, 200, 300, 365, 480)
    rows = [(lead, "Description", "Amount") * 2]
    rows += [(before.format(i), *left, after.format(i), *right) for i, (left, right) in enumerate(zip(LEFT, RIGHT), 1)]
    lines = _text(rows, xs).splitlines()
    assert lines[1] == f"{before.format(1)}  ICU Bed  4,500.00"
    assert lines[6] == f"{after.format(1)}  ECG  300.00"
    assert [amount for _, amount in _read(rows, xs)] == [amount for _, amount in _money(LEFT[:4] + RIGHT)]


def test_a_serial_that_the_heading_does_not_name_stays_with_the_name_behind_it():
    rows = [((60, 200, 330, 480), HEADING)]
    rows += [(str(i), *left, str(i + 6), *right) for i, (left, right) in enumerate(zip(LEFT, RIGHT), 1)]
    lines = _text(rows, (40, 60, 200, 300, 330, 480)).splitlines()
    assert lines[1] == "1  ICU Bed  4,500.00" and lines[6] == "7  ECG  300.00"


def test_quantity_and_rate_on_both_sides():
    xs = (30, 140, 170, 230, 300, 410, 440, 500)
    rows = [("Item", "Qty", "Rate", "Amount") * 2]
    rows += [(a, "1", b, b, c, "1", d, d) for (a, b), (c, d) in zip(LEFT, RIGHT)]
    assert _read(rows, xs) == [(f"{n} (Qty 1)", a) for n, a in _money(LEFT[:4] + RIGHT)]


def test_amounts_written_with_a_stroke():
    rows = [HEADING] + [(a, b + "/-", c, d + "/-") for (a, b), (c, d) in zip(LEFT, RIGHT)]
    assert _text(rows).splitlines()[1:] == ["ICU Bed  4,500.00/-", "Nursing Care  900.00/-", "Diet  350.00/-", "Serum Creatinine  120.00/-",
                                            "Description  Amount", "ECG  300.00/-", "2D Echo  1,500.00/-", "OT Charges  18,000.00/-", "IV Set  150.00/-"]


def test_a_heading_in_marathi():
    def box(x, y, text, width=60):
        return ((x, y), (x + width, y), (x + width, y + 10), (x, y + 10)), text

    rows = [("तपशील", "रक्कम", "तपशील", "रक्कम"), ("खोली भाडे", "4500", "रक्त तपासणी", "450"), ("नर्सिंग शुल्क", "900", "ईसीजी", "300"), ("औषधे", "350", "एक्स रे", "230")]
    lines = rows_from_boxes([box(x, 20 * i, cell) for i, row in enumerate(rows) for x, cell in zip((0, 100, 200, 300), row)])
    assert lines == ["तपशील  रक्कम", "खोली भाडे  4500", "नर्सिंग शुल्क  900", "औषधे  350", "तपशील  रक्कम", "रक्त तपासणी  450", "ईसीजी  300", "एक्स रे  230"]


def test_three_lists_side_by_side():
    third = [("Gloves", "40.00"), ("Syringe", "25.00"), ("Cannula", "90.00"), ("Mask", "10.00")]
    rows = [("Item", "Amount") * 3] + [(*a, *b, *c) for a, b, c in zip(LEFT, RIGHT, third)]
    assert _read(rows, (30, 130, 210, 310, 390, 500)) == _money(LEFT[:4] + RIGHT + third)


def test_a_line_across_both_columns_is_kept_and_the_lists_go_on():
    rows = _side_by_side()
    rows.insert(3, ("Rates as per the agreement between the hospital and the insurer, revised yearly", "", "", ""))
    assert _read(rows) == _money(LEFT + RIGHT)
    assert rows[3][0] in _text(rows)


def test_a_line_that_covers_the_gutter_keeps_the_amount_beside_it():
    rows = _side_by_side()
    rows.insert(3, ("Oxygen therapy with high flow nasal cannula, day and night", "", "X Ray Chest", "230.00"))
    text = _text(rows)
    assert "Oxygen therapy with high flow nasal cannula, day and night  X Ray Chest  230.00" in text
    assert [i for i in _read(rows) if "Oxygen" not in i[0]] == _money(LEFT + RIGHT)


def test_a_total_under_each_column_ends_the_lists():
    rows = _side_by_side()[:5] + [("Total (A)", "5,870.00", "Total (B)", "19,950.00"), ("Room", "500.00", "Paid", "500.00")]
    assert _text(rows).splitlines()[-2:] == ["Total (A)  5,870.00  Total (B)  19,950.00", "Room  500.00  Paid  500.00"]


@pytest.mark.parametrize("name", ["Total Knee Replacement", "Total Protein"])
def test_a_charge_with_total_in_its_name_does_not_end_the_lists(name):
    rows = _side_by_side()
    rows.insert(1, (name, "700.00", "Dressing", "60.00"))
    assert _read(rows) == _money([(name, "700.00"), *LEFT, ("Dressing", "60.00"), *RIGHT])


def test_a_total_of_one_section_does_not_end_the_lists_when_they_go_on():
    rows = _side_by_side()
    rows.insert(3, ("Sub Total", "5,400.00", "Dressing", "60.00"))
    assert _read(rows) == _money(LEFT + RIGHT[:2] + [("Dressing", "60.00")] + RIGHT[2:])


def test_a_payment_beside_the_grand_total_is_not_made_a_charge():
    rows = _side_by_side()[:-1] + [("Grand Total", "25,900.00", "Paid", "10,000.00")]
    assert _read(rows) == _money(LEFT + RIGHT)


@pytest.mark.parametrize("total", [("Grand Total", "", "", "25,900.00"), ("Grand Total", "", "Rs.", "25,900.00")])
def test_nothing_below_the_grand_total_belongs_to_the_lists(total):
    rows = _side_by_side()[:-1] + [total, ("Room", "500.00", "Paid", "500.00"), ("ICU", "700.00", "Due", "200.00")]
    assert _text(rows).splitlines()[-3:] == _whole(rows[-3:])


def test_a_table_below_the_lists_is_read_straight_across():
    table = [("Medicine", "Rate", "Pack", "Amount"), ("Dolo Tab", "30.00", "Strip", "60.00"), ("Pan Inj", "50.00", "Vial", "100.00"), ("Azee Tab", "70.00", "Strip", "140.00")]
    rows = _side_by_side()[:-1] + [("", "", "", "")] + table
    assert _text(rows).splitlines()[-4:] == _whole(table)
    assert _read(rows)[:9] == _money(LEFT + RIGHT)


def test_lists_below_a_table_and_a_second_pair_of_lists():
    table = [("Medicine", "Rate", "Pack", "Amount"), ("Dolo Tab", "30.00", "Strip", "60.00"), ("Pan Inj", "50.00", "Vial", "100.00"), ("Azee Tab", "70.00", "Strip", "140.00")]
    rows = table + _side_by_side()[:-1] + _side_by_side()
    assert _text(rows).splitlines()[:4] == _whole(table)
    assert _read(rows)[3:] == _money(LEFT + RIGHT + LEFT + RIGHT)


# --- Everything else stays as it is ------------------------------------------------
NAMES = ["Dolo 650 Tab", "Pan 40 Inj", "Azee 500 Tab", "Cannula 20G", "Zerodol SP"]
RATES = ["30.00", "182.00", "71.50", "90.00", "45.00"]
AMOUNTS = ["60.00", "364.00", "143.00", "180.00", "90.00"]
UNITS = ["Strip", "Vial", "Strip", "Nos", "Strip"]
MAKERS = ["Cipla", "Lupin", "Zydus", "Abbott", "Mankind"]
BATCHES = ["DL1234", "PN0912", "AZ7781", "CN2201", "ZS4410"]
SERVICES = ["Consultation", "ICU Visit", "Physiotherapy", "Dressing", "ECG Reading"]
DOCTORS = ["Dr Rao", "Dr Mehta", "Dr Iyer", "Dr Shah", "Dr Joshi"]
REASONS = ["Room rent limit", "As per policy", "Paid in full", "Non payable", "Capped"]


@pytest.mark.parametrize("heading,columns", [
    (("Item", "Unit Price", "UOM", "Total Price"), (NAMES, RATES, UNITS, AMOUNTS)),
    (("Item", "Rate", "Pack", "Amount"), (NAMES, RATES, UNITS, AMOUNTS)),
    (("Item", "Rate", "Mfr", "Amount"), (NAMES, RATES, MAKERS, AMOUNTS)),
    (("Item", "MRP Rate", "Mfr", "Sale Rate", "Amount"), (NAMES, RATES, MAKERS, RATES, AMOUNTS)),
    (("Service", "Amount", "Doctor", "Net Amount"), (SERVICES, RATES, DOCTORS, AMOUNTS)),
    (("Service", "Charges", "Doctor", "Net Charges"), (SERVICES, RATES, DOCTORS, AMOUNTS)),
    (("Service", "Hospital Rate", "Remark", "Insurer Rate"), (SERVICES, RATES, REASONS, AMOUNTS)),
    (("Particulars", "Claimed Amount", "Reason", "Payable Amount"), (SERVICES, AMOUNTS, REASONS, RATES)),
    (("Particulars", "Total Amount", "Paid By", "Patient Amount"), (SERVICES, AMOUNTS, ["Insurer", "Patient", "Insurer", "Trust", "Patient"], RATES)),
    (("Particulars", "Rs.", "Doctor", "Rs."), (SERVICES, RATES, DOCTORS, AMOUNTS)),
    (("Particulars", "Amount", "Details", "Net Amount"), (SERVICES, RATES, REASONS, AMOUNTS)),
    (("Item Name", "Rate", "Company Name", "Amount"), (NAMES, RATES, MAKERS, AMOUNTS)),
    (("Name", "Amount", "Doctor Name", "Amount"), (SERVICES, RATES, DOCTORS, AMOUNTS)),
    (("Item", "Charges", "Doctor", "Charges"), (SERVICES, RATES, DOCTORS, AMOUNTS)),
    (("Item", "Rate", "Item Group", "Amount"), (NAMES, RATES, UNITS, AMOUNTS)),
    # No heading on the page, as on the second page of a bill.
    (None, (NAMES, RATES, BATCHES, AMOUNTS)),
    (None, (NAMES, RATES, MAKERS, AMOUNTS)),
    (None, (SERVICES, RATES, DOCTORS, AMOUNTS)),
    (None, (SERVICES, ["1"] * 5, DOCTORS, AMOUNTS)),
])
def test_one_table_with_words_in_the_middle_stays_whole(heading, columns):
    rows = [heading] * bool(heading) + list(zip(*columns))
    xs = (40, 170, 260, 370, 480)
    assert _text(rows, xs).splitlines() == _whole(rows)


def test_a_heading_far_above_the_first_row_changes_nothing():
    rows = [("Item", "Rate", "Mfr", "Amount"), ("PHARMACY",), ("Ward Issue",), ("Date: 03/09/2026",), ("Counter 2",), *zip(NAMES, RATES, MAKERS, AMOUNTS)]
    assert _text(rows).splitlines() == _whole(rows)


def test_two_lists_without_a_heading_are_left_as_they_were():
    rows = _side_by_side(None)
    assert _text(rows).splitlines() == _whole(rows)


@pytest.mark.parametrize("heading", [
    ("Description", "Amount", "Descr1ptlom", "Amount"),  # too far from the word
    ("Description", "Amount", "Particulars", "Amount"),  # not the same column twice
    ("Description", "Amount", "Description", "Remark"),
    ("Description", "Qty", "Description", "Amount"),
    ("Description", "Amount", "", "Amount"),
])
def test_a_doubtful_heading_splits_nothing(heading):
    rows = _side_by_side(heading)
    assert _text(rows).splitlines() == _whole(rows)


def test_fewer_than_three_charges_beside_each_other_split_nothing():
    rows = _side_by_side()[:3]
    assert _text(rows).splitlines() == _whole(rows)


def test_the_same_names_on_both_sides_are_a_comparison_and_not_two_lists():
    rows = [HEADING] + [(name, amount, name, "100.00") for name, amount in LEFT]
    assert _text(rows).splitlines() == _whole(rows)


def test_two_lines_that_happen_to_look_like_columns_are_left_alone():
    rows = [("Room", "500.00", "Paid", "500.00"), ("ECG", "300.00", "Due", "100.00")]
    assert _text(rows).splitlines()[0] == "Room  500.00  Paid  500.00"


# --- Pages made to be slow ---------------------------------------------------------
def _word(x, y, text, width):
    return ((x, y), (x + width, y), (x + width, y + 10), (x, y + 10)), text


@pytest.mark.parametrize("boxes", [
    pytest.param([_word(40 * i, 0, ("ab", "12")[i % 2], 10) for i in range(20_000)], id="one row of many cells"),
    pytest.param([_word(12 * i, 0, "word", 10) for i in range(100_000)], id="many words close together"),
    pytest.param([_word(100 * k, 20 * i, w, 50) for i in range(10_000) for k, w in enumerate(HEADING)], id="many headings"),
    pytest.param([_word(100 * k, 20 * i, w, 50) for i in range(10_000) for k, w in enumerate(HEADING if not i else ("ab", "12", "cd", "34"))], id="many rows"),
    pytest.param([_word(100 * k, 0, w, 50) for k, w in enumerate(HEADING)] + [_word(40 * i, 20 * r, ("ab", "12")[i % 2], 10) for r in range(1, 5) for i in range(10_000)],
                 id="wide rows under a heading"),
])
def test_a_page_made_to_be_slow_is_read_in_linear_time(boxes):
    started = time.perf_counter()
    assert rows_from_boxes(boxes)
    assert time.perf_counter() - started < 2
