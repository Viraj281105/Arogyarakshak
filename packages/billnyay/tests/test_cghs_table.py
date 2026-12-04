"""Every CGHS row is dated, cited and equal to the official notification it cites.

Source: CGHS Office Memorandum of 3 October 2025, effective 13 October 2025, kept in
data/raw/cghs_rates.pdf. Choices (maintainer, 2026-11-25): NABH rates for Tier I cities, and only
names that identify exactly one official rate are compared.
"""

import json
import os
import re
from functools import lru_cache
from pathlib import Path

import pytest

from billnyay.matching import SYNONYM_TABLE_PATH, match_key

try:
    import pymupdf
except ImportError:  # PyMuPDF releases before 1.24.3 only expose `fitz`
    import fitz as pymupdf

DATA = json.loads((Path(SYNONYM_TABLE_PATH).parent / "cghs_rates.json").read_text(encoding="utf-8"))
RATES = DATA["rates"]
PDF = Path(__file__).resolve().parents[3] / "data" / "raw" / "cghs_rates.pdf"


@lru_cache(maxsize=None)
def _page(number: int) -> str:
    with pymupdf.open(os.fspath(PDF)) as document:
        return document[number - 1].get_text()


def _nabh_rate(page: int, code: str) -> int:
    """The second of the three rate columns (Non-NABH, NABH, Super Speciality) for `code`."""
    lines = [x.strip() for x in _page(page).split("\n") if x.strip()]
    start = next(i for i, x in enumerate(lines) if re.fullmatch(rf"(?:\d+\s+)?{code}", x))
    numbers = []
    for line in lines[start + 1:]:
        if re.fullmatch(r"\d{2,7}", line):
            numbers.append(int(line))
            if len(numbers) == 3:
                break
    return numbers[1]


def test_table_names_its_source_date_and_choices():
    source = DATA["source"]
    assert source["issued_on"] == "2025-10-03" and source["effective_from"] == "2025-10-13"
    assert source["city_tier"] == "I" and source["accreditation"] == "NABH"
    assert source["file"] == "data/raw/cghs_rates.pdf"
    assert DATA["version"] == "CGHS-2025-10-13-NABH-TIER1"


@pytest.mark.parametrize("key", sorted(RATES))
def test_row_matches_the_notification_it_cites(key):
    row = RATES[key]
    source = row["source"]
    if "code" in source:
        assert row["benchmark_rate"] == _nabh_rate(source["page"], source["code"])
        assert row["code"] == source["code"]
    else:
        flat = " ".join(_page(source["page"]).split())
        assert source["quote"] in flat, f"quote not on page {source['page']}"
        if not row["bundled"]:
            assert source["quote"].endswith(str(int(row["benchmark_rate"])))
        else:
            assert row["benchmark_rate"] == 0


@pytest.mark.parametrize("vague", [
    "consultation", "specialist consultation", "ward stay", "deluxe ward", "paracetamol iv", "x-ray",
    "blood test", "mri", "ct scan", "ultrasound", "laparoscopic surgery", "coronary angioplasty",
    "cataract surgery", "dialysis",
])
def test_names_that_cover_several_official_rates_are_not_rows(vague):
    assert vague not in RATES


def m(line):
    return match_key(line.lower().strip(), RATES)


@pytest.mark.parametrize("line", [
    "Consultation", "Doctor Consultation - Cardiology", "MRI", "MRI Brain", "CT Scan", "CT Scan Chest",
    "X-Ray", "Xray Knee", "Ultrasound", "USG Abdomen", "Sonography Pelvis", "Blood Test", "Dialysis",
    "Haemodialysis Session", "Cataract Surgery", "PTCA", "Angioplasty (PTCA)", "Ward Stay", "Deluxe Ward Rent",
    "Appendectomy (Open)", "Paracetamol IV 100ml bottle",
])
def test_a_vague_line_is_not_compared(line):
    assert m(line) is None


@pytest.mark.parametrize("line,rate", [
    ("OPD Consultation", 350), ("Super Speciality Consultation", 700), ("ICU Charges - 3 days", 5400),
    ("General Ward Bed Charges", 1500), ("Semi Private Ward", 3000), ("Private Ward", 4500),
    ("Chest X-Ray PA view", 230), ("Xray Chest", 230), ("USG Whole Abdomen", 800),
    ("MRI Brain without contrast", 2750), ("MRI Brain with contrast", 5000),
    ("CT Scan Head without contrast", 1035), ("Complete Blood Count", 300),
    ("Lap Appendicectomy", 33000), ("Total Knee Replacement (Right)", 152000), ("CABG", 180000),
    ("Phaco with foldable IOL", 17000), ("Hemodialysis Sero Negative", 2500),
    ("PTCA without vascular closure device", 83725),
])
def test_a_specific_line_gets_the_official_nabh_rate(line, rate):
    key = m(line)
    assert key is not None, line
    assert RATES[key]["benchmark_rate"] == rate


@pytest.mark.parametrize("line", [
    "Bilateral Total Knee Replacement", "Total Knee Replacement Revision", "CABG with Valve Replacement",
    "CABG with IABP", "Coronary Artery Bypass Graft without bypass",
    "Phaco with foldable IOL both eyes", "Chest X-Ray PA and Lateral",
])
def test_a_variant_priced_differently_is_not_compared_with_the_base_rate(line):
    assert m(line) is None


@pytest.mark.parametrize("key", ["total knee replacement", "cabg", "phaco with foldable iol",
                                 "coronary angioplasty without vascular closure device"])
def test_procedures_whose_implants_are_extra_say_so(key):
    assert "extra" in RATES[key]["excludes_note"]
