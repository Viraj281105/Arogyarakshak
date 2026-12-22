"""The settlement explainer (B3 prototype). Every expected amount below was worked out by hand."""

import pytest
from pydantic import ValidationError

from bimanyay.settlement import Category, Cause, PolicyFacts, SettlementInput, explain_settlement

C = Category

# Room 5 days at 8,000 = 40,000. Doctors and theatre 60,000. Tests 7,310. Medicines 12,480.
# Non-medical 1,270 + 640 = 1,910. Consumables 3,150. Bill total 1,24,850.
BILL = [
    ("Room rent", 40000, C.ROOM),
    ("Surgeon fee", 45000, C.ASSOCIATED),
    ("Operation theatre", 15000, C.ASSOCIATED),
    ("Blood tests", 7310, C.DIAGNOSTIC),
    ("Medicines", 12480, C.MEDICINE),
    ("Registration", 1270, C.NON_MEDICAL),
    ("Toiletries", 640, C.NON_MEDICAL),
    ("Gloves and syringes", 3150, C.CONSUMABLE),
]


ODD = [213, 377, 491, 602, 718, 839, 951, 1067, 1184, 1293, 1408, 1526, 1639, 1757, 1871]


def explain(paid, bill=BILL, days=5, **policy):
    return explain_settlement(SettlementInput(
        lines=[{"description": d, "amount": a, "category": c} for d, a, c in bill],
        room_days=days, paid_amount=paid, policy=PolicyFacts(**policy),
    ))


def combos(result):
    return [frozenset(e.causes) for e in result.explanations]


def find(result, *causes):
    return next((e for e in result.explanations if set(e.causes) == set(causes)), None)


def test_a_bill_paid_in_full_has_nothing_to_explain():
    assert explain(124850).outcome == "paid_in_full"
    assert explain(124850).explanations == []


def test_all_non_medical_items_removed():
    e = find(explain(122940), Cause.ITEMS_NOT_COVERED)  # 124850 - 1910
    assert e and e.excluded_total == 1910 and set(e.example_items) == {"Registration", "Toiletries"}


def test_a_ten_percent_co_payment():
    e = find(explain(112365), Cause.CO_PAYMENT)  # 90% of 124850
    assert e and e.co_payment_percent == 10


def test_room_limit_with_related_charges():
    # Limit 5,000 of 8,000. Room cut 3,000 x 5 = 15,000. Related 60,000 x 3/8 = 22,500. 124850 - 37500 = 87350
    e = find(explain(87350), Cause.ROOM_LIMIT)
    assert e and e.room_limit_per_day == 5000 and e.room_method == "related_charges"


def test_different_settings_of_the_same_rule_are_all_shown():
    # 4 days at 10,000. A limit of 2,000 on the room only cuts 8,000 x 4 = 32,000.
    # A limit of 6,000 with related charges cuts 4,000 x 4 = 16,000 and 40,000 x 4/10 = 16,000: also 32,000.
    bill = [("Room rent", 40000, C.ROOM), ("Surgeon fee", 40000, C.ASSOCIATED), ("Medicines", 9000, C.MEDICINE)]
    e = find(explain(57000, bill=bill, days=4), Cause.ROOM_LIMIT)
    seen = {(s.room_method, s.room_limit_per_day) for s in e.settings}
    assert {("room_only", 2000), ("related_charges", 6000)} <= seen
    assert (e.settings[0].room_method, e.settings[0].room_limit_per_day) == (e.room_method, e.room_limit_per_day)


def test_room_limit_applied_to_everything_but_medicines_is_named_and_questioned():
    # Others = 124850 - 40000 - 12480 = 72370. Cut 15,000 + 72370 x 3/8 = 27138.75. Paid 82711.25, rounded 82711
    e = find(explain(82711), Cause.ROOM_LIMIT)
    assert e and e.room_method == "everything_but_medicines"
    assert any("tests" in q.lower() for q in e.questions)


def test_room_limit_on_the_room_only():
    e = find(explain(109850), Cause.ROOM_LIMIT)  # only 15,000 off
    assert e and e.room_method == "room_only" and e.room_limit_per_day == 5000


def test_three_rules_at_once():
    # 124850 - 1910 = 122940; - 37500 = 85440; x 0.9 = 76896
    e = find(explain(76896), Cause.ITEMS_NOT_COVERED, Cause.ROOM_LIMIT, Cause.CO_PAYMENT)
    assert e


