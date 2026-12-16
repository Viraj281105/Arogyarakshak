"""Bills laid out as tables (found 2026-12-04 with scripts/synthetic_docs.py).

A PDF text layer and OCR both return table cells one by one, so no line carried both a
description and its amount, and the only "charge" read was a postal code.
"""

import time

import fitz
import pytest

from kadi.layout import rows_from_boxes
from kadi.line_items import parse_line_item, parse_line_items
from kadi.ocr.ocr_parser import parse_document
from kadi.privacy.redaction import redact_pii

CHARGES = [
    ("1", "Private Ward Room Rent (per day)", "3", "6,500.00", "19,500.00"),
    ("2", "Complete Blood Count", "2", "650.00", "1,300.00"),
    ("3", "Laparoscopic Appendectomy", "1", "68,000.00", "68,000.00"),
]
EXPECTED = [
    {"item": "Private Ward Room Rent (per day) (Qty 3)", "charged": 19500.0},
    {"item": "Complete Blood Count (Qty 2)", "charged": 1300.0},
    {"item": "Laparoscopic Appendectomy (Qty 1)", "charged": 68000.0},
]


def _table_pdf() -> bytes:
    doc = fitz.open()
    page = doc.new_page()
    page.insert_text((40, 60), "Plot 12, Sample Nagar, Pune 411000", fontsize=10)
    page.insert_text((40, 80), "Diagnosis: N18.5 Chronic kidney disease, stage 5", fontsize=10)
    rows = [("S.No", "Particulars", "Qty", "Rate (Rs)", "Amount (Rs)"), *CHARGES,
            ("", "Grand Total", "", "", "88,800.00")]
    for index, row in enumerate(rows):
        for x, cell in zip((40, 75, 330, 380, 470), row):
            if cell:
                page.insert_text((x, 120 + index * 20), cell, fontsize=10)
    data = doc.tobytes()
    doc.close()
    return data


def test_a_table_pdf_is_read_row_by_row():
    result = parse_document(_table_pdf(), "bill.pdf")
    assert result["line_items"] == EXPECTED


@pytest.mark.parametrize("line", [
    "Plot 12, Sample Nagar, Pune 411000",
    "7 Example Marg, Nagpur 440000",
    "44 Placeholder Road, Nashik - 422000",
    "Diagnosis: N18.5 Chronic kidney disease, stage 5",
    "Diagnosis N18.5 Chronic kidney disease, stage 5",
    "Final diagnosis: Chronic kidney disease, stage 4",
    "Claimed Amount (Rs) 109,550.00",
])
def test_addresses_diagnoses_and_claim_totals_are_not_charges(line):
    assert parse_line_item(line) is None


@pytest.mark.parametrize("line,charged", [
    ("Road Ambulance 1500", 1500.0),
    ("Knee implant, titanium, imported 125000", 125000.0),
    ("Stage 2 wound dressing 450", 450.0),
])
def test_real_charges_that_look_similar_are_still_read(line, charged):
    assert parse_line_item(line)["charged"] == charged


def test_columns_that_do_not_multiply_out_are_not_treated_as_quantity_and_rate():
    assert parse_line_item("Dressing size 4 10 450") == {"item": "Dressing size 4 10", "charged": 450.0}


def test_a_quantity_column_without_a_rate_is_read_under_its_header():
    text = "Medicine Dosage Qty Amount (Rs)\nTab Dolo 650 1-0-1 x 5 days 10 48.00"
    assert parse_line_items(text) == [{"item": "Tab Dolo 650 1-0-1 x 5 days (Qty 10)", "charged": 48.0}]


def test_without_a_quantity_header_a_trailing_number_stays_in_the_name():
    assert parse_line_items("Tab Pan 40 48.00") == [{"item": "Tab Pan 40", "charged": 48.0}]


def _box(x, y, text, width=80, height=20, slope=0.0):
    rise = width * slope
    top = y + x * slope
    return ([(x, top), (x + width, top + rise), (x + width, top + height + rise), (x, top + height)], text)


def test_boxes_on_one_visual_row_are_joined_left_to_right():
    boxes = [_box(400, 101, "19,500.00"), _box(20, 100, "Room Rent"), _box(20, 140, "Nursing"),
             _box(400, 139, "4,500.00")]
    assert rows_from_boxes(boxes) == ["Room Rent  19,500.00", "Nursing  4,500.00"]


def test_a_skewed_page_keeps_its_rows_apart():
    # About 1.7 degrees: over 900 px the row rises by more than its own height.
    boxes = [_box(x, y, f"{name}{i}", width=120, slope=0.03)
             for y, name in ((100, "a"), (132, "b"))
             for i, x in enumerate((20, 450, 900))]
    assert rows_from_boxes(boxes) == ["a0  a1  a2", "b0  b1  b2"]


