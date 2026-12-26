"""The code a hospital prints beside an item is not part of its name. A name that looks like a code stays."""

import time

import pytest

from kadi.item_codes import find_item_codes
from kadi.line_items import has_unread_amounts, parse_line_items


def _items(text):
    return [(i["item"], i["charged"]) for i in parse_line_items(text)]


def _names(text):
    return [name for name, _ in _items(text)]


def _codes(text):
    """The code found in front of each line, and the lines that changed because of a code behind the name."""
    lines = text.split("\n")
    found = find_item_codes(lines)
    assert len(found) == len(lines)
    return [code for _, code in found if code], [new for (new, _), old in zip(found, lines) if new != old]


def test_a_code_column_in_front_of_the_name():
    text = ("Code  Service Name  Rate  Qty  Net Amount\nLB1040  Serum Urea  480  3  1,440\nLABORATORY\nLB1047  Troponin I  300  1  300\n"
            "PH2210  Tab Metformin 500mg  75.00  2  150.00\nGrand Total  1,890")
    assert [(n.split(" (Qty")[0], a) for n, a in _items(text)] == [("Serum Urea", 1440), ("Troponin I", 300), ("Tab Metformin 500mg", 150)]


@pytest.mark.parametrize("heading, row", [
    ("Sr  Item Code  Particulars  Qty  Rate  Amount", "1  LB012  Serum Urea  2  240  480"),
    ("Date  Service Code  Description  Qty  Rate  Amount", "06/09/2026  LB012  Serum Urea  2  240  480"),
    ("Sr  Date  Code  Description  Qty  Rate  Amount", "4  06/09/2026  LB012  Serum Urea  2  240  480"),
    ("Tariff Code  Description  Qty  Rate  Amount", "104512  Serum Urea  2  240  480"),
    ("Code  Description  Qty  Rate  Amount", "LB/012/A  Serum Urea  2  240  480"),
    ("Particulars  HSN  Qty  Rate  Amount", "Serum Urea  9993  2  240  480"),
    ("Sr  Particulars  HSN/SAC  Qty  Rate  Amount", "1  Serum Urea  30049099  2  240  480"),
    ("Code\tDescription\tQty\tRate\tAmount", "LB012\tSerum Urea\t2\t240\t480"),
    ("Code Description Qty Rate Amount", "LB012 Serum Urea 2 240 480"),
])
def test_the_code_is_found_by_its_heading(heading, row):
    (name, amount), = _items(f"{heading}\n{row}")
    assert name.endswith("Serum Urea (Qty 2)") and "LB" not in name and not any(c in name for c in ("9993", "3004", "1045"))
    assert amount == 480


def test_codes_read_wrongly_by_ocr_go_too():
    text = ("Code  Service Name  Rate  Qty  Net Amount\nSR1047  Oxygen Supply  900.00  900.00\nSRIOS4  RMO Fee  40.00  40.00\nSR/082  D Dimer  480.00  480.00\n"
            "SRIT2  Stool Routine  120.00  240.00\nSR06 [  Troponin T  120.00  120.00\nSR1061 Blood Culture  650.00  650.00\nSRI9O Serum Amylase  120.00  120.00")
    assert [n.split("  ")[0].rsplit(" (Qty", 1)[0] for n, _ in _items(text)] == [
        "Oxygen Supply", "RMO Fee", "D Dimer", "Stool Routine", "Troponin T", "Blood Culture", "Serum Amylase"]


@pytest.mark.parametrize("gap", ["  ", " "])
def test_without_a_heading_several_lines_must_have_a_code(gap):
    rows = [("LB1040", "Serum Urea", 480), ("RD2047", "Chest X Ray PA", 300), ("PH3310", "Crepe Bandage", 150)]
    text = "\n".join(gap.join([c, n, str(a)]) for c, n, a in rows)
    assert _items(text) == [(n, a) for _, n, a in rows]
    assert _items(text.splitlines()[0]) == [("LB1040 Serum Urea", 480)]


