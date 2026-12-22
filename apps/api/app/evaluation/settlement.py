"""
Settlement explainer test (B3 prototype). The plan and its pass limits were fixed before the solver was written:
docs/evaluation/settlement-explainer.md.

INVENTED bills, policies and cuts. The generator does its own arithmetic, item by item, and never calls the solver, so a
mistake in one shows up as a miss. It also makes cuts the solver has no rule for.
"""

import math
import random
from statistics import median
from typing import Any, Dict, List, Optional, Tuple

from bimanyay.settlement import SettlementInput, explain_settlement

BILLS_PER_CELL = 400
LINE_COUNTS = (15, 30, 45)
WRONG_CATEGORY_RATE = 0.10
CATEGORIES = ("associated", "diagnostic", "medicine", "implant", "consumable", "non_medical", "other")
# share of the lines, middle price in rupees, spread
_LINES = {
    "associated": (0.16, 9000, 0.9), "diagnostic": (0.24, 1200, 0.8), "medicine": (0.26, 900, 1.1),
    "consumable": (0.14, 450, 0.9), "non_medical": (0.14, 350, 0.8), "implant": (0.03, 22000, 0.7), "other": (0.03, 800, 0.8),
}
UNKNOWN_CUTS = ("tariff", "one_item_reduced", "icu_limit", "deductible", "uneven_percentage")


def _price(rng: random.Random, middle: float, spread: float) -> float:
    value = min(max(middle * math.exp(rng.gauss(0, spread)), 20), 250_000)
    kind = rng.random()
    return float(max(50, round(value / 50) * 50)) if kind < 0.55 else float(round(value)) if kind < 0.8 else round(value, 2)


def make_bill(rng: random.Random, lines: int) -> Dict[str, Any]:
    days = rng.randint(2, 9)
    rate = float(rng.choice((3000, 4000, 4500, 5000, 6000, 6500, 7500, 8000, 9000, 10000, 12000, 15000)))
    out = [{"description": "Room rent", "amount": rate * days, "category": "room"}]
    if rng.random() < 0.3:
        out.append({"description": "ICU", "amount": rate * 2 * rng.randint(1, 3), "category": "icu"})
    out.append({"description": "Surgeon fee", "amount": _price(rng, 35000, 0.6), "category": "associated"})
    names, weights = zip(*((c, v[0]) for c, v in _LINES.items()))
    while len(out) < lines:
        category = rng.choices(names, weights)[0]
        out.append({"description": f"{category} {len(out)}", "amount": _price(rng, *_LINES[category][1:]), "category": category})
    return {"lines": out, "days": days, "rate": rate}


def _settle(bill: Dict[str, Any], rules: Dict[str, Any]) -> float:
    """What this invented insurer pays: line by line, then the claim limit, then the co-payment."""
    payable = []
    for i, line in enumerate(bill["lines"]):
        amount = line["amount"]
        if i in rules.get("excluded", ()):
            amount = 0.0
        elif "room" in rules:
            limit, method = rules["room"]
            category = line["category"]
            if category == "room":
                amount = min(amount, limit * bill["days"])
            elif (method == "related_charges" and category == "associated") or (method == "everything_but_medicines" and category != "medicine"):
                amount = amount * limit / bill["rate"]
        payable.append(amount)
    total = sum(payable)
    if "claim_limit" in rules:
        total = min(total, rules["claim_limit"])
    return total * (100 - rules.get("co_payment", 0)) / 100


def make_rules(rng: random.Random, bill: Dict[str, Any]) -> Dict[str, Any]:
    rules: Dict[str, Any] = {}
    if rng.random() < 0.45:
        # One in ten limits is not a multiple of 500, which the solver does not try.
        limit = float(rng.randrange(1000, int(bill["rate"]), 500)) if rng.random() < 0.9 else float(rng.randrange(1010, int(bill["rate"]), 10))
        rules["room"] = (limit, rng.choice(("room_only", "related_charges", "everything_but_medicines")))
    if rng.random() < 0.4:
        rules["co_payment"] = rng.choice((5, 10, 10, 15, 20, 20, 30))
    if rng.random() < 0.6:
        non_medical = [i for i, line in enumerate(bill["lines"]) if line["category"] == "non_medical"]
        doubtful = [i for i, line in enumerate(bill["lines"]) if line["category"] in ("non_medical", "consumable")]
        way = rng.random()
        chosen = non_medical if way < 0.5 else doubtful if way < 0.7 else [i for i in doubtful if rng.random() < 0.5]
        if chosen:
            rules["excluded"] = tuple(chosen)
    if rng.random() < 0.15:
        rules["claim_limit"] = float(max(25_000, round(sum(line["amount"] for line in bill["lines"]) * rng.uniform(0.3, 0.9) / 5000) * 5000))
    return rules


_NAMES = {"room": "room_limit", "co_payment": "co_payment", "excluded": "items_not_covered", "claim_limit": "claim_limit"}


def rules_that_mattered(bill: Dict[str, Any], rules: Dict[str, Any]) -> frozenset:
    """Rules whose removal would change the payment by more than a rupee."""
    paid = _settle(bill, rules)
    return frozenset(_NAMES[r] for r in rules if abs(_settle(bill, {k: v for k, v in rules.items() if k != r}) - paid) > 1.0)


