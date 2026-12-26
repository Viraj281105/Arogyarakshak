"""The operation, and what was billed beside it, against what the CGHS document counts in a package (ADR-050)."""

import pytest

from billnyay import full_list
from billnyay.bill_checks import BillFinding, NotChecked
from billnyay.package_view import PricedLine, days_covered, is_operation, view_packages

APPENDIX = ("Appendicectomy", 40000, "AG045", 35000)


def _view(*lines, facts=None, findings=(), not_checked=()):
    made = [
        PricedLine(line_id=str(n), item_name=x[0], charged=x[1], document="d", code=x[2] if len(x) > 2 else None, reference=x[3] if len(x) > 3 else None)
        for n, x in enumerate(lines)
    ]
    views = view_packages(made, {"d": facts} if facts else {}, findings, not_checked)
    return views[0] if views else None


def _places(view):
    return {line.item_name: group.place for group in view.groups for line in group.lines}


# --- which rows are an operation a person is admitted for ----------------------
@pytest.mark.parametrize("code", ["AG045", "AG094", "OR089", "OG004", "CP001", "OP100", "NU059", "CV013", "GS019", "EP033"])
def test_an_operation_has_a_package(code):
    assert is_operation(code)


@pytest.mark.parametrize("code", [
    "EP092",  # tracheostomy
    "NU108", "NU122", "NU117", "NU121", "NU118",  # dialysis and plasma exchange
    "NS013", "NS011", "NS078",  # a pressure probe, a tap, a clot dissolved
    "CP005", "CP014",  # temporary pacemaker, balloon pump
    "CP022", "CP023", "CP026",  # an implant and add-ons
    "OP077",  # the cost of a valve
    "OR002", "BP040", "MG001", "RI034", "LB012", "CC001", "CN001", "HC001", "RT010", "OG062",
    "", None, "XX999",
])
def test_care_that_also_happens_without_an_operation_has_none(code):
    assert not is_operation(code)


def test_every_operation_is_from_a_surgical_group():
    codes = [row.code for row in full_list.load_rows() if is_operation(row.code)]
    assert 450 < len(codes) < 800
    assert {c[:2] for c in codes} == {"AG", "GS", "OR", "NS", "CV", "CP", "BP", "PS", "OG", "EP", "OP", "NU", "HN"}


@pytest.mark.parametrize("code, days", [("AG094", 3), ("OG002", 3), ("CP001", 3), ("OR089", 12), ("CV013", 12), ("AG045", 7), ("OG004", 7)])
def test_the_days_a_package_covers(code, days):
    assert days_covered(code) == days


# --- where each line goes ------------------------------------------------------
@pytest.mark.parametrize("name, place", [
    ("Room Rent (Private Ward) 3 days", "included"), ("ICU charges 1 day", "included"), ("Nursing Charges", "included"),
    ("Registration Fee", "included"), ("Admission charges", "included"), ("Anaesthetist Fee", "included"), ("OT Charges", "included"),
    ("Surgeon Fee", "included"), ("Assistant Surgeon Charges", "included"), ("Doctor Visit x 3", "included"), ("Dressing Charges", "included"),
    ("Injection charges", "included"), ("Oxygen Charges", "included"), ("Physiotherapy", "included"), ("Blood Transfusion charges", "included"),
    ("Syringe Pump", "included"), ("Tab Dolo 650", "included"), ("Pharmacy", "included"), ("Surgical Gloves", "included"),
    ("Consumables", "included"), ("Biomedical waste charges", "included"), ("Medical records charges", "included"), ("Patient Diet", "included"),
    ("Urinary Catheter", "included"), ("CSSD charges", "included"), ("Attendant bed", "may_be_included"), ("TPA processing charges", "included"),
    ("CBC", "may_be_included"), ("Chest X-Ray", "may_be_included"), ("Histopathology", "may_be_included"),
    ("Ventilator charges 1 day", "may_be_included"), ("Packed red blood cells 1 unit", "may_be_included"),
    ("Mesh", "separate"), ("Coronary Stent", "separate"), ("Titanium Plate and Screws", "separate"), ("Intraocular lens", "separate"),
    ("Drug eluting balloon", "separate"),
    ("Attendant food", "not_covered"), ("Toiletries kit", "not_covered"), ("Diapers", "not_covered"), ("Telephone charges", "not_covered"),
    ("Hand sanitizer", "not_covered"), ("Mineral water", "not_covered"),
    ("Room rent - attendant", "not_covered"), ("Extra bed for attendant", "not_covered"), ("Vaccination", "not_covered"),
    ("Sanitary napkin", "not_covered"), ("Home visit charges", "not_covered"),
    ("Operating room charges", "included"), ("Implant handling charges", "included"), ("Glucometer strips", "included"),
    ("ECG electrodes", "included"), ("Vacutainer", "included"), ("Air mattress", "included"), ("Suction charges", "included"),
    ("Ryles tube insertion", "included"), ("Intensivist visit", "included"),
    ("Ambulance", "not_stated"), ("Haemodialysis", "not_stated"), ("Zzyzx Gadget", "not_stated"), ("Miscellaneous", "not_stated"),
])
def test_a_line_goes_where_the_document_puts_it(name, place):
    view = _view(APPENDIX, (name, 100), ("OT Charges", 10))
    assert _places(view)[name] == place


