import pytest

from billnyay.agents.judge import run_judge_agent
from billnyay.bill_checks import BillFinding, FindingLine
from billnyay.bill_query_letter import QueriedLine, render_bill_query_letter


def test_lists_every_line_with_its_amounts_and_the_rate_list():
    letter = render_bill_query_letter(
        [QueriedLine("MRI Brain", 12000, 2750, "₹2,750 per service"), QueriedLine("Ward", 9000, 4500)],
        "CGHS-2025-10-13-NABH-TIER1",
    )
    assert "MRI Brain: billed ₹12,000; CGHS reference ₹2,750 (₹2,750 per service)" in letter
    assert "Ward: billed ₹9,000; CGHS reference ₹4,500\n" in letter
    assert "CGHS-2025-10-13-NABH-TIER1" in letter
    assert "not a cap" in letter


def test_says_when_the_rate_list_version_is_unknown():
    assert "(version not recorded)" in render_bill_query_letter([QueriedLine("X", 2, 1)], None)


@pytest.mark.parametrize("language", ["hi", "mr"])
def test_hindi_and_marathi_keep_names_and_figures(language):
    letter = render_bill_query_letter([QueriedLine("MRI Brain", 12000, 2750)], "V1", language)
    assert "MRI Brain" in letter and "₹12,000" in letter and "₹2,750" in letter and "V1" in letter
    assert "SUBJECT" not in letter


def test_unknown_language_falls_back_to_english():
    assert render_bill_query_letter([QueriedLine("X", 2, 1)], "V1", "ta").startswith("SUBJECT:")


def test_refuses_an_empty_list():
    with pytest.raises(ValueError):
        render_bill_query_letter([], "V1")


# --- questions that need no rate ----------------------------------------------
def _line(name, charged):
    return FindingLine(item_name=name, charged=charged)


FINDINGS = [
    BillFinding(kind="repeated_line", lines=[_line("CBC", 500), _line("CBC", 500)], lines_total=1000),
    BillFinding(kind="total_differs", lines_total=82000, stated_total=85000, difference=3000),
    BillFinding(
        kind="more_days_than_stay", lines=[_line("Room Rent 5 days", 22500)], lines_total=22500, days_billed=5, days_possible=4,
        admission="2026-09-03", discharge="2026-09-06",
    ),
    BillFinding(kind="beside_package", lines=[_line("OT Charges", 9000)], lines_total=9000, package=_line("Appendectomy Package", 65000)),
]


@pytest.mark.parametrize("language", ["en", "hi", "mr"])
@pytest.mark.parametrize("lines", [[], [QueriedLine("MRI Brain", 12000, 2750)]])
def test_the_letter_asks_each_question_with_its_lines_and_sum(language, lines):
    letter = render_bill_query_letter(lines, "V1", language, findings=FINDINGS)
    for figure in ("CBC", "₹500", "₹82,000", "₹85,000", "₹3,000", "Room Rent 5 days", "03/09/2026", "06/09/2026", "OT Charges", "Appendectomy Package"):
        assert figure in letter
    assert "{" not in letter and "None" not in letter
    assert ("V1" in letter) == bool(lines), "the rate list is named only when a line was compared with it"


def test_without_a_line_above_the_reference_the_letter_does_not_speak_of_one():
    letter = render_bill_query_letter([], "V1", findings=FINDINGS[:1])
    assert "above CGHS" not in letter and "not proof" in letter


@pytest.mark.parametrize("language", ["en", "hi", "mr"])
@pytest.mark.parametrize("finding", FINDINGS)
def test_a_letter_with_one_question_is_a_complete_bill_query(language, finding):
    card = run_judge_agent(render_bill_query_letter([], None, language, findings=[finding]), letter_kind="hospital_bill_query")
    assert card.issues == []


# --- an operation above its package rate (ADR-050) ------------------------------
def _package(lines):
    from billnyay.package_view import PackageGroup, PackageLine, PackageOperation, PackageView

    return PackageView(
        operations=[PackageOperation(item_name="Appendicectomy", charged=40000, code="AG045", name="Appendicectomy", reference=35000)],
        groups=[PackageGroup(place="included", amount=1, lines=[PackageLine(item_name=n, charged=c) for n, c in lines])],
        billed=63000, reference=35000, difference=28000, days_covered=7,
    )


@pytest.mark.parametrize("language", ["en", "hi", "mr"])
def test_the_letter_names_the_largest_lines_and_counts_the_rest(language):
    text = render_bill_query_letter([], None, language, packages=[_package([(f"Item {n}", 100 + n) for n in range(30)])])
    asked = next(line for line in text.splitlines() if "Appendicectomy" in line)
    assert "Item 29 (₹129)" in asked and "Item 22 " in asked and "Item 21 " not in asked and "22" in asked.split("Item 22")[1]
    assert "₹63,000" in asked and "₹35,000" in asked and "AG045" in asked and "{" not in text


def test_only_an_operation_above_its_rate_is_worth_asking_about():
    from billnyay.package_view import worth_asking

    view = _package([("OT Charges", 15000)])
    within = view.model_copy(update={"difference": 0.0})
    not_compared = view.model_copy(update={"difference": None})
    assert worth_asking([view, within, not_compared]) == [view]
    own = BillFinding(kind="beside_package", lines=[], lines_total=1)
    assert worth_asking([view], [own]) == []
