"""I8, second part: deductible, limit on the claim, limits on single items, two rooms (ADR-062). Amounts worked out by hand."""

import random
from itertools import permutations

import pytest
from pydantic import ValidationError

from bimanyay.deductions import DeductionMatchInput, match_deduction

# Bill total 1,24,850, as in test_part_payment.py.
BILL = [
    ("Room rent", 40000), ("Surgeon fee", 45000), ("Operation theatre", 15000), ("Blood tests", 7310), ("Medicines", 12480),
    ("Registration", 1270), ("Documentation charges", 640), ("Gloves", 3150),
]


def run(deducted, bill=BILL, limits=None, days=None, groups=None, **policy):
    lines = [
        {"description": d, "amount": a, "limit": (limits or {}).get(d), "days": (days or {}).get(d), "group": (groups or {}).get(d)} for d, a in bill
    ]
    return match_deduction(DeductionMatchInput(deducted_amount=deducted, lines=lines, policy=policy or None))


def by_method(result, method=None):
    return next(c for c in result.calculations if c.room_method == method)


def rules(calculation):
    return [(s.rule, s.base, s.amount) for s in calculation.steps]


# --- a deductible and a limit on the whole claim ---


def test_a_deductible_is_taken_off_the_bill():
    c = by_method(run(10000, deductible=10000))
    assert rules(c) == [("deductible", 124850, 10000)] and c.fit == "exact"


def test_a_deductible_larger_than_the_bill_takes_the_whole_bill():
    c = by_method(run(5000, bill=[("Medicines", 5000)], deductible=20000))
    assert rules(c) == [("deductible", 5000, 5000)] and c.fit == "exact"


def test_a_limit_on_the_claim_cuts_what_is_above_it():
    c = by_method(run(24850, claim_limit=100000))
    assert rules(c) == [("claim_limit", 124850, 24850)] and c.fit == "exact"


def test_a_limit_on_the_claim_that_is_not_reached_cuts_nothing():
    assert run(5000, claim_limit=200000).calculations == []


def test_the_usual_order_is_deductible_then_limit_then_co_payment():
    # 124,850 - 10,000 = 114,850; above 1,00,000: 14,850; 10% of 1,00,000 = 10,000; together 34,850
    c = by_method(run(34850, deductible=10000, claim_limit=100000, co_payment_percent=10))
    assert rules(c) == [("deductible", 124850, 10000), ("claim_limit", 114850, 14850), ("co_payment", 100000, 10000)] and c.fit == "exact"


def test_another_order_is_shown_when_only_that_one_fits():
    # Co-payment first: 12,485; left 1,12,365; deductible 10,000; together 22,485. The usual order gives 21,485.
    c = by_method(run(22485, deductible=10000, co_payment_percent=10))
    assert rules(c) == [("co_payment", 124850, 12485), ("deductible", 112365, 10000)] and c.fit == "exact"
    assert [s.rule for s in by_method(run(9999, deductible=10000, co_payment_percent=10)).steps] == ["deductible", "co_payment"], "none fits: the usual one"


def test_a_deductible_comes_after_the_room_limit():
    # Room 15,000, share 22,500, deductible 10,000: 47,500
    c = by_method(run(47500, room_limit_per_day=5000, room_days=5, deductible=10000), "related_charges")
    assert rules(c)[-1] == ("deductible", 87350, 10000) and c.fit == "exact"


def test_items_not_covered_are_found_behind_a_deductible_and_a_co_payment():
    # Fees 1,910 out; left 1,22,940; deductible 10,000; left 1,12,940; 10% = 11,294; together 23,204
    c = by_method(run(23204, deductible=10000, co_payment_percent=10))
    assert c.fit == "exact" and [sorted(s.descriptions) for s in c.item_sets] == [["Documentation charges", "Registration"]]


def test_items_not_covered_are_found_below_a_limit_on_the_claim():
    # Only taking out gloves (3,150) goes below 1,23,000: 124,850 - 3,150 = 121,700
    c = by_method(run(3150, claim_limit=123000))
    assert c.fit == "exact" and rules(c) == [("not_covered", 3150, 3150)]


