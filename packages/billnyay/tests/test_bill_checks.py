"""Checks on a bill that need no rate: each finding is a question, and an unsure check stays silent."""

import pytest

from billnyay.bill_checks import BillLine, check_bill


def _lines(*pairs, doc="Document 1"):
    return [BillLine(line_id=f"L{i}", item_name=n, charged=float(a), document=doc, number=i) for i, (n, a) in enumerate(pairs)]


def _facts(totals=(), adjustments=(), admission=None, discharge=None, complete=True):
    return {"totals": list(totals), "adjustments": list(adjustments), "admission": admission, "discharge": discharge, "complete": complete}


def _find(lines, facts=None):
    return check_bill(lines, {"Document 1": facts} if facts else {})


def _kinds(checks):
    return [f.kind for f in checks.findings]


STAY = {"admission": "2026-09-03", "discharge": "2026-09-06"}


# --- the same line twice ------------------------------------------------------
def test_the_same_line_twice_is_asked_about_with_both_lines():
    [finding] = _find(_lines(("Complete Blood Count", 500), ("X Ray", 700), ("COMPLETE  BLOOD COUNT", 500))).findings
    assert finding.kind == "repeated_line" and [ln.line_id for ln in finding.lines] == ["L0", "L2"]
    assert finding.lines_total == 1000


@pytest.mark.parametrize(
    "a, b",
    [
        (("CBC", 500), ("CBC", 600)),
        (("03/09/2026 CBC", 500), ("04/09/2026 CBC", 500)),
        (("Room Rent", 4500), ("Room Rent", 4500)),  # one line a day
        (("Doctor Visit", 800), ("Doctor Visit", 800)),
        (("Dolo 650", 30), ("Dolo 650", 30)),
        (("Disposable Syringe", 10), ("Disposable Syringe", 10)),
        (("Free Kit", 0), ("Free Kit", 0)),
    ],
)
def test_lines_that_differ_or_normally_repeat_are_not_asked_about(a, b):
    assert _find(_lines(a, b)).findings == []


def test_a_line_that_normally_repeats_is_asked_about_when_the_date_is_the_same():
    assert _kinds(_find(_lines(("03/09/2026 Room Rent", 4500), ("03/09/2026 Room Rent", 4500)))) == ["repeated_line"]


def test_the_same_line_on_two_documents_is_not_a_repeat():
    assert check_bill(_lines(("CBC", 500)) + _lines(("CBC", 500), doc="Document 2"), {}).findings == []


# --- the total ----------------------------------------------------------------
def test_a_total_that_the_lines_do_not_add_up_to_is_asked_about():
    [finding] = _find(_lines(("MRI Brain", 50000), ("Surgery", 32000)), _facts([85000])).findings
    assert finding.kind == "total_differs"
    assert (finding.lines_total, finding.stated_total, finding.difference) == (82000, 85000, 3000)


@pytest.mark.parametrize(
    "totals, adjustments",
    [
        ([82000], []),
        ([82001.5], []),  # rounding
        ([90000, 82000], []),  # any stated total that fits is enough
        ([80000], [2000]),  # a discount
        ([84100], [2100, 5000]),  # a tax; the advance is not part of this total
        ([79100], [2100, 5000]),
    ],
)
def test_a_total_that_the_bill_explains_is_not_asked_about(totals, adjustments):
    checks = _find(_lines(("MRI Brain", 50000), ("Surgery", 32000)), _facts(totals, adjustments))
    assert checks.findings == [] and checks.not_checked == []


def test_a_discount_read_as_a_charge_still_explains_the_total():
    lines = _lines(("MRI Brain", 50000), ("Surgery", 32000), ("Discount 10%", 8200))
    assert _find(lines, _facts([73800], [8200])).findings == []


