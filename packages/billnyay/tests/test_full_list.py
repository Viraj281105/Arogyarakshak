"""Matching a bill line to the full CGHS list (docs/evaluation/cghs-full-list.md)."""

import json

import pytest

from billnyay.full_list import ALIASES_PATH, entry_for, find, load_rows
from billnyay.rate_basis import RECURRING_UNITS, benchmark_line


def auto(line):
    return find(line).code


def offered(line):
    return {c.code for c in find(line).candidates}


def test_the_list_is_complete_and_checked_values_are_there():
    rows = load_rows()
    assert len(rows) == 1998 and len({r.code for r in rows}) == 1998
    by_code = {r.code: r for r in rows}
    # Compared by eye with the page image on 2026-12-22.
    assert (by_code["LB091"].name, by_code["LB091"].nabh) == ("Serum Magnesium", 300)
    assert (by_code["CV013"].nabh, by_code["CV013"].non_nabh, by_code["CV013"].super_speciality) == (180000, 153000, 207000)
    # A name that runs over a page is whole.
    # HC001 is printed with a comma at its end.
    assert not any(r.name.endswith(("(", ",", "/", "-", " or", " and", " of")) for r in rows if r.code != "HC001")


@pytest.mark.parametrize("line, code", [
    ("Serum Magnesium", "LB091"), ("S. Magnesium", "LB091"), ("Sr. Uric Acid", "LB066"), ("Uric acid test charges", "LB066"),
    ("ESR", "LB010"), ("Serum Amylase x 2", "LB088"), ("Mantoux Test", "LB183"), ("Labyrinthectomy", "EP014"),
    ("CT Scan Neck Plain", "RI077"), ("CT Scan Neck with contrast", "RI078"), ("Lap Appendectomy", "AG095"),
])
def test_a_line_whose_every_word_fits_one_row_gets_its_rate(line, code):
    assert auto(line) == code and find(line).candidates == ()


@pytest.mark.parametrize("line, code", [
    ("MRI Hip", "RI115"), ("MRI Hip", "RI114"), ("Hernia repair", "AG022"), ("ABG", "LB119"), ("ABG", "LB120"),
])
def test_a_line_that_could_mean_several_rows_is_a_question_not_a_guess(line, code):
    assert auto(line) is None and code in offered(line)


@pytest.mark.parametrize("line", [
    "Serum Magnesium repeat after dialysis", "ESR tube", "Report copy ESR", "Uric acid injection", "MRI Hip contrast agent",
    "Paediatric ECG electrodes", "Appendicectomy surgeon fee", "Anaesthesia for tonsillectomy", "Tonsillectomy OT charges",
    "Tonsillectomy consumables", "Platelet concentrate", "Septoplasty assistant surgeon",
])
def test_an_extra_word_that_may_change_what_was_billed_stops_the_automatic_rate(line):
    assert auto(line) is None


@pytest.mark.parametrize("line", ["", "   ", "₹ 500", "Charges", "Test", "Misc", "रक्त जांच", "MRI कॉन्ट्रास्ट", "Room", "x 2"])
def test_a_line_with_nothing_to_go_on_gets_nothing(line):
    result = find(line)
    assert result.code is None and result.candidates == ()


@pytest.mark.parametrize("line", ["CT Scan", "MRI", "Ultrasound", "X-Ray", "Blood Test"])
def test_a_line_that_fits_too_many_rows_offers_none(line):
    assert find(line) == (None, ())


@pytest.mark.parametrize("line", ["Insulin", "Lithium", "Vitamin B12", "Folic Acid", "Sodium", "Progesterone"])
def test_a_name_that_is_also_a_medicine_needs_a_word_that_says_test(line):
    assert auto(line) is None and offered(line)
    assert auto(f"Serum {line}") or auto(f"{line} level")