def test_a_round_sum_is_pointed_out_as_a_question():
    assert run(10000).round_sum == 10000
    assert run(10010).round_sum is None and run(3000).round_sum is None
    assert run(10000, deductible=5000).round_sum is None, "their policy says something else"
    assert run(40000).round_sum is None, "a line of the bill already explains it"


# --- limits on single items ---


def test_an_item_is_held_to_its_own_limit():
    c = by_method(run(20000, limits={"Surgeon fee": 25000}))
    assert rules(c) == [("item_limit", 45000, 20000)] and c.fit == "exact" and c.steps[0].line_index == 1


def test_an_item_within_its_limit_is_not_cut():
    assert run(5000, limits={"Surgeon fee": 50000}).calculations == []


def test_an_item_with_its_own_limit_is_not_cut_again_by_the_room_share():
    # Surgeon to 25,000: 20,000. Room 15,000. Share only of the theatre: 15,000 x 3/8 = 5,625. Together 40,625
    r = run(40625, limits={"Surgeon fee": 25000}, room_limit_per_day=5000, room_days=5)
    c = by_method(r, "related_charges")
    assert rules(c) == [("item_limit", 45000, 20000), ("room_limit", 40000, 15000), ("same_share", 15000, 5625)] and c.fit == "exact"


def test_an_item_with_its_own_limit_is_never_offered_as_not_covered():
    # Room 15,000 leaves 1,270, which is the registration charge, but its limit is known.
    c = by_method(run(16270, limits={"Registration": 2000}, room_limit_per_day=5000, room_days=5), "room_only")
    assert c.fit == "less" and c.item_sets == []


def test_a_limit_is_not_used_on_a_room_line():
    assert run(5000, limits={"Room rent": 100}).calculations == []


# --- two rooms at different rates ---

TWO_ROOMS = [("General ward", 9000), ("Single room", 16000), ("Surgeon fee", 50000), ("Medicines", 5000)]


def test_two_rooms_are_each_held_to_the_limit_for_their_own_days():
    # Ward 3 days at 3,000 is within 5,000. Single room 2 days at 8,000: 16,000 - 10,000 = 6,000.
    # Share: 6,000 of 25,000; 50,000 x 6/25 = 12,000. Taken together, 25,000 is exactly 5 x 5,000 and nothing would be cut.
    r = run(18000, bill=TWO_ROOMS, days={"General ward": 3, "Single room": 2}, room_limit_per_day=5000, room_days=5)
    c = by_method(r, "related_charges")
    assert rules(c) == [("room_limit", 16000, 6000), ("same_share", 50000, 12000)] and c.fit == "exact" and r.room_check == "above_limit"
    assert (c.steps[0].days, c.steps[0].line_index) == (2, 1) and (c.steps[1].room_cut, c.steps[1].room_charge) == (6000, 25000)


def test_the_days_are_read_from_the_line_when_it_gives_them():
    bill = [("General ward 3 days", 9000), ("कमरा किराया २ दिन", 16000)]
    r = run(6000, bill=bill, room_limit_per_day=5000, room_days=5)
    assert r.line_days == [3, 2] and by_method(r, "room_only").fit == "exact"
    assert run(6000, bill=[("Medicines 5 days", 100)]).line_days == [None], "only a room line has days"


def test_a_charge_for_the_whole_stay_is_spread_over_the_rooms():
    # Nursing 2,500 for all 5 days. Single room: 16,000 + 2,500 x 2/5 - 10,000 = 7,000. Ward: 9,000 + 1,500 - 15,000 < 0.
    bill = TWO_ROOMS + [("Nursing charges", 2500)]
    for nursing in (5, None):
        r = run(7000, bill=bill, days={"General ward": 3, "Single room": 2, "Nursing charges": nursing}, room_limit_per_day=5000, room_days=5)
        c = by_method(r, "room_only")
        assert rules(c) == [("room_limit", 16000, 7000)] and c.steps[0].whole_stay == 2500 and c.fit == "exact"


def test_days_that_do_not_add_up_are_said_and_the_rooms_are_taken_together():
    r = run(5000, bill=TWO_ROOMS, days={"General ward": 3, "Single room": 2}, room_limit_per_day=4000, room_days=6)
    assert r.room_days_found == 5
    assert rules(by_method(r, "room_only")) == [("room_limit", 25000, 1000)]
    assert run(5000, bill=TWO_ROOMS, days={"General ward": 3, "Single room": 2}, room_limit_per_day=4000, room_days=5).room_days_found is None