@pytest.mark.parametrize(
    "facts, reason",
    [(None, "not_read"), (_facts(), "no_total"), (_facts([85000], complete=False), "partly_read"), (_facts([85000], [1] * 9), "unclear")],
)
def test_a_total_that_cannot_be_checked_says_why(facts, reason):
    checks = _find(_lines(("MRI Brain", 50000), ("Surgery", 32000)), facts)
    assert checks.findings == []
    assert [(n.check, n.reason) for n in checks.not_checked] == [("total", reason)]


def test_a_bill_with_a_summary_and_its_details_is_not_called_wrong():
    # The first page lists each group, the next pages list what is in it.
    lines = _lines(("Laboratory", 1500), ("Pharmacy", 900), ("CBC", 500), ("LFT", 1000), ("Dolo", 400), ("Pan", 500))
    checks = _find(lines, _facts([2400]))
    assert checks.findings == [] and checks.not_checked[0].reason == "unclear"


def test_a_section_total_read_as_a_line_is_not_called_wrong():
    lines = _lines(("CBC", 500), ("LFT", 1000), ("Lab Total", 1500), ("X Ray", 700))
    checks = _find(lines, _facts([2200]))
    assert checks.findings == [] and checks.not_checked[0].reason == "unclear"


def test_the_order_of_the_lines_is_the_order_on_the_bill():
    lines = _lines(("CBC", 500), ("LFT", 1000), ("Lab Total", 1500), ("X Ray", 700))
    assert _find(lines[::-1], _facts([2200])).findings == []


def test_a_total_with_only_one_line_read_is_not_checked():
    assert _find(_lines(("Surgery", 100)), _facts([500])).not_checked[0].reason == "unclear"


# --- days ---------------------------------------------------------------------
def test_more_room_days_than_the_stay_is_asked_about():
    checks = _find(_lines(("Room Rent 5 days", 22500), ("X Ray", 700)), _facts([23200], **STAY))
    [finding] = checks.findings
    assert finding.kind == "more_days_than_stay"
    assert (finding.days_billed, finding.days_possible) == (5, 4), "the first and the last day both count"
    assert (finding.admission, finding.discharge) == ("2026-09-03", "2026-09-06")


@pytest.mark.parametrize(
    "names",
    [
        ("Room Rent 3 days",),
        ("Room Rent 4 days",),
        ("Room Rent (Qty 4)",),
        ("ICU 2 days", "Ward 3 days"),  # the day of the move may be billed in both
        ("Room Rent 4 days", "Nursing Charges 4 days"),
        ("Room Rent 4 days", "Attendant bed 4 days"),
        ("Medicines for 15 days",),
        ("Holter 7 days",),
        ("ICU consultation (Qty 9)",),
        ("Room Rent",),
    ],
)
def test_days_that_can_be_right_are_not_asked_about(names):
    assert "more_days_than_stay" not in _kinds(_find(_lines(*((n, 100) for n in names)), _facts(**STAY)))


def test_ward_and_icu_days_are_added_together():
    [finding] = _find(_lines(("ICU Charges 4 days", 40000), ("Ward 3 days", 9000)), _facts([49000], **STAY)).findings
    assert finding.days_billed == 7 and finding.days_possible == 5 and len(finding.lines) == 2


def test_nursing_days_are_checked_on_their_own():
    [finding] = _find(_lines(("Room Rent 3 days", 1), ("Nursing Charges 6 days", 2)), _facts([3], **STAY)).findings
    assert [ln.item_name for ln in finding.lines] == ["Nursing Charges 6 days"]


def test_days_without_the_dates_of_the_stay_say_so():
    checks = _find(_lines(("Room Rent 5 days", 100), ("X Ray", 1)), _facts([101]))
    assert [(n.check, n.reason) for n in checks.not_checked] == [("days", "no_dates")]