@pytest.mark.parametrize("line", ["Insulin injection", "CRP strip", "HIV kit", "ECG electrodes", "Platelet concentrate bag", "PTCA balloon", "MRI contrast agent"])
def test_a_thing_that_is_sold_is_not_matched_to_a_service(line):
    assert find(line) == (None, ())


@pytest.mark.parametrize("line", ["PMMA IOL", "POP", "TB", "Cerebral Palsy", "Malyugin Ring", "TAVR Implant", "ENT", "Ear", "Lap. Large", "Check Curettage"])
def test_a_piece_of_an_official_name_never_sets_a_rate(line):
    assert auto(line) is None


def test_a_blood_product_is_not_a_laboratory_test():
    assert offered("Platelet concentrate") == {"BC004", "BC006"} and auto("Platelet concentrate") is None


def test_the_best_rows_are_offered_first_and_only_a_few():
    assert 1 < len(find("Hernia repair").candidates) <= 8
    assert find("MRI knee without contrast").candidates[0].code in {"RI106", "RI108"}


def test_every_alias_points_to_a_real_row_and_says_it_is_unreviewed():
    table = json.loads(open(ALIASES_PATH, encoding="utf-8").read())
    assert table["clinically_reviewed"] is False
    codes = {r.code for r in load_rows()}
    for phrase, wanted in table["aliases"].items():
        assert phrase == phrase.lower() and set(wanted) <= codes, phrase


def test_no_two_aliases_come_down_to_the_same_words_with_different_rows():
    from billnyay.full_list import _meaning

    seen = {}
    for phrase, wanted in json.loads(open(ALIASES_PATH, encoding="utf-8").read())["aliases"].items():
        other = seen.setdefault(_meaning(phrase), (phrase, wanted))
        assert other[1] == wanted, (phrase, other[0])


def test_plain_plus_contrast_is_the_contrast_scan_not_the_plain_one():
    assert auto("MRI Brain Plain") == "RI089" and auto("MRI Brain Plain + Contrast") == "RI090"


def test_an_alias_with_several_codes_is_always_a_question():
    for phrase, wanted in json.loads(open(ALIASES_PATH, encoding="utf-8").read())["aliases"].items():
        said_to_be_a_test = f"{phrase} test"
        assert find(said_to_be_a_test).code == (wanted[0] if len(wanted) == 1 else None), phrase


@pytest.mark.parametrize("code, unit", [
    ("CC003", "per_day"), ("CC002", "per_hour"), ("PT001", "per_session"), ("PT003", "per_session"), ("BC002", "per_unit"),
    ("BC003", "per_unit"), ("CN002", "per_visit"), ("NU122", "per_session"), ("OP123", "per_eye"), ("DP042", "per_tooth"),
    ("CC001", "per_day"), ("LB091", "per_service"), ("AG045", "per_service"),
])
def test_the_unit_is_read_from_the_official_name(code, unit):
    entry = entry_for(code)
    assert entry["billing_unit"] == unit and (unit == "per_service" or unit in RECURRING_UNITS)


def test_a_rate_per_eye_or_hour_is_not_compared_until_the_line_says_how_many():
    entry = entry_for("CC002")
    assert benchmark_line("Oxygen charges", entry["benchmark_rate"], entry["billing_unit"]).benchmark_total is None
    assert benchmark_line("Oxygen 12 hours", entry["benchmark_rate"], entry["billing_unit"]).benchmark_total == 1200
    eye = entry_for("OP123")
    assert benchmark_line("ERM Peeling 1 eye", eye["benchmark_rate"], eye["billing_unit"]).benchmark_total == 7000


def test_an_entry_says_where_it_comes_from_and_what_its_name_leaves_out():
    entry = entry_for("AG025")
    assert entry["code"] == "AG025" and entry["source"]["page"] and entry["category"]
    assert "mesh" in entry["excludes_note"]
    assert "excludes_note" not in entry_for("LB091")
    assert entry_for("NOPE") is None