def _unknown_cut(rng: random.Random, bill: Dict[str, Any], kind: str) -> Optional[float]:
    total = sum(line["amount"] for line in bill["lines"])
    if kind == "tariff":  # agreed lower prices on many lines
        return sum(line["amount"] * (rng.uniform(0.7, 0.98) if rng.random() < 0.5 else 1.0) for line in bill["lines"])
    if kind == "one_item_reduced":  # "reasonable and customary"
        line = max((x for x in bill["lines"] if x["category"] != "room"), key=lambda x: x["amount"])
        return total - line["amount"] * rng.uniform(0.15, 0.6)
    if kind == "icu_limit":
        icu = [x["amount"] for x in bill["lines"] if x["category"] == "icu"]
        return total - icu[0] * rng.uniform(0.2, 0.7) if icu else None
    if kind == "deductible":
        return total - rng.choice((10_000, 15_000, 20_000, 25_000)) if total > 60_000 else None
    return total * (100 - rng.uniform(3, 35)) / 100


def make_case(rng: random.Random, lines: int, known_rules: bool) -> Dict[str, Any]:
    while True:
        bill = make_bill(rng, lines)
        total = sum(line["amount"] for line in bill["lines"])
        if known_rules:
            rules = make_rules(rng, bill)
            truth = rules_that_mattered(bill, rules)
            if not truth:
                continue
            paid: Optional[float] = _settle(bill, rules)
        else:
            rules, truth = {}, frozenset()
            kind = rng.choice(UNKNOWN_CUTS)
            paid = _unknown_cut(rng, bill, kind)
            if paid is None:
                continue
            rules = {"unknown": kind}
        paid = float(math.floor(paid) if rng.random() < 0.3 else round(paid))
        if 0 < paid < total - 1:
            return {"bill": bill, "rules": rules, "truth": truth, "paid": paid}


def _ask(case: Dict[str, Any], rng: random.Random, policy_known: bool, wrong_rate: float):
    bill, rules = case["bill"], case["rules"]
    lines = [
        {**line, "category": rng.choice([c for c in CATEGORIES if c != line["category"]])}
        if line["category"] not in ("room", "icu") and rng.random() < wrong_rate else line
        for line in bill["lines"]
    ]
    policy: Dict[str, Any] = {}
    if policy_known:
        policy["co_payment_percent"] = rules.get("co_payment", 0)
        policy.update({"room_limit_per_day": rules["room"][0]} if "room" in rules else {"no_room_limit": True})
    return explain_settlement(SettlementInput(lines=lines, room_days=bill["days"], paid_amount=case["paid"], policy=policy))


def _setting_found(case: Dict[str, Any], result) -> bool:
    """The true combination is listed with the true limit, method and percentage among its shown settings."""
    rules, truth = case["rules"], case["truth"]
    for e in result.explanations:
        if frozenset(c.value for c in e.causes) != truth:
            continue
        for s in e.settings:
            if (("room_limit" not in truth or (s.room_limit_per_day, s.room_method) == rules["room"])
                    and ("co_payment" not in truth or s.co_payment_percent == rules["co_payment"])
                    and ("claim_limit" not in truth or s.claim_limit == rules["claim_limit"])):
                return True
    return False


def evaluate_cell(seed: int, lines: int, policy_known: bool, wrong_rate: float, bills: int = BILLS_PER_CELL) -> Dict[str, Any]:
    rng = random.Random(f"{seed}-{lines}-{policy_known}-{wrong_rate}")
    missing = warned_true = setting = first = with_items = items_certain = misled = 0
    sizes: List[int] = []
    settings: List[int] = []
    for _ in range(bills):
        case = make_case(rng, lines, known_rules=True)
        result = _ask(case, rng, policy_known, wrong_rate)
        listed = [frozenset(c.value for c in e.causes) for e in result.explanations]
        missing += case["truth"] not in listed
        misled += case["truth"] not in listed and result.outcome == "explained"
        first += bool(listed) and listed[0] == case["truth"]
        setting += _setting_found(case, result)
        if "items_not_covered" in case["truth"]:
            with_items += 1
            items_certain += len(result.explanations) == 1 and result.explanations[0].setting_count == 1 and result.explanations[0].item_sets == 1
        warned_true += result.outcome == "could_be_chance"
        if listed:
            sizes.append(len(listed))
            settings.append(sum(e.setting_count for e in result.explanations))
    unwarned: Dict[str, List[int]] = {}
    for _ in range(bills):
        case = make_case(rng, lines, known_rules=False)
        result = _ask(case, rng, policy_known, wrong_rate)
        unwarned.setdefault(case["rules"]["unknown"], []).append(result.outcome == "explained")
    false = [v for values in unwarned.values() for v in values]
    return {
        "lines": lines, "policy_known": policy_known, "wrong_category_rate": wrong_rate, "bills": bills,
        "true_combination_missing": round(missing / bills, 3),
        "missing_without_a_warning": round(misled / bills, 3),
        "median_combinations_listed": median(sizes) if sizes else None,
        "median_settings_that_fit": median(settings) if settings else None,
        "true_combination_first": round(first / bills, 3),
        "true_setting_shown": round(setting / bills, 3),
        "items_certain_when_items_were_cut": round(items_certain / with_items, 3) if with_items else None,
        "known_rule_but_warned": round(warned_true / bills, 3),
        "unknown_rule_explained_without_warning": round(sum(false) / len(false), 3),
        "by_unknown_rule": {k: round(sum(v) / len(v), 3) for k, v in sorted(unwarned.items())},
    }


def cells() -> List[Tuple[int, bool, float]]:
    return [(n, known, wrong) for wrong in (0.0, WRONG_CATEGORY_RATE) for known in (False, True) for n in LINE_COUNTS]
