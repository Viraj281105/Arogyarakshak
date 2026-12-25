"""What a bill says about its own total and stay, read while the text is in memory."""

import pytest

from kadi.bill_facts import read_bill_facts


def _read(text, complete=True):
    return read_bill_facts(text, complete=complete)


def test_reads_every_stated_total_and_what_was_added_or_taken_off():
    facts = _read("CBC: 500\nGross Total: 1,000\nDiscount: 100\nCGST 9%: 45.50\nAdvance Paid: Rs 300/-\nNet Payable: 645.50")
    assert facts["totals"] == [1000.0, 645.5]
    assert facts["adjustments"] == [100.0, 45.5, 300.0]
    assert facts["complete"] is True


@pytest.mark.parametrize("line", ["Total Knee Replacement 150000", "Total Bilirubin 300", "Total Protein: 250", "Internet charges 50"])
def test_a_charge_with_total_in_its_name_is_not_the_total(line):
    assert _read(line)["totals"] == []


@pytest.mark.parametrize(
    "line, amount",
    [("Total: 147750", 147750.0), ("GRAND TOTAL  Rs. 1,20,000.00", 120000.0), ("Total Bill Amount : ₹ 900/-", 900.0), ("Net Amount Payable 450", 450.0), ("Total -  800", 800.0)],
)
def test_reads_the_usual_ways_of_writing_a_total(line, amount):
    assert _read(line)["totals"] == [amount]


def test_a_total_row_of_a_table_is_read_from_its_last_column():
    assert _read("Total    12    9,500.00")["totals"] == [9500.0]


def test_a_partly_read_document_says_so():
    assert _read("Total: 5", complete=False)["complete"] is False


@pytest.mark.parametrize(
    "text",
    [
        "Bill No: 1     Admission: 03/09/2026     Discharge: 06/09/2026",
        "Date of Admission : 03-Sep-2026\nDate of Discharge : 06-Sep-2026",
        "Admitted on 3 September 2026 and discharged on 6 September 2026",
        "DOA: 03.09.2026  DOD: 06.09.2026",
        "Admission Date & Time: 03/09/2026 10:30 AM\nDischarge Date & Time: 06/09/2026 06:00 PM",
        "भर्ती दिनांक: 03/09/2026\nडिस्चार्ज दिनांक: 06/09/2026",
        "दाखल दिनांक: 03/09/2026\nसुट्टी दिनांक: 06/09/2026",
    ],
)
def test_reads_the_dates_of_the_stay(text):
    facts = _read(text)
    assert (facts["admission"], facts["discharge"]) == ("2026-09-03", "2026-09-06")


@pytest.mark.parametrize(
    "text",
    [
        "Admission: 03/09/2026",  # an interim bill
        "Admission Date / Discharge Date: 03/09/2026 06/09/2026",  # which is which is not clear
        "Admission: 06/09/2026 Discharge: 03/09/2026",
        "Admission: 03/09/2026 Expected discharge: 06/09/2026",
        "Admission: 03/09/2026 Discharge: 06/09/2026\nAdmission: 01/09/2026",
        "Admission No: 12345 Discharge summary attached",
        "Admission: 03/09/2020 Discharge: 06/09/2026",
        "",
    ],
)
def test_a_stay_that_is_not_clear_is_not_read(text):
    facts = _read(text)
    assert facts["admission"] is None and facts["discharge"] is None


def test_nothing_but_numbers_and_dates_is_kept():
    facts = _read("Patient: Asha Example\nTotal: 500\nAdmission: 03/09/2026 Discharge: 06/09/2026")
    assert set(facts) == {"totals", "adjustments", "admission", "discharge", "complete"}
    assert "Asha" not in str(facts)


def test_a_long_document_stays_quick_and_small():
    facts = _read("Discount: 5\n" * 20000 + "Total " * 20000 + "9")
    assert len(facts["adjustments"]) <= 20 and len(facts["totals"]) <= 20
