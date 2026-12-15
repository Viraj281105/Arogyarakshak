"""Roadmap 4.4: a deduction is matched to bill lines by arithmetic only; ambiguity is reported, never resolved."""

import pytest
from pydantic import ValidationError

from bimanyay.deductions import DeductionMatchInput, match_deduction


def run(deducted, lines):
    return match_deduction(DeductionMatchInput(deducted_amount=deducted, lines=[{"description": d, "amount": a} for d, a in lines]))


def test_a_single_line_equal_to_the_deduction_is_the_one_match():
    r = run(5000, [("Room rent", 12000), ("Surgeon fee", 5000), ("Medicines", 3100)])
    assert r.outcome == "one_match" and r.matches[0].descriptions == ["Surgeon fee"] and r.matches[0].line_indexes == [1]


def test_two_lines_that_add_up_are_found():
    r = run(4100, [("Room rent", 12000), ("Gloves", 1500), ("Registration", 2600)])
    assert r.outcome == "one_match" and sorted(r.matches[0].descriptions) == ["Gloves", "Registration"]


def test_three_and_four_line_sets_are_found_on_a_small_bill():
    assert run(600, [("a", 100), ("b", 200), ("c", 300), ("d", 5000)]).matches[0].line_indexes == [0, 1, 2]
    assert len(run(1000, [("a", 100), ("b", 200), ("c", 300), ("d", 400), ("e", 7000)]).matches[0].line_indexes) == 4


def test_no_combination_is_no_match_and_says_nothing_about_the_insurer():
    r = run(777, [("a", 100), ("b", 200)])
    assert r.outcome == "no_match" and r.matches == [] and r.match_count == 0
    assert "not a finding about the insurer" in r.notice


def test_two_different_explanations_are_both_shown_not_picked():
    r = run(300, [("a", 100), ("b", 200), ("c", 300)])
    assert r.outcome == "several_matches" and r.match_count == 2
    assert [m.line_indexes for m in r.matches] == [[2], [0, 1]]  # smallest set first, none chosen


def test_when_numbers_point_everywhere_the_answer_is_too_many():
    r = run(200, [(f"item {i}", 100) for i in range(30)])
    assert r.outcome == "too_many" and r.matches == [] and r.match_count > 5


def test_paise_tolerance_and_rounding():
    assert run(100.00, [("a", 100.004)]).outcome == "one_match"
    assert run(100.00, [("a", 101.00)]).outcome == "no_match"


def test_large_bills_search_one_and_two_line_sets_only():
    lines = [(f"l{i}", 1000 + i) for i in range(200)] + [("x", 7), ("y", 11), ("z", 13)]
    r = run(31, lines)  # needs the three lines 7 + 11 + 13: out of reach on a 203-line bill
    assert r.outcome == "no_match" and r.searched_sets_up_to == 2
    assert run(18, lines).matches[0].descriptions == ["x", "y"]


def test_consumable_words_are_flagged_with_the_heuristic_disclaimer():
    r = run(10, [("Surgical Gloves", 10), ("Bed", 500)])
    assert r.possible_consumable_lines == [0] and r.possible_consumable_total == 10
    assert "not the insurer's or IRDAI's" in r.consumable_notice


def test_share_of_bill_and_zero_amount_lines():
    r = run(250, [("a", 0), ("b", 250), ("c", 750)])
    assert r.bill_total == 1000 and r.deducted_share_of_bill == 0.25 and r.matches[0].line_indexes == [1]


@pytest.mark.parametrize("bad", [dict(deducted_amount=0, lines=[{"description": "a", "amount": 1}]),
                                 dict(deducted_amount=5, lines=[]),
                                 dict(deducted_amount=5, lines=[{"description": " ", "amount": 1}]),
                                 dict(deducted_amount=5, lines=[{"description": "a", "amount": -1}])])
def test_invalid_input_is_refused(bad):
    with pytest.raises(ValidationError):
        DeductionMatchInput(**bad)