def test_words_a_space_apart_stay_one_space_apart():
    assert rows_from_boxes([_box(20, 100, "Room", width=40), _box(66, 100, "Rent", width=40)]) == ["Room Rent"]


def test_a_patient_name_in_a_table_cell_is_redacted():
    doc = fitz.open()
    page = doc.new_page()
    page.insert_text((40, 100), "Patient Name", fontsize=10)
    page.insert_text((200, 100), "Testpatient Asha Verne", fontsize=10)
    data = doc.tobytes()
    doc.close()
    text = parse_document(data, "bill.pdf")["full_text_content"]
    assert "Verne" not in redact_pii(text)


# Real EasyOCR output on a scanned table: a lone digit in the Qty column is often not
# detected, and its heading is misread, so only serial, name, rate and amount arrive.
OCR_HEADING = "SNo  Particulars  aty  Rate (Rs)  Amount (Rs)\n"


@pytest.mark.parametrize("row,item,charged", [
    ("Private Ward Room Rent (per day)  6,500.00  19,500.00", "Private Ward Room Rent (per day) (Qty 3)", 19500.0),
    ("3  Ultrasound Whole Abdomen  2,200.00  2,200.00", "Ultrasound Whole Abdomen (Qty 1)", 2200.0),
    ("2  General Ward (per day)  1,500.00  6,000.00", "General Ward (per day) (Qty 4)", 6000.0),
])
def test_a_quantity_the_scan_lost_is_recovered_from_rate_and_amount(row, item, charged):
    assert parse_line_items(OCR_HEADING + row) == [{"item": item, "charged": charged}]


def test_no_quantity_is_made_up_when_rate_does_not_divide_the_amount():
    items = parse_line_items(OCR_HEADING + "Dressing  400.00  1,000.00")
    assert items == [{"item": "Dressing 400.00", "charged": 1000.0}]


def test_without_a_rate_heading_two_figures_are_not_read_as_rate_and_amount():
    items = parse_line_items("Implant model  500.00  1,000.00")
    assert items == [{"item": "Implant model 500.00", "charged": 1000.0}]


# Joining cells puts header fields ("label  value") on one line too; they are not charges.
@pytest.mark.parametrize("line", [
    "Admission No  4471",
    "Lab Ref. No.  88231",
    "Member ID  556677",
    "GSTIN  27123456",
    "Sum Insured (Rs)  500,000.00",
    "Date of Admission  21 09 2026",
    "Discharge Date  23 Sep 2026",
])
def test_header_fields_are_not_charges(line):
    assert parse_line_item(line) is None


def test_column_gaps_are_not_kept_inside_an_item_name():
    assert parse_line_items("Tab Dolo 650  1-0-1 x 5 days  48.00") == [
        {"item": "Tab Dolo 650 1-0-1 x 5 days", "charged": 48.0}
    ]


def test_a_long_run_of_spaces_is_read_in_linear_time():
    # Backtracking over the run took 11 s for 2,000 spaces, which stalls the single API process.
    text = "Qty Rate Amount\nab" + " " * 20_000 + "x 1"
    started = time.perf_counter()
    parse_line_items(text)
    assert time.perf_counter() - started < 3


def test_a_charge_that_mentions_rate_and_amount_is_not_taken_for_a_heading():
    assert parse_line_items("Rate difference amount 500") == [{"item": "Rate difference amount", "charged": 500.0}]


def test_single_spaced_figures_without_a_column_heading_stay_in_the_name():
    assert parse_line_items("Consultation 1 500 500") == [{"item": "Consultation 1 500", "charged": 500.0}]


def test_single_spaced_figures_under_a_column_heading_are_columns():
    text = "Particulars Qty Rate Amount\nConsultation 2 500 1,000"
    assert parse_line_items(text) == [{"item": "Consultation (Qty 2)", "charged": 1000.0}]


# The serial number column is dropped even when the description opens with a single letter.
@pytest.mark.parametrize("name", ["X Ray Chest", "X-Ray Chest", "X RAY CHEST", "XRAY CHEST", "C Arm Charges", "C ARM", "C-Section Delivery"])
def test_a_serial_number_before_a_single_letter_word_is_not_part_of_the_name(name):
    text = f"S.No Particulars Qty Rate Amount\n5  {name}  1  700.00  700.00"
    assert parse_line_items(text) == [{"item": f"{name} (Qty 1)", "charged": 700.0}]


def test_a_number_that_belongs_to_the_name_is_kept():
    text = "Particulars Qty Rate Amount\n2 D Echo  1  2,000.00  2,000.00"
    assert parse_line_items(text) == [{"item": "2 D Echo (Qty 1)", "charged": 2000.0}]