@pytest.mark.parametrize("text", [
    "CA125 Tumour Marker 900\nCA153 Tumour Marker 950\nCA199 Tumour Marker 980",
    "DOLO650 Tab 20\nAZEE500 Tab 120\nTAXIM200 Tab 90",
    "NS500 Saline 90\nRL500 Ringer Lactate 85\nDNS500 Dextrose Saline 95",
    "HbA1c  480\nB12  900\nT3  300\nT4  300",
    "2D Echo  1500\n24 Hour Holter  2500\n3D CT Angiography  9000",
    "Description  Qty  Rate  Amount\nCA125  1  900  900\nHbA1c  1  480  480\nSPO2  1  50  50\nCD4 Count  1  700  700",
    "Room 1204 Rent 4500\nRoom 1205 Rent 4500\nRoom 1206 Rent 4500",
])
def test_names_with_digits_stay(text):
    assert _codes(text) == ([], [])


def test_a_name_stays_in_a_row_without_a_code():
    text = "Code  Description  Qty  Rate  Amount\nLB012  Serum Urea  2  240  480\nHbA1c  1  480  480\nCA125 Tumour Marker  1  900  900\nECG  1  300  300"
    assert [n for n, _ in _items(text)] == ["Serum Urea (Qty 2)", "HbA1c (Qty 1)", "CA125 Tumour Marker (Qty 1)", "ECG (Qty 1)"]


def test_a_charge_is_never_lost_with_its_code():
    # The name was not read. A line called by its code is better than none.
    text = "Code  Description  Qty  Rate  Amount\nLB012  Serum Urea  2  240  480\nLB019  1  300  300\nLB026  700"
    assert [a for _, a in _items(text)] == [480, 300, 700]


def test_a_rate_is_not_taken_for_a_tax_code():
    text = "Particulars  HSN  Qty  Rate  Amount\nSerum Urea  9993  2  240  480\nOxygen Supply  1500  3000"
    assert _codes(text) == ([], ["Serum Urea  2  240  480"])


def test_the_column_ends_with_its_table():
    text = ("Code  Description  Amount\nLB012  Serum Urea  480\nDescription  Batch  Amount\nIV3000  Dressing film  200")
    assert _items(text) == [("Serum Urea", 480), ("IV3000 Dressing film", 200)]


@pytest.mark.parametrize("line", ["Discharge Code  Bill Date  Amount Due", "Coding of diagnosis  Amount", "Barcode  Amount"])
def test_other_words_do_not_open_a_code_column(line):
    text = f"{line}\nTab500  Paracetamol strip  20"
    assert _codes(text) == ([], [])


def test_only_the_line_with_a_code_is_touched():
    text = "Hospital 1234 Name\n\nCode  Description  Amount\nLB012  Serum Urea  480\nThank you LB012\n"
    assert _codes(text) == (["LB012"], [])
    assert not has_unread_amounts(text)
    assert _items("") == []


def test_hostile_text_takes_no_time():
    started = time.monotonic()
    for text in ("LB012  " * 20_000, "Code  " * 20_000 + "\n" + "A1 " * 30_000, "Code  Name  Amount\n" + "LB1  X  1\n" * 20_000, "9" * 100_000, "  \t" * 40_000):
        find_item_codes(text.split("\n"))
    assert time.monotonic() - started < 3


@pytest.mark.parametrize("row, name", [
    ("Serum Urea  480  3  1,440", "Serum Urea (Qty 3)"), ("Tab Metformin 500mg  75.00  2  150.00", "Tab Metformin 500mg (Qty 2)"),
    ("ICU Stay  4,500  12  54,000", "ICU Stay (Qty 12)"), ("CT KUB  40.00  120.00", "CT KUB (Qty 3)"), ("Vitamin B12  700  1  700", "Vitamin B12 (Qty 1)"),
])
def test_a_rate_printed_before_the_quantity_is_not_the_quantity(row, name):
    # As "Qty 480" the line would be compared with 480 times the CGHS rate, and look fair.
    assert _items(f"Service Name  Rate  Qty  Net Amount\n{row}")[0][0] == name


def test_the_quantity_first_stays_the_quantity():
    assert _items("Description  Qty  Rate  Amount\nSerum Urea  3  480  1,440") == [("Serum Urea (Qty 3)", 1440)]