def test_a_line_that_counts_quotes_the_document():
    view = _view(APPENDIX, ("Anaesthetist Fee", 8000), ("Zzyzx Gadget", 5))
    clauses = {line.item_name: line.clause for group in view.groups for line in group.lines}
    assert clauses["Anaesthetist Fee"] == "Anaesthesia charges (Annexure II)"
    assert clauses["Zzyzx Gadget"] is None


def test_the_words_of_the_document_say_which_room_it_is():
    view = _view(APPENDIX, ("Operating room charges", 1), ("ICU charges 1 day", 1), ("Room Rent 1 day", 1))
    clauses = [line.clause for group in view.groups for line in group.lines]
    assert [c.split()[0] for c in clauses] == ["Operation", "ICU/ICCU", "Accommodation"]


def test_what_the_name_of_the_operation_leaves_out_is_separate():
    view = _view(("Laparoscopic Inguinal Hernia Repair", 60000, "AG096", 38500), ("Tacker", 9000), ("OT Charges", 10000))
    assert _places(view)["Tacker"] == "separate"
    stapler = _view(("Stapler haemorrhoidectomy", 60000, "GS019", 35000), ("Stapler", 25000), ("OT Charges", 1))
    assert _places(stapler)["Stapler"] == "separate"


def test_an_implant_the_name_of_the_operation_includes_is_not_separate():
    view = _view(("Enucleation with orbital implant", 30000, "OP054", 20000), ("Orbital implant", 5000), ("OT Charges", 1))
    assert _places(view)["Orbital implant"] == "included"


def test_hindi_and_marathi_lines_go_to_the_same_places_and_unknown_words_are_not_guessed():
    view = _view(APPENDIX, ("परिचारिका शुल्क", 3000), ("झकमक शुल्क", 10), ("OT Charges", 1))
    assert _places(view)["परिचारिका शुल्क"] == "included" and _places(view)["झकमक शुल्क"] == "not_stated"


# --- the sum -------------------------------------------------------------------
def test_the_operation_and_its_lines_are_compared_with_one_rate():
    view = _view(APPENDIX, ("OT Charges", 15000), ("Nursing Charges", 3000), ("CBC", 300), ("Mesh", 9000), ("Ambulance", 500))
    assert (view.billed, view.reference, view.difference) == (58000, 35000, 23000)
    assert view.no_comparison is None
    assert {g.place: g.amount for g in view.groups} == {"included": 18000, "may_be_included": 300, "separate": 9000, "not_stated": 500}


def test_a_bill_within_the_rate_says_so():
    view = _view(("Appendicectomy", 20000, "AG045", 35000), ("OT Charges", 5000))
    assert (view.billed, view.reference, view.difference) == (25000, 35000, 0)