# --- a package ----------------------------------------------------------------
def test_care_billed_next_to_a_package_is_asked_about():
    lines = _lines(("Appendectomy Package", 65000), ("Operation Theatre Charges", 9000), ("Anaesthesia Charges", 7000), ("MRI Brain", 5000))
    [finding] = _find(lines, _facts([86000])).findings
    assert finding.kind == "beside_package"
    assert finding.package.item_name == "Appendectomy Package"
    assert [ln.line_id for ln in finding.lines] == ["L1", "L2"] and finding.lines_total == 16000


@pytest.mark.parametrize(
    "names",
    [
        ("Appendectomy", "Operation Theatre Charges"),
        ("Appendectomy Package", "MRI Brain"),
        ("Appendectomy Package", "Knee Implant"),  # implants are paid in addition
        ("Appendectomy (non-package)", "Nursing Charges"),
        ("Items outside package", "Nursing Charges"),
        ("Health Check Package", "Registration Charges"),
        ("Chemotherapy Package", "Room Rent"),  # room rent is paid in addition
        ("Appendectomy Package", "Second Surgery Package"),
    ],
)
def test_lines_that_may_be_billed_beside_a_package_are_not_asked_about(names):
    assert _find(_lines(*((n, 100 + i) for i, n in enumerate(names)))).findings == []


def test_a_package_covers_only_its_own_document():
    assert check_bill(_lines(("Appendectomy Package", 1)) + _lines(("Nursing Charges", 2), doc="Document 2"), {}).findings == []


# --- general ------------------------------------------------------------------
def test_no_lines_means_nothing_to_say():
    checks = check_bill([], {})
    assert checks.findings == [] and checks.not_checked == []


@pytest.mark.parametrize("damaged", [[], "x", {"totals": "x"}, {"totals": [None]}, {"totals": [1], "adjustments": None, "complete": "yes"}, {"admission": "soon", "discharge": 5, "complete": True}])
def test_damaged_stored_facts_are_ignored(damaged):
    assert check_bill(_lines(("CBC", 5), ("Room Rent 9 days", 6)), {"Document 1": damaged}).findings == []


def test_five_hundred_lines_are_checked_quickly():
    lines = _lines(*((f"Test {i}", 100 + i % 7) for i in range(500)))
    assert _find(lines, _facts([1], [3, 5, 7, 11, 13, 17])).findings is not None


def test_a_section_total_that_was_kept_makes_the_total_unclear():
    lines = _lines(("CBC", 500), ("LFT", 1000), ("Lab Total", 1600), ("X Ray", 700))
    checks = _find(lines, _facts([2300]))
    assert checks.findings == [] and checks.not_checked[0].reason == "unclear"


def _hindi(*lines, facts=None):
    own = [BillLine(line_id=str(n), item_name=name, charged=charged, document="D", number=n) for n, (name, charged) in enumerate(lines, 1)]
    return check_bill(own, {"D": facts or {"totals": [], "adjustments": [], "admission": "2026-09-03", "discharge": "2026-09-06", "complete": True}})


def test_hindi_and_marathi_lines_get_the_same_questions():
    found = _hindi(("कमरा किराया 6 दिन", 9000.0), ("छाती का एक्स-रे", 350.0), ("छाती का एक्स-रे", 350.0), ("सर्जरी पैकेज", 40000.0)).findings
    assert [f.kind for f in found] == ["repeated_line", "more_days_than_stay", "beside_package"]
    assert found[1].days_billed == 6
    assert [f.kind for f in _hindi(("खोली भाडे ६ दिवस", 9000.0)).findings] == ["more_days_than_stay"]


@pytest.mark.parametrize("name", ["नर्सिंग शुल्क", "दवाइयाँ", "सलाइन", "इंजेक्शन", "डॉक्टर भेट", "झकमक जाँच"])
def test_a_repeat_that_is_normal_or_not_understood_is_not_asked_about(name):
    assert _hindi((name, 300.0), (name, 300.0)).findings == []


def test_a_room_line_that_is_not_fully_understood_is_not_counted():
    assert _hindi(("झकमक कमरा 9 दिन", 9000.0)).findings == []