def test_a_new_heading_decides_the_order_again():
    text = "Service Name  Rate  Qty  Net Amount\nSerum Urea  480  3  1,440\nMedicine  Qty  Rate  Amount\nIV Set  3  120  360"
    assert [n for n, _ in _items(text)] == ["Serum Urea (Qty 3)", "IV Set (Qty 3)"]


@pytest.mark.parametrize("last", ["Amount", "Total", "Net Total", "Value", "Net Amt", "Charges"])
def test_the_last_column_may_have_another_heading(last):
    assert _items(f"Sr  Item  Qty  Rate  {last}\n4  CT KUB  300.00  300.00\n5  RMO Fee  90.00  900.00") == [("CT KUB (Qty 1)", 300), ("RMO Fee (Qty 10)", 900)]


@pytest.mark.parametrize("heading", ["Service Name  Rate  Oty  Net Amount", "Service Name  Rate  aty  Total"])
def test_a_misread_quantity_heading_still_shows_the_order(heading):
    assert [n for n, _ in _items(f"{heading}\nNursing  150  5  750\nCT KUB  300  1  300")] == ["Nursing (Qty 5)", "CT KUB (Qty 1)"]


def test_a_quantity_is_not_guessed_when_its_heading_was_not_read():
    # 150 pieces at 5, or 5 at 150? The app asks how many when a line does not say.
    text = "Service Name  Rate  Net Amount\nNursing  150  5  750\nHemogram  900.00  2  1,800.00\nCT KUB  300  1  300\nX Ray Chest  2  350.00  700.00"
    assert _items(text) == [("Nursing", 750), ("Hemogram (Qty 2)", 1800), ("CT KUB", 300), ("X Ray Chest (Qty 2)", 700)]


def test_a_heading_without_a_rate_word_changes_nothing():
    assert _items("Description  Total\nCBC  500\nLFT  2  300  600") == [("CBC", 500), ("LFT (Qty 2)", 600)]


@pytest.mark.parametrize("heading, name", [
    ("Item  Oty  Rate  Total", "Nursing (Qty 150)"), ("Item  Unit Rate  Qty  Amount", "Nursing (Qty 5)"), ("Item  Units  Unit Price  Amount", "Nursing (Qty 150)"),
    ("Item  Unit Price  Net Amount", "Nursing"), ("Item  MRP  Nos  Value", "Nursing (Qty 5)"),
    ("Date  Item  Units  Rate  Amount", "Nursing (Qty 150)"), ("S.No  Item  Rate  Qty  Amount", "Nursing (Qty 5)"), ("Item No  Item  Rate  Units  Amount", "Nursing (Qty 5)"),
])
def test_the_order_of_the_columns(heading, name):
    assert _items(f"{heading}\nNursing  150  5  750") == [(name, 750)]


# --- Found by a second reader of this change ------------------------------------
@pytest.mark.parametrize("text", ["LB1040 RBS 100\nLB1041 HIV 400\nLB1042 Serum Urea 80", "Code  Description  Amount\nLB012  RBS  100\nLB013  HIV  400\nLB014  Serum Urea  80"])
def test_a_short_name_behind_a_code_keeps_its_charge(text):
    assert _items(text) == [("RBS", 100), ("HIV", 400), ("Serum Urea", 80)]


def test_a_currency_sign_is_not_a_name():
    text = "Code  Description  Amount\nLB012  Serum Urea  Rs 480\nCA125  Rs 900\nHbA1c  Rs. 480\nLB019  Rs 300\nBed 12  Rs 1500"
    assert _items(text) == [("Serum Urea", 480), ("CA125", 900), ("HbA1c", 480), ("LB019", 300), ("Bed 12", 1500)]