def test_one_room_for_the_whole_stay_is_as_before():
    r = run(15000, days={"Room rent": 5}, room_limit_per_day=5000, room_days=5)
    step = by_method(r, "room_only").steps[0]
    assert (step.base, step.amount, step.days, step.whole_stay) == (40000, 15000, 5, None)


# --- limits of the input, and the arithmetic as a whole ---


@pytest.mark.parametrize("policy", [{"deductible": -1}, {"deductible": float("inf")}, {"claim_limit": 0}, {"claim_limit": -5}])
def test_policy_facts_that_cannot_be_true_are_refused(policy):
    with pytest.raises(ValidationError):
        run(100, **policy)


@pytest.mark.parametrize("line", [{"limits": {"Gloves": -1}}, {"days": {"Room rent": 0}}, {"days": {"Room rent": 400}}])
def test_line_facts_that_cannot_be_true_are_refused(line):
    with pytest.raises(ValidationError):
        run(100, **line)


def test_every_calculation_can_be_redone_by_hand():
    """Invented bills with every kind of cut: the true way is found, and each shown step follows from the figures shown with it."""
    rng = random.Random(81)
    orders = set()
    for _ in range(400):
        limit = rng.randrange(2000, 6000, 100)
        days = [rng.randint(1, 5), rng.randint(1, 5)]
        rates = [rng.randrange(1500, limit, 100), rng.randrange(limit + 100, 12000, 100)]
        nursing = rng.choice([0, 300]) * sum(days)
        bill = [("General ward", days[0] * rates[0]), ("Single room", days[1] * rates[1]), ("Nursing charges", nursing),
                ("Surgeon fee", rng.randint(20000, 90000)), ("Ambulance", rng.randint(2500, 6000)), ("Medicines", rng.randint(500, 30000))]
        total = sum(a for _, a in bill)
        policy = {"room_limit_per_day": limit, "room_days": sum(days)}
        for key, value in (("deductible", 5000), ("claim_limit", total // 2), ("co_payment_percent", 10)):
            if rng.random() < 0.6:
                policy[key] = value
        item_limit = rng.choice([None, 2000])
        method = rng.choice(["room_only", "related_charges"])

        def per_day(rate):
            return max(rate + nursing / sum(days) - limit, 0)

        room_cut = days[0] * per_day(rates[0]) + days[1] * per_day(rates[1])
        room = bill[0][1] + bill[1][1] + nursing
        left = total - room_cut - (bill[4][1] - item_limit if item_limit else 0) - (bill[3][1] * room_cut / room if method == "related_charges" else 0)
        order = rng.choice(list(permutations([k for k in ("deductible", "claim_limit", "co_payment_percent") if k in policy])))
        for key in order:
            left = {"deductible": left - 5000, "claim_limit": min(left, total // 2), "co_payment_percent": left * 0.9}[key]
        cut = round(total - left)
        r = run(cut, bill=bill, limits={"Ambulance": item_limit}, days={"General ward": days[0], "Single room": days[1]}, **policy)
        assert by_method(r, method).fit == "exact"
        orders.add(order)
        for c in r.calculations:
            rest = total
            for step in c.steps:
                if step.rule == "item_limit":
                    expected = step.base - 2000
                elif step.rule == "room_limit":
                    expected = step.base + (step.whole_stay or 0) * step.days / sum(days) - limit * step.days
                elif step.rule == "same_share":
                    expected = step.base * step.room_cut / step.room_charge
                    assert step.room_cut == pytest.approx(sum(s.amount for s in c.steps if s.rule == "room_limit"), abs=0.02)
                elif step.rule == "not_covered":
                    expected = c.item_sets[0].total
                else:
                    assert step.base == pytest.approx(rest, abs=0.03)
                    expected = {"deductible": 5000, "claim_limit": step.base - total // 2, "co_payment": step.base * 0.1}[step.rule]
                assert step.amount == pytest.approx(expected, abs=0.03)
                rest -= step.amount
            assert c.total == pytest.approx(total - rest, abs=0.03) and c.total <= total
            assert (c.fit == "exact") == (abs(cut - c.total) <= 1)
    assert len(orders) > 10, "different orders were tried"