def test_several_operations_get_the_most_the_document_allows():
    view = _view(("Cholecystectomy", 50000, "AG037", 43000), APPENDIX, ("OT Charges", 1000))
    assert [o.item_name for o in view.operations] == ["Cholecystectomy", "Appendicectomy"]
    assert view.reference == 43000 + 0.75 * 35000


def test_a_stay_longer_than_the_package_is_not_compared():
    lap = ("Laparoscopic Cholecystectomy", 60000, "AG094", 38500)
    longer = _view(lap, ("OT Charges", 1000), facts={"admission": "2026-09-01", "discharge": "2026-09-06"})
    assert (longer.no_comparison, longer.days_stayed, longer.days_covered) == ("longer_stay", 5, 3)
    assert longer.reference is None and longer.difference is None and longer.groups
    fits = _view(lap, ("OT Charges", 1000), facts={"admission": "2026-09-01", "discharge": "2026-09-04"})
    assert fits.no_comparison is None and fits.days_stayed == 3


def test_without_dates_the_room_days_on_the_bill_are_used():
    view = _view(APPENDIX, ("Room Rent 6 days", 18000), ("ICU charges 3 days", 15000))
    assert (view.no_comparison, view.days_stayed) == ("longer_stay", 9)
    assert _view(APPENDIX, ("OT Charges", 1)).days_stayed is None


def test_an_operation_without_a_reference_is_not_compared():
    view = _view(("Phaco with foldable IOL", 40000, "OP100", None), ("OT Charges", 1000))
    assert view.no_comparison == "count_missing" and view.reference is None


@pytest.mark.parametrize("extra", [
    {"not_checked": [NotChecked(check="total", reason="unclear", document="d")]},
    {"findings": [BillFinding(kind="total_differs", document="d", lines_total=90000, stated_total=50000, difference=40000)]},
])
def test_a_bill_that_may_list_charges_twice_is_not_compared(extra):
    assert _view(APPENDIX, ("OT Charges", 1000), **extra).no_comparison == "lines_unclear"


def test_a_section_total_read_as_a_line_is_not_compared():
    assert _view(APPENDIX, ("Pharmacy Total", 5000)).no_comparison == "lines_unclear"


def test_too_few_lines_for_the_total_is_no_reason_to_stay_silent():
    findings = [BillFinding(kind="total_differs", document="d", lines_total=41000, stated_total=60000, difference=19000)]
    assert _view(APPENDIX, ("OT Charges", 1000), findings=findings).no_comparison is None


# --- when there is nothing to show ---------------------------------------------
@pytest.mark.parametrize("lines", [
    [],
    [("OT Charges", 1000)],
    [APPENDIX],
    [("Chest X-Ray", 500, "RI034", 230), ("Nursing Charges", 1000)],
    [("Tracheostomy", 20000, "EP092", 13400), ("ICU charges 9 days", 90000)],
    [("Lap Chole", 50000), ("OT Charges", 1000)],  # not matched to a row
    [APPENDIX, ("Zzyzx Gadget", 10)],
])
def test_a_bill_without_an_operation_and_its_lines_has_no_view(lines):
    assert _view(*lines) is None


def test_lines_of_another_document_are_left_out():
    lines = [
        PricedLine("1", "Appendicectomy", 40000, "a", "AG045", 35000), PricedLine("2", "OT Charges", 1000, "a", None, None),
        PricedLine("3", "Pharmacy", 9000, "b", None, None),
    ]
    (view,) = view_packages(lines, {})
    assert view.document == "a" and [x.item_name for g in view.groups for x in g.lines] == ["OT Charges"]


def test_damaged_facts_are_ignored():
    for facts in ("x", {"admission": 5, "discharge": None}, {"admission": "2026-09-06", "discharge": "2026-09-01"}):
        assert _view(APPENDIX, ("OT Charges", 1), facts=facts).days_stayed is None
