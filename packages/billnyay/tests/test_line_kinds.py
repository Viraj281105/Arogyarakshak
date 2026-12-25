"""The kind of a bill line on the audit: the matched CGHS row's own speciality first, then the line's words."""

import pytest

from billnyay import full_list
from billnyay.line_kinds import kind_of_line, money_by_kind


@pytest.mark.parametrize("speciality, name, kind", [
    ("Laboratory Investigation", "Aspergillus Fumigatus", "tests"),
    ("Biopsies", "Trucut Needle", "tests"),
    ("Consultation", "Senior visit", "doctor"),
    ("ENT Procedure", "Cheek Advancement", "treatment"),
    ("Physiotherapy", "Tilt Training", "treatment"),
    ("General Surgery", "Phimosis Under LA", "treatment"),
])
def test_the_rows_own_speciality_wins(speciality, name, kind):
    assert kind_of_line(name, speciality) == kind


@pytest.mark.parametrize("speciality", [None, "", "Critical Care", "Blood Component Charges", "Room Tariff", "Something new"])
def test_a_speciality_that_does_not_settle_it_leaves_it_to_the_words(speciality):
    assert kind_of_line("ICU Charges 2 days", speciality) == "room"
    assert kind_of_line("Zzyzx Gadget", speciality) == "unsorted"


def test_most_rows_of_the_official_list_get_a_kind():
    rows = full_list.load_rows()
    kinds = [kind_of_line(r.name, r.speciality) for r in rows]
    assert len(rows) > 1900 and kinds.count("unsorted") / len(rows) < 0.02


def test_money_is_added_up_per_kind_largest_first_and_unsorted_last():
    groups = money_by_kind([("tests", 500), ("unsorted", 9000), ("room", 1000.5), ("tests", 700), ("room", 1000.5), ("fees", 0)])
    assert [(g.kind, g.lines, g.amount) for g in groups] == [("room", 2, 2001.0), ("tests", 2, 1200.0), ("fees", 1, 0.0), ("unsorted", 1, 9000.0)]


def test_no_lines_give_no_groups():
    assert money_by_kind([]) == []