@pytest.mark.parametrize("heading, row, name", [
    ("Item  MRP  Qty  Rate  Amount", "Dolo 650  35  2  30  60", "2"), ("Item  Price  Qty  Rate  Value", "Pan 40  120  3  100  300", "3"),
    ("Item  Batch  MRP  Qty  Rate  Total", "Pan 40  AB12  120  3  100  300", "3"),
    ("Particulars  Unit  MRP  Qty  Amount", "Gloves  Pair  20  5  100", "5"), ("Particulars  Units  Rate  Qty  Amount", "Gloves  Pair  20  5  100", "5"),
    ("Particulars  Unit MRP  Qty  Amount", "Gloves  20  5  100", "5"),
])
def test_the_quantity_stands_next_to_its_rate(heading, row, name):
    assert [n.rsplit("(Qty ")[1] for n in _names(f"{heading}\n{row}")] == [f"{name})"]


@pytest.mark.parametrize("heading, row", [
    ("Particulars  Rate  Disc  Total", "MRI Brain  5000  500  4500"), ("Item  Qty  MRP  Discount  Total", "Dolo Tab  2  50  10  90"),
    ("Particulars  Rate  GST  Total", "Dressing  100  5  105"), ("Service  Price  Qty  Tax  Total", "Physio Session  500  2  50  1050"),
    ("Particulars  Rate  Disc  Amount", "MRI Brain  5000  500  4500"),
])
def test_a_discount_or_a_tax_is_not_a_rate(heading, row):
    (name, amount), = _items(f"{heading}\n{row}")
    assert "(Qty" not in name and amount == float(row.split()[-1])


@pytest.mark.parametrize("note", [
    "Medicines are billed at MRP, other charges as per tariff", "The MRP includes GST and all charges.", "MRP inclusive of all charges", "Tariff rate per day includes nursing charges",
])
def test_a_printed_note_is_not_a_heading(note):
    assert _names(f"{note}\nNursing  2  600") == ["Nursing 2"]
    assert _names(f"Item  Qty  Rate  Total\nSerum Urea  2  240  480\n{note}\nOxygen  5  150  750") == ["Serum Urea (Qty 2)", "Oxygen (Qty 5)"]


def test_a_rate_that_does_not_fit_is_still_no_tax_code():
    text = "Sr  Particulars  HSN  Qty  Rate  Amount\n1  Serum Urea  9993  2  240  480\nNursing  3  1250  2850"
    assert _names(text) == ["Serum Urea (Qty 2)", "Nursing 3 1250"]


@pytest.mark.parametrize("heading, row, name", [
    ("Code  Test  Department  Amount", "101  CBC  Pathology  300", "CBC Pathology"), ("Code  Service  Doctor  Amount", "101  Consultation  Dr Mehta  500", "Consultation Dr Mehta"),
    ("Item No  Item  Department  Amount", "1  CBC  Pathology  300", "CBC Pathology"), ("Item No  Particulars  Qty  Rate  Amount", "1  ICU  3 Days  4500  13500", "ICU 3 Days (Qty 3)"),
    ("Sr  Service Code  Service  Department  Rate  Qty  Amount", "1  201  CBC  Pathology  300  1  300", "CBC Pathology (Qty 1)"),
])
def test_a_short_number_can_be_the_code(heading, row, name):
    assert _names(f"{heading}\n{row}") == [name]


@pytest.mark.parametrize("row, name", [
    ("CA125  Tumour Marker  900", "CA125 Tumour Marker"), ("HbA1c  HPLC Method  480", "HbA1c HPLC Method"), ("Nebulisation  Per Session  150", "Nebulisation Per Session"),
    ("Ambulance  Per Km  450", "Ambulance Per Km"), ("रक्त  तपासणी  100", "रक्त तपासणी"), ("Physio  Session  900", "Physio Session"), ("PHYSIO  SESSION  900", "PHYSIO SESSION"),
])
def test_a_row_without_a_code_keeps_both_parts_of_its_name(row, name):
    text = f"Code  Description  Amount\nPH1012  Serum Urea  480\nPH1013  Hemogram  300\nPH1014  Blood Culture  650\n{row}"
    assert _names(text)[-1] == name


def test_the_hindi_name_behind_a_code():
    assert _names("Code  Description  Amount\nLB1040  बेड  480") == ["बेड"]