def test_a_limit_on_the_whole_claim_then_co_payment():
    e = find(explain(45000), Cause.CLAIM_LIMIT, Cause.CO_PAYMENT)  # 50,000 less 10%
    assert e
    known = find(explain(45000, co_payment_percent=10), Cause.CLAIM_LIMIT, Cause.CO_PAYMENT)
    assert known.claim_limit == 50000 and known.co_payment_percent == 10


def test_every_explanation_can_be_redone_by_hand():
    for paid in (122940, 112365, 87350, 82711, 109850, 76896, 45000):
        result = explain(paid)
        assert result.explanations
        for e in result.explanations:
            assert e.steps[0].amount == 124850
            running = sum(s.amount for s in e.steps)
            assert abs(running - paid) <= 1.0, (paid, e)
            assert all(s.amount <= 0 for s in e.steps[1:])


def test_known_policy_facts_are_obeyed():
    result = explain(76896, room_limit_per_day=5000, co_payment_percent=10)
    assert result.explanations
    for e in result.explanations:
        assert e.room_limit_per_day in (None, 5000) and e.co_payment_percent in (None, 10)
    assert Cause.CO_PAYMENT not in {c for e in explain(122940, co_payment_percent=0).explanations for c in e.causes}
    assert Cause.ROOM_LIMIT not in {c for e in explain(87350, no_room_limit=True).explanations for c in e.causes}


def test_a_known_rule_that_must_apply_is_not_left_out():
    # The policy has a 10% co-payment, so an answer without it contradicts the policy.
    for e in explain(76896, co_payment_percent=10).explanations:
        assert Cause.CO_PAYMENT in e.causes
    for e in explain(87350, room_limit_per_day=5000).explanations:
        assert Cause.ROOM_LIMIT in e.causes or Cause.CLAIM_LIMIT in e.causes


def test_an_amount_no_rule_gives_is_said_to_be_unexplained():
    bill = [("Room rent", 40000, C.ROOM), ("Surgeon fee", 45000, C.ASSOCIATED), ("Medicines", 12480, C.MEDICINE)]
    result = explain(93217, bill=bill)
    assert result.outcome == "no_explanation" and result.explanations == []
    assert result.questions


def test_when_almost_any_amount_would_fit_the_result_warns():
    # Fifteen odd-priced small items: some subset of them adds up to nearly any amount.
    bill = BILL[:5] + [(f"Item {i}", a, C.NON_MEDICAL) for i, a in enumerate(ODD)]
    total = sum(a for _, a, _ in bill)
    result = explain(total - 7777, bill=bill)
    assert result.outcome == "could_be_chance"


def test_it_never_says_which_rule_was_used_or_that_the_insurer_was_wrong():
    text = explain(82711).model_dump_json().lower()
    for word in ("wrongful", "illegal", "violat", "you are owed", "must pay"):
        assert word not in text
    assert "does not show which" in text


def test_the_next_question_separates_the_explanations():
    result = explain(76896)
    if len(result.explanations) > 1:
        assert result.next_question in {"room_limit", "co_payment", "items_not_covered", "claim_limit"}


@pytest.mark.parametrize("bad", [
    {"paid": -1}, {"paid": float("nan")}, {"paid": 124852}, {"paid": 100, "days": 0},
    {"paid": 100, "co_payment_percent": 101}, {"paid": 100, "room_limit_per_day": -5},
    {"paid": 100, "room_limit_per_day": 5000, "no_room_limit": True},
])
def test_inputs_that_cannot_be_true_are_refused(bad):
    with pytest.raises(ValidationError):
        explain(bad.pop("paid"), days=bad.pop("days", 5), **bad)


def test_a_bill_without_a_room_charge_has_no_room_explanation():
    bill = [line for line in BILL if line[2] is not C.ROOM]
    result = explain(sum(a for _, a, _ in bill) * 0.9, bill=bill, days=None)
    assert find(result, Cause.CO_PAYMENT)
    assert Cause.ROOM_LIMIT not in {c for e in result.explanations for c in e.causes}


def test_nothing_paid_is_left_to_the_rejection_path():
    assert explain(0).outcome == "nothing_paid"
