"""I8: a part payment worked out from the policy facts the person gives (ADR-061). Expected amounts were worked out by hand."""

import random

import pytest
from pydantic import ValidationError

from bimanyay.deductions import DeductionMatchInput, match_deduction
from bimanyay.part_payment import group_of

# Room 5 days at 8,000 = 40,000. Doctors and theatre 60,000. Tests 7,310. Medicines 12,480. Fees 1,910. Gloves 3,150.
# Bill total 1,24,850.
BILL = [
    ("Room rent", 40000), ("Surgeon fee", 45000), ("Operation theatre", 15000), ("Blood tests", 7310), ("Medicines", 12480),
    ("Registration", 1270), ("Documentation charges", 640), ("Gloves", 3150),
]


def run(deducted, bill=BILL, groups=None, **policy):
    lines = [{"description": d, "amount": a, "group": (groups or {}).get(d)} for d, a in bill]
    return match_deduction(DeductionMatchInput(deducted_amount=deducted, lines=lines, policy=policy or None))


def by_method(result, method):
    return next(c for c in result.calculations if c.room_method == method)


def rules(calculation):
    return [(s.rule, s.base, s.amount) for s in calculation.steps]


def test_a_co_payment_is_a_percentage_of_the_bill():
    r = run(12485, co_payment_percent=10)
    assert [rules(c) for c in r.calculations] == [[("co_payment", 124850, 12485)]]
    assert r.calculations[0].fit == "exact" and r.calculations[0].total == 12485 and r.calculations[0].difference == 0


def test_a_room_limit_is_worked_out_in_each_way_policies_use():
    # Limit 5,000 x 5 = 25,000 of 40,000: 15,000 cut, which is 3/8. Related 60,000 x 3/8 = 22,500.
    # All but medicines: 60,000 + 12,370 = 72,370 x 3/8 = 27,138.75.
    r = run(37500, room_limit_per_day=5000, room_days=5)
    assert {c.room_method for c in r.calculations} == {"room_only", "related_charges", "everything_but_medicines"}
    assert rules(by_method(r, "related_charges")) == [("room_limit", 40000, 15000), ("same_share", 60000, 22500)]
    assert rules(by_method(r, "room_only")) == [("room_limit", 40000, 15000)]
    assert rules(by_method(r, "everything_but_medicines")) == [("room_limit", 40000, 15000), ("same_share", 72370, 27138.75)]
    assert r.calculations[0].room_method == "related_charges" and r.calculations[0].fit == "exact", "the one that fits comes first"
    assert by_method(r, "everything_but_medicines").fit == "more" and by_method(r, "everything_but_medicines").difference == -4638.75


def test_the_co_payment_comes_last_on_what_is_left():
    # 124,850 - 37,500 = 87,350; 10% = 8,735; together 46,235
    c = by_method(run(46235, room_limit_per_day=5000, room_days=5, co_payment_percent=10), "related_charges")
    assert rules(c)[-1] == ("co_payment", 87350, 8735) and c.total == 46235 and c.fit == "exact"


def test_what_a_calculation_leaves_over_is_looked_for_among_the_other_items():
    # 37,500 for the room and 1,910 for the two fees
    c = by_method(run(39410, room_limit_per_day=5000, room_days=5), "related_charges")
    assert c.fit == "exact" and rules(c)[0] == ("not_covered", 1910, 1910)
    assert [sorted(s.descriptions) for s in c.item_sets] == [["Documentation charges", "Registration"]]


def test_items_not_covered_are_taken_out_before_the_other_cuts():
    # Fees 1,910 out; room 15,000; (72,370 - 1,910) x 3/8 = 26,422.50; left 81,517.50; 10% = 8,151.75; together 51,484.25
    c = by_method(run(51484.25, room_limit_per_day=5000, room_days=5, co_payment_percent=10), "everything_but_medicines")
    assert c.fit == "exact" and rules(c) == [
        ("not_covered", 1910, 1910), ("room_limit", 40000, 15000), ("same_share", 70460, 26422.5), ("co_payment", 81517.5, 8151.75),
    ]


def test_all_the_consumables_together_are_tried_too():
    bill = BILL[:5] + [("Gloves", 311), ("Mask", 523), ("Cotton", 787), ("Syringe", 1291)]
    # 122,702 - 2,912 = 119,790; 10% = 11,979; together 14,891
    c = run(14891, bill=bill, co_payment_percent=10).calculations[0]
    assert c.fit == "exact" and len(c.item_sets[0].line_indexes) == 4


def test_a_rest_that_nothing_explains_is_said_and_not_forced():
    c = by_method(run(40000, room_limit_per_day=5000, room_days=5), "related_charges")
    assert c.fit == "less" and c.difference == 2500 and c.item_sets == []


def test_too_many_possible_items_are_counted_not_listed():
    bill = BILL[:5] + [(f"Item {i}", 100) for i in range(10)]
    c = by_method(run(37600, bill=bill, room_limit_per_day=5000, room_days=5), "related_charges")
    assert c.item_set_count == 10 and c.item_sets == [] and c.fit == "less"


def test_a_room_within_the_limit_gives_no_cut():
    r = run(5000, room_limit_per_day=8000, room_days=5)
    assert r.room_check == "within_limit" and r.calculations == []


def test_a_bill_without_a_room_charge_says_so():
    r = run(5000, bill=BILL[1:], room_limit_per_day=5000, room_days=5)
    assert r.room_check == "no_room_line" and r.calculations == []