def test_the_brand_stays_in_front_of_its_pack():
    assert _names("HSN  Product  Pack  Qty  MRP  Amount\n3004  Dolo 650  Strip of 15  2  30  60\nPan 40  Strip of 10  2  45  90") == [
        "Dolo 650 Strip of 15 (Qty 2)", "Pan 40 Strip of 10 (Qty 2)"]


@pytest.mark.parametrize("text", [
    "1000 ml Normal Saline  90\n5000 IU Heparin  120\n1000 mg Paracetamol Infusion  300", "BED1201 Rent 4500\nBED1202 Rent 4500\nICU1203 Rent 9000",
    "DOLO650 Paracetamol 33\nAZEE500 Azithromycin 120\nTAXIM200 Cefixime 90",
    "Drug  Pack  Batch  Amount\nDOLO650  Strip of 15  AB1  33\nAZEE500  Strip of 5  AB2  120\nTAXIM200  Strip of 10  AB3  90",
    "Service code is printed for details of charges\nCA125  Tumour Marker  900", "ICD Code  Diagnosis Details  Amount\nK35.8  Acute appendicitis  45000",
    "Code  Description  Amount\n1000 ml NS  90",
])
def test_these_names_stay_too(text):
    assert _codes(text) == ([], [])


def test_lines_with_other_words_beside_coded_lines():
    text = "DR1001  Consultation  500\nDR1002  Consultation  600\nDR1003  Consultation  700\nDr Rao  Night Visit  800"
    assert _names(text) == ["Consultation", "Consultation", "Consultation", "Dr Rao Night Visit"]


def test_a_number_at_the_start_of_the_name_stays():
    text = "Code  Description  Qty  Rate  Amount\nCD1001  24 Hour Holter  1  2500  2500\nPH1002  5 Fluorouracil Inj  2  300  600"
    assert _names(text) == ["24 Hour Holter (Qty 1)", "5 Fluorouracil Inj (Qty 2)"]


def test_a_section_title_does_not_end_the_table():
    assert _names("Code  Description  Amount\nLB1012  Serum Urea  480\nINVESTIGATION CHARGES\nLB1013  Serum Creatinine  300") == ["Serum Urea", "Serum Creatinine"]


def test_one_endless_line_of_headings_takes_no_time():
    started = time.monotonic()
    for word in ("rate ", "Qty ", "mrp  ", "Code  Rate  "):
        parse_line_items(word * 20_000)
    assert time.monotonic() - started < 3


def test_the_date_in_front_of_a_code_stays():
    text = "Sr  Date  Code  Item  Amount\n1  05/09/2026  LB012  ECG  300\n2  06/09/2026  LB012  ECG  300"
    assert _names(text) == ["1 05/09/2026 ECG", "2 06/09/2026 ECG"]


# --- Second round ---------------------------------------------------------------
@pytest.mark.parametrize("text, items", [
    ("Test  HSN  Amount\nRBS  9993  150\nHIV  9993  400\nSerum Urea  9993  480\nTotal  1030", [("RBS", 150), ("HIV", 400), ("Serum Urea", 480)]),
    ("Particulars  SAC Code  Amount\nPSA  999316  900\nCBC  999316  300", [("PSA", 900), ("CBC", 300)]),
])
def test_a_short_name_before_a_tax_code_keeps_its_charge(text, items):
    assert _items(text) == items


@pytest.mark.parametrize("heading, row, name", [
    ("Item  Pcs  Price per Unit  Amount", "Gloves  5  20  100", "Gloves (Qty 5)"), ("Particulars  No.  Rate per Unit  Amount", "Oxygen  3  150  450", "Oxygen (Qty 3)"),
    ("Particulars  Hrs  Rate / Unit  Total", "Oxygen  3  150  450", "Oxygen (Qty 3)"),
    ("Item  Unit Price  Qty  Total Price", "Gloves  20  5  100", "Gloves (Qty 5)"), ("Item Unit Price Qty Total Price", "Gloves 20 5 100", "Gloves (Qty 5)"),
    ("Particulars  Price  Nos  Total Price", "Gloves  20  5  100", "Gloves (Qty 5)"),
    ("Name of Medicine Qty Rate Amount", "Crocin Tab 2 30 60", "Crocin Tab (Qty 2)"), ("Description of Service Qty Rate Amount", "Dressing 2 30 60", "Dressing (Qty 2)"),
    ("Particulars of Charges Qty Amount", "Dressing 2 60", "Dressing (Qty 2)"),
    ("Particulars  Rate  Qty  Total", "RBS  150  2  300", "RBS (Qty 2)"), ("Particulars  Rate  Qty  Amount", "HIV  400  1  400", "HIV (Qty 1)"),
    ("Particulars  Qty  Rate  Amount", "RBS  2  150  300", "RBS (Qty 2)"),
])
def test_more_headings_that_tell_the_quantity(heading, row, name):
    assert _names(f"{heading}\n{row}") == [name]


