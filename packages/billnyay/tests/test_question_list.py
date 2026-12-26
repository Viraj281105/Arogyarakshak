"""The points a person can put in the letter to the hospital, biggest first (ADR-054)."""

import pytest

from billnyay.agents.judge import run_judge_agent
from billnyay.bill_checks import BillFinding, FindingLine
from billnyay.bill_query_letter import QueriedLine, render_bill_query_letter
from billnyay.package_view import PackageGroup, PackageOperation, PackageView
from billnyay.question_list import AuditedLine, list_questions


def _line(name, charged, line_id=None):
    return FindingLine(line_id=line_id or name, item_name=name, charged=charged)


LINES = [
    AuditedLine("a", "MRI", 12000, 2750, "overcharged"),
    AuditedLine("b", "Nursing", 800, 0, "bundled"),
    AuditedLine("c", "Ward", 4000, 4500, "within_benchmark"),
    AuditedLine("d", "Sundries", 50000, None, "not_benchmarked"),
    AuditedLine("e", "Files", 90, None, "not_benchmarked"),
]
FINDINGS = [
    BillFinding(kind="total_differs", document="Document 1", lines_total=82000, stated_total=85000, difference=3000),
    BillFinding(kind="repeated_line", lines=[_line("CBC", 500, "x"), _line("CBC", 500, "y"), _line("CBC", 500, "z")], lines_total=1500),
    BillFinding(kind="more_days_than_stay", lines=[_line("Room 5 days", 22500, "r")], lines_total=22500, days_billed=5, days_possible=4),
    BillFinding(kind="beside_package", lines=[_line("OT", 9000, "o")], lines_total=9000, package=_line("Package", 65000, "p")),
]
VIEW = PackageView(
    document="Document 2",
    operations=[PackageOperation(line_id="op", item_name="Appendicectomy", charged=40000, code="AG045", name="Appendicectomy", reference=35000)],
    groups=[PackageGroup(place="included", amount=1, lines=[])], billed=63000, reference=35000, difference=28000, days_covered=7,
)


def test_the_points_worth_asking_come_first_the_biggest_on_top():
    asked = list_questions(LINES, FINDINGS, [])
    assert [(q.about, q.index, q.amount) for q in asked if q.suggested] == [
        ("finding", 2, 22500), ("line", 0, 9250), ("finding", 3, 9000), ("finding", 0, 3000), ("finding", 1, 1000), ("line", 1, 800),
    ]


def test_a_line_that_was_not_compared_can_be_asked_about_but_is_not_suggested():
    rest = [q for q in list_questions(LINES, FINDINGS, []) if not q.suggested]
    assert [(q.about, q.index, q.amount) for q in rest] == [("line", 3, 50000), ("line", 4, 90)]


def test_a_line_at_or_below_the_reference_has_no_question():
    assert list_questions([LINES[2]], [], []) == []


def test_a_line_without_an_id_or_an_amount_has_none():
    assert list_questions([AuditedLine(None, "MRI", 9, 1, "overcharged"), AuditedLine("z", "Free", 0, None, "not_benchmarked")], [], []) == []


def test_only_an_operation_above_its_rate_is_a_question_and_it_keeps_its_place():
    within = VIEW.model_copy(update={"difference": 0.0})
    [one] = list_questions([], [], [within, VIEW])
    assert (one.about, one.index, one.amount, one.suggested) == ("package", 1, 28000, True)


def test_every_question_has_its_own_id_that_does_not_depend_on_its_place():
    asked = list_questions(LINES, FINDINGS, [VIEW])
    ids = {q.id for q in asked}
    assert len(ids) == len(asked) == 9
    assert {q.id for q in list_questions(LINES[::-1], FINDINGS[::-1], [VIEW])} == ids


def test_an_operation_asked_about_with_its_package_is_not_asked_about_twice():
    operation = AuditedLine("op", "Appendicectomy", 40000, 35000, "overcharged")
    assert [q.about for q in list_questions([operation, LINES[0]], [], [VIEW])] == ["package", "line"]
    not_asked = VIEW.model_copy(update={"difference": None})
    assert [q.about for q in list_questions([operation], [], [not_asked])] == ["line"], "without the package question it stays"


# --- the two sentences only this list needs -------------------------------------
@pytest.mark.parametrize("language", ["en", "hi", "mr"])
def test_a_letter_can_ask_only_what_a_line_covers(language):
    letter = render_bill_query_letter([], "V1", language, unexplained=[_line("Sundries", 50000)])
    assert "Sundries" in letter and "₹50,000" in letter and "CGHS" not in letter and "{" not in letter
    assert run_judge_agent(letter, letter_kind="hospital_bill_query").issues == []


@pytest.mark.parametrize("language", ["en", "hi", "mr"])
def test_a_letter_can_ask_why_a_line_is_billed_separately(language):
    letter = render_bill_query_letter([], "V1", language, separate=[_line("Nursing", 800)])
    assert "Nursing" in letter and "₹800" in letter and "CGHS" in letter and "{" not in letter
    assert run_judge_agent(letter, letter_kind="hospital_bill_query").issues == []


def test_they_follow_the_lines_above_the_reference():
    letter = render_bill_query_letter([QueriedLine("MRI", 12000, 2750)], "V1", unexplained=[_line("Sundries", 50000)])
    assert letter.index("MRI") < letter.index("Sundries")


@pytest.mark.parametrize("language, heading", [("en", "Lines billed above the reference"), ("hi", "संदर्भ से अधिक बिल की गई मदें"), ("mr", "संदर्भापेक्षा जास्त बिल केलेल्या बाबी")])
def test_a_mixed_letter_never_says_that_every_line_was_compared(language, heading):
    letter = render_bill_query_letter([QueriedLine("MRI", 12000, 2750)], "V1", language, unexplained=[_line("Sundries", 50000)])
    subject, intro = letter.splitlines()[0], letter.splitlines()[4]
    assert "CGHS" not in subject, "it is also about a line that was compared with nothing"
    assert f"“{heading}”" in intro and "V1" in intro, "the comparison is said of that list only"
    assert run_judge_agent(letter, letter_kind="hospital_bill_query").issues == []
