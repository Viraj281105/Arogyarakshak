"""Plan item I6: the Ombudsman's conditions and offices, from the Rules' own words and the Council's own list (ADR-076)."""

from datetime import date

import pytest

from bimanyay.dispute_models import DisputeInput
from bimanyay.ombudsman_check import check_ombudsman, clock, one_month_after
from bimanyay.ombudsman_offices import OFFICES, STATES, OfficeRow, office_for, row_problems
from test_dispute import BASE, NEW, REFUSED, SILENT, TODAY, case


def state_of(check, key):
    return next(c.state for c in check.conditions if c.key == key)


@pytest.mark.parametrize("day, after", [
    (date(2026, 1, 31), date(2026, 2, 28)), (date(2028, 1, 31), date(2028, 2, 29)), (date(2026, 12, 15), date(2027, 1, 15)), (date(2026, 3, 31), date(2026, 4, 30)),
])
def test_one_month_is_a_calendar_month(day, after):
    assert one_month_after(day) == after


def test_the_year_runs_from_the_refusal_and_the_earlier_reading_is_shown_beside_it():
    times = clock(case(**REFUSED))
    assert times.file_by == date(2027, 11, 20)
    assert (times.safer_by, times.counted_from) == (date(2027, 10, 4), "first_letter")
    check = check_ombudsman(case(**REFUSED), TODAY)
    assert check.safer_by == "2027-10-04" and "2027-10-04" in check.safer_note


def test_after_silence_the_year_runs_from_the_end_of_the_month():
    assert clock(case(**SILENT)).file_by == date(2027, 11, 10)


def test_the_last_day_of_the_year_is_still_in_time():
    data = case(**REFUSED, court_case=False)
    assert check_ombudsman(data, date(2027, 11, 20)).verdict == "CONDITIONS_MET"
    assert check_ombudsman(data, date(2027, 11, 21)).verdict == "LATE"


def test_an_unknown_fact_is_a_question_never_a_yes():
    check = check_ombudsman(case(**REFUSED), TODAY)
    assert (state_of(check, "court"), check.verdict) == ("unknown", "NEEDS_ANSWERS")
    assert check_ombudsman(case(**REFUSED, court_case=True), TODAY).verdict == "CANNOT"


def test_more_than_fifty_lakh_is_said_and_does_not_block():
    big = {"claimed_amount": 9_000_000, "denied_or_deducted_amount": 5_000_001}
    check = check_ombudsman(case(big, **REFUSED, court_case=False), TODAY)
    assert (state_of(check, "amount"), check.verdict) == ("note", "CONDITIONS_MET")
    assert state_of(check_ombudsman(case({**big, "denied_or_deducted_amount": 5_000_000}, **REFUSED), TODAY), "amount") == "met"


def test_with_no_answer_yet_only_the_first_facts_count():
    stray = DisputeInput(earlier=BASE, now={**BASE, **NEW, "denial_category": "CASHLESS_REFUSED"}, **SILENT, court_case=False)
    assert state_of(check_ombudsman(stray, TODAY), "kind") == "met"


def test_every_condition_names_its_rule():
    assert all(c.rule and c.rule[:2] in ("13", "14", "17") for c in check_ombudsman(case(**REFUSED), TODAY).conditions)


def test_the_office_table_has_no_problem_and_covers_every_state():
    assert row_problems(OFFICES) == []
    assert {row.state for row in OFFICES} == set(STATES) and len(STATES) == 36
    assert len({row.office.centre for row in OFFICES}) == 18


def test_a_row_without_an_official_source_would_be_caught():
    good = OFFICES[0]
    bad = OfficeRow("Gujarat", good.office.model_copy(update={"source_url": "https://cioins.co.in.example.org/x", "read_on": "soon"}))
    assert len(row_problems([bad])) == 2
    assert row_problems([good, good]) and row_problems([OfficeRow("Bombay", good.office)])


@pytest.mark.parametrize("state, centres", [
    ("Maharashtra", {"Mumbai", "Pune", "Thane"}), ("Uttar Pradesh", {"Lucknow", "Noida"}), ("Haryana", {"Chandigarh", "Delhi"}),
    ("Puducherry", {"Chennai", "Hyderabad", "Kochi"}),
])
def test_a_split_state_shows_every_office_with_its_part_and_chooses_none(state, centres):
    answer = office_for(state)
    assert answer.status == "SPLIT" and {o.centre for o in answer.offices} == centres
    assert all(o.part_of_state for o in answer.offices)


def test_a_whole_state_has_one_office_and_no_state_has_none():
    goa = office_for("Goa")
    assert goa.status == "ONE_OFFICE" and goa.offices[0].email == "oio.pune@cioins.co.in"
    assert office_for(None).status == "STATE_NOT_GIVEN" and office_for(None).offices == []
    assert office_for("Goa", rows=[]).status == "NOT_ON_LIST"
    assert goa.official_page.startswith("https://www.cioins.co.in/") and goa.read_on == "2026-12-29"


def test_the_addresses_are_the_shown_ones_with_a_pin_code_and_an_official_mailbox():
    import re
    for row in OFFICES:
        assert re.search(r"\d{3} \d{3}$", row.office.address), row.office.centre
        assert re.fullmatch(r"oio\.[a-z]+@cioins\.co\.in", row.office.email)
    assert "Arera Hills" in office_for("Madhya Pradesh").offices[0].address