@pytest.mark.parametrize("title", ["Room Rate & Nursing Charges", "Rates: MRP plus service charges", "ROOM RATE AND NURSING CHARGES"])
def test_a_section_title_does_not_change_the_columns(title):
    assert _names(f"Particulars  Qty  Amount\n{title}\nNursing  2  600") == ["Nursing (Qty 2)"]
    assert _names(f"Particulars  Qty  Rate  Amount\n{title}\nNursing  5  120  600") == ["Nursing (Qty 5)"]


@pytest.mark.parametrize("text", [
    "DOLO-650 Paracetamol 33\nAZEE-500 Azithromycin 120\nTAXIM-200 Cefixime 90", "DOLO-650  Micro Labs  33\nAZEE-500  Cipla  120\nTAXIM-200  Alkem  90",
    "Brand  Composition  Pack  Amount\nDOLO-650  Paracetamol  Strip  33\nAZEE-500  Azithromycin  Strip  120\nTAXIM-200  Cefixime  Strip  90",
])
def test_a_brand_with_a_hyphen_stays(text):
    assert _codes(text) == ([], [])


@pytest.mark.parametrize("text, name", [
    ("Code  Test  Method  Amount\nLB1001  Serum Urea  Kinetic  480\nHIV1&2  ELISA  Rapid  400", "HIV1&2 ELISA Rapid"),
    ("Code  Test  Method  Amount\nLB1001  Serum Urea  Kinetic  480\nHLA-B27  Typing  PCR  1500", "HLA-B27 Typing PCR"),
    ("HSN  Product  Mfr  Qty  MRP  Amount\n3004  Pan 40  Alkem  2  45  90\nDOLO650  Micro Labs  2  30  60", "DOLO650 Micro Labs (Qty 2)"),
    ("Code  Test  Amount\nCT1001  CT Brain  3000\nCT1002  CT Chest  4000\nCT1003  CT Spine  5000\nCT-64 Slice Angiography  9000", "CT-64 Slice Angiography"),
])
def test_a_first_word_unlike_the_other_codes_stays(text, name):
    assert _names(text)[-1] == name


def test_a_code_equal_to_the_number_in_the_name():
    assert _names("Item No  Item  Amount\n1  CBC  300\n2  2 D Echo  1500\n3  3 D CT Scan  4000") == ["CBC", "2 D Echo", "3 D CT Scan"]


@pytest.mark.parametrize("name", ["RBS", "FBS", "HIV", "PSA", "CPK", "PTT", "AFP", "CEA", "FSH", "BUN", "NST", "TVS"])
def test_a_short_test_name_is_a_charge_only_on_a_bill(name):
    for heading in ("Particulars  Amount", "Sr Description Charges", "Test  Qty  Rate  Amount"):
        assert _items(f"{heading}\nSerum Urea  80\n{name}  400") == [("Serum Urea", 80), (name, 400)]
    assert _items(f"{name} 140") == []  # a result in a discharge summary
    assert _items(f"Test  Result  Normal range\n{name}  140") == []


@pytest.mark.parametrize("name", ["GST", "NET", "TAX", "ADV", "BAL", "Age", "Qty"])
def test_other_short_words_on_a_bill_are_not_charges(name):
    assert _items(f"Particulars  Amount\nSerum Urea  80\n{name}  40") == [("Serum Urea", 80)]