def test_the_persons_own_grouping_wins():
    # The surgeon is not reduced: 15,000 + 15,000 x 3/8 = 20,625
    r = run(20625, room_limit_per_day=5000, room_days=5, groups={"Surgeon fee": "other"})
    assert by_method(r, "related_charges").fit == "exact" and r.groups[1] == "other"


@pytest.mark.parametrize("name,kind,group", [
    ("Room rent 3 days", None, "room"), ("Nursing charges", None, "room"), ("ICU charges", None, "other"), ("Laundry", None, "other"),
    ("Surgeon fee", None, "related"), ("Dr visit", None, "related"), ("Tab Dolo 650", None, "medicines"), ("MRI brain", None, "other"),
    ("Stent", None, "other"), ("something odd", None, "other"), ("something odd", "treatment", "related"), ("I.C.U. bed", "room", "other"),
    ("आईसीयू शुल्क", None, "other"), ("आयसीयू बेड", "room", "other"), ("कमरा किराया", None, "room"),
])
def test_each_line_gets_a_group_from_its_kind(name, kind, group):
    assert group_of(name, kind) == group


def test_without_policy_facts_only_a_round_percentage_is_pointed_out():
    r = run(12485)
    assert r.calculations == [] and r.whole_percent == 10 and r.room_check == "not_asked"
    assert run(12490).whole_percent is None
    assert run(12485, co_payment_percent=20).whole_percent is None, "their policy says something else"


def test_a_room_limit_needs_the_days():
    with pytest.raises(ValidationError):
        run(100, room_limit_per_day=5000)


@pytest.mark.parametrize("bad", [{"room_limit_per_day": 0, "room_days": 1}, {"room_limit_per_day": 1e-300, "room_days": 1}, {"room_limit_per_day": 5, "room_days": 1e-300},
                                 {"room_limit_per_day": 5, "room_days": 0},
                                 {"co_payment_percent": 100}, {"co_payment_percent": -1}, {"co_payment_percent": float("nan")}])
def test_policy_facts_that_cannot_be_true_are_refused(bad):
    with pytest.raises(ValidationError):
        run(100, **bad)


def test_half_a_paisa_is_rounded_up_as_people_do():
    # 82,311.25 at 10% is 8,231.125
    r = run(8231, bill=[("Medicines", 82311.25)], co_payment_percent=10)
    assert r.calculations[0].steps[0].amount == 8231.13


def test_the_smallest_facts_allowed_do_not_break_the_arithmetic():
    r = run(124000, room_limit_per_day=1, room_days=0.01, co_payment_percent=99.99)
    assert r.calculations and all(c.total <= r.bill_total for c in r.calculations)


def test_every_calculation_can_be_redone_by_hand():
    """Redo each step from the shown figures only, on invented bills, and check that the true way of cutting is always found."""
    rng = random.Random(8)
    for _ in range(300):
        days, rate = rng.randint(1, 9), rng.randrange(2000, 12000, 100)
        bill = [("Room rent", days * rate), ("Surgeon fee", rng.randint(5000, 90000)), ("Medicines", rng.randint(500, 30000)),
                ("MRI brain", rng.randint(500, 9000)), ("Registration", rng.randint(100, 2000))]
        limit, percent = rng.randrange(1000, rate, 100), rng.choice([0, 5, 10, 12.5, 20])
        method = rng.choice(["room_only", "related_charges", "everything_but_medicines"])
        out = rng.choice([0, bill[4][1]])
        room_cut = days * (rate - limit)
        base = {"room_only": 0, "related_charges": bill[1][1]}.get(method, bill[1][1] + bill[3][1] + bill[4][1] - out)
        cut = out + room_cut + base * (rate - limit) / rate
        cut += (sum(a for _, a in bill) - cut) * percent / 100
        r = run(round(cut), bill=bill, room_limit_per_day=limit, room_days=days, co_payment_percent=percent)
        assert by_method(r, method).fit == "exact"
        for c in r.calculations:
            left, room = sum(a for _, a in bill), None
            for step in c.steps:
                if step.rule == "not_covered":
                    expected = c.item_sets[0].total
                elif step.rule == "room_limit":
                    expected, room = step.base - limit * days, step
                elif step.rule == "same_share":
                    expected = step.base * room.amount / room.base
                else:
                    assert step.base == pytest.approx(left, abs=0.02)
                    expected = step.base * percent / 100
                assert step.amount == pytest.approx(expected, abs=0.02)
                left -= step.amount
            assert c.total == pytest.approx(sum(s.amount for s in c.steps), abs=0.02)
            assert c.difference == pytest.approx(round(cut) - c.total, abs=0.02)
            assert (c.fit == "exact") == (abs(c.difference) <= 1)


def test_it_never_says_the_insurer_was_right_or_wrong():
    text = run(39410, room_limit_per_day=5000, room_days=5, co_payment_percent=10).model_dump_json().lower()
    for word in ("wrong", "illegal", "violat", "must pay", "correct"):
        assert word not in text


def test_the_longest_bill_of_equal_prices_is_still_quick():
    import time

    bill = [("Room rent", 40000)] + [("MRI brain", 100) for i in range(499)]
    started = time.perf_counter()
    r = run(15200, bill=bill, room_limit_per_day=5000, room_days=5)
    assert by_method(r, "room_only").item_set_count > 100000 and by_method(r, "room_only").item_sets == []
    assert time.perf_counter() - started < 2
