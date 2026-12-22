"""Guards the settlement explainer prototype against a silent drop (B3). Invented bills, development seed."""

import random

from app.evaluation import settlement as ev


def test_the_invented_insurer_does_the_sums_worked_out_by_hand():
    bill = {"days": 5, "rate": 8000.0, "lines": [
        {"description": "Room rent", "amount": 40000.0, "category": "room"},
        {"description": "Surgeon", "amount": 60000.0, "category": "associated"},
        {"description": "Tests", "amount": 8000.0, "category": "diagnostic"},
        {"description": "Soap", "amount": 1000.0, "category": "non_medical"},
    ]}
    assert ev._settle(bill, {"room": (5000.0, "room_only")}) == 94000
    assert ev._settle(bill, {"room": (5000.0, "related_charges"), "excluded": (3,)}) == 25000 + 37500 + 8000
    assert ev._settle(bill, {"room": (5000.0, "everything_but_medicines"), "excluded": (3,)}) == 25000 + 37500 + 5000
    assert ev._settle(bill, {"claim_limit": 50000.0, "co_payment": 10}) == 45000


def test_a_rule_hidden_by_a_limit_is_not_part_of_the_true_answer():
    bill = ev.make_bill(random.Random(3), 15)
    total = sum(line["amount"] for line in bill["lines"])
    rules = {"claim_limit": round(total * 0.2), "excluded": (len(bill["lines"]) - 1,), "co_payment": 10}
    assert ev.rules_that_mattered(bill, rules) == {"claim_limit", "co_payment"}


def test_the_explainer_still_meets_the_plan_with_correct_categories():
    for policy_known in (False, True):
        cell = ev.evaluate_cell(1, 30, policy_known, 0.0, bills=150)
        assert cell["true_combination_missing"] <= 0.08
        assert cell["median_combinations_listed"] <= 3
        assert cell["unknown_rule_explained_without_warning"] <= 0.12
