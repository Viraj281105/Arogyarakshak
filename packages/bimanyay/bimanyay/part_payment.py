"""
A part payment worked out forward from what the person's own policy says (I8, ADR-061).

The person gives the room limit, the days and the co-payment they read in the policy. Nothing is guessed: a rule the person
did not give is not used. Each calculation starts at the bill, shows every step with its figures, and is compared with the
amount the insurer cut. It never says which way the insurer used, or that it was right or wrong.

Policies differ on which charges a room limit also lowers, and no rule in force settles it (`data/legal_sources/README.md`).
So all three usual ways are worked out. The co-payment is last, on what is left. What a calculation leaves over is looked for
among the other lines of the bill (one line, two lines, or all possible consumables together).
"""

import math
import re
from itertools import combinations
from typing import Dict, List, Literal, Optional, Sequence, Tuple

from pydantic import BaseModel, Field, model_validator

from kadi.bill_words import read_in_english
from kadi.line_categories import LineCategory, categorise_line

TOLERANCE_PAISE = 50
CALCULATION_TOLERANCE = 1.0  # rupees: insurers round, and not all in the same way
MAX_REPORTED = 5
MAX_CHECKED = 200  # more candidate sets than this point nowhere, and working each one out would be slow
ROUND_PERCENTAGES = (5, 10, 15, 20, 25, 30)
LOWEST_BILL_FOR_A_PERCENTAGE = 1000  # on a tiny bill a rupee either way makes almost any percentage fit

ChargeGroup = Literal["room", "related", "medicines", "other"]
RoomMethod = Literal["room_only", "related_charges", "everything_but_medicines"]
Rule = Literal["not_covered", "room_limit", "same_share", "co_payment"]

_GROUPS: Dict[LineCategory, ChargeGroup] = {
    LineCategory.ROOM: "room", LineCategory.DOCTOR: "related", LineCategory.TREATMENT: "related", LineCategory.MEDICINES: "medicines",
}
# Sorted with the room on a bill, but not what a room limit is about: intensive care has its own limit in most policies.
_NOT_THE_ROOM = re.compile(r"\b(?:[a-z]?ic{1,2}u|ccu|hdu|intensive care|laundry|attendants?)\b", re.IGNORECASE)


class MatchedSet(BaseModel):
    line_indexes: List[int]
    descriptions: List[str]
    total: float


class PolicyCuts(BaseModel):
    """What the person reads in their policy. None means not given, and is never filled in."""

    room_limit_per_day: Optional[float] = Field(None, ge=1, le=100_000_000, allow_inf_nan=False)
    room_days: Optional[float] = Field(None, ge=0.01, le=366, allow_inf_nan=False)
    co_payment_percent: Optional[float] = Field(None, ge=0, le=99.99, allow_inf_nan=False, description="0 means the policy has none.")

    @model_validator(mode="after")
    def _limit_needs_days(self) -> "PolicyCuts":
        if self.room_limit_per_day is not None and self.room_days is None:
            raise ValueError("Give the number of days for the room limit.")
        return self


class Step(BaseModel):
    """One cut. not_covered: the items. room_limit: base minus limit x days. same_share: base x the room cut / the room charge.
    co_payment: that percentage of base."""

    rule: Rule
    base: float = Field(..., description="The amount this rule is applied to.")
    amount: float = Field(..., description="The amount it takes off.")


class Calculation(BaseModel):
    room_method: Optional[RoomMethod] = Field(None, description="Which charges the room limit lowers; null when it lowers none.")
    steps: List[Step]
    total: float = Field(..., description="What the steps take off together.")
    difference: float = Field(..., description="The amount the insurer cut, minus total.")
    fit: Literal["exact", "less", "more"] = Field(..., description="exact: within one rupee. less or more: than the insurer cut.")
    item_sets: List[MatchedSet] = Field(default_factory=list, description="Lines that, if not covered, make the calculation fit. The steps use the first.")
    item_set_count: int = 0


def group_of(description: str, kind: Optional[LineCategory] = None) -> ChargeGroup:
    """What a room limit does to this line. ``kind`` is BillNyay's, when the line comes from an audited bill."""
    if _NOT_THE_ROOM.search(read_in_english(description).text.replace(".", "")):
        return "other"
    return _GROUPS.get(LineCategory(kind) if kind else categorise_line(description), "other")


def find_sets(paise: Sequence[int], target: int, depth: int, tolerance: int = TOLERANCE_PAISE, deep: bool = True) -> List[Tuple[int, ...]]:
    """Every set of 1..depth indexes whose sum is within tolerance of the target. Sets of three or more only when ``deep``."""
    found: List[Tuple[int, ...]] = [(i,) for i, p in enumerate(paise) if abs(p - target) <= tolerance]
    if depth >= 2:
        # pairs through a hash on the needed partner value (bucketed to the tolerance)
        buckets: Dict[int, List[int]] = {}
        for j, p in enumerate(paise):
            buckets.setdefault(p // (tolerance + 1), []).append(j)
        for i, p in enumerate(paise):
            key = (target - p) // (tolerance + 1)
            for k in (key - 1, key, key + 1):
                found += [(i, j) for j in buckets.get(k, ()) if j > i and abs(p + paise[j] - target) <= tolerance]
    if deep:
        for size in range(3, depth + 1):
            found += [c for c in combinations(range(len(paise)), size) if abs(sum(paise[i] for i in c) - target) <= tolerance]
    return found


def _paise(amount: float) -> float:
    """To two places, half a paisa up, as a person rounds. The small addition undoes binary fractions just below the half."""
    return math.floor(amount * 100 + 0.5 + 1e-4) / 100


class _Bill:
    def __init__(self, amounts: Sequence[float], groups: Sequence[ChargeGroup], policy: PolicyCuts) -> None:
        self.total = sum(amounts)
        self.of = {g: sum(a for a, own in zip(amounts, groups) if own == g) for g in ("room", "related", "medicines", "other")}
        self.allowed = (policy.room_limit_per_day or 0) * (policy.room_days or 0)
        self.co_payment = policy.co_payment_percent or 0.0
        self.room_cut = max(self.of["room"] - self.allowed, 0.0) if policy.room_limit_per_day is not None else 0.0

    def methods(self) -> List[Optional[RoomMethod]]:
        if self.room_cut < 0.01:
            return [None] if self.co_payment else []
        found: List[Optional[RoomMethod]] = ["room_only"]
        if self.of["related"]:
            found.append("related_charges")
        if self.of["other"]:
            found.append("everything_but_medicines")
        return found

    def steps(self, method: Optional[RoomMethod], not_covered: float = 0.0) -> List[Step]:
        found = [("not_covered", not_covered, not_covered)]
        if method:
            found.append(("room_limit", self.of["room"], self.room_cut))
            base = {"room_only": 0.0, "related_charges": self.of["related"]}.get(method, self.of["related"] + self.of["other"] - not_covered)
            found.append(("same_share", base, base * self.room_cut / self.of["room"]))
        left = self.total - sum(amount for _, _, amount in found)
        found.append(("co_payment", left, left * self.co_payment / 100))
        return [Step(rule=rule, base=_paise(base), amount=_paise(amount)) for rule, base, amount in found if amount >= 0.005]

    def kept_of_other(self, method: Optional[RoomMethod]) -> float:
        """How much of a rupee of the other charges is still paid. Leaving that rupee out cuts exactly this much more."""
        share = self.allowed / self.of["room"] if method == "everything_but_medicines" else 1.0
        return share * (1 - self.co_payment / 100)


def _calculation(method: Optional[RoomMethod], steps: List[Step], cut: float, sets: Sequence[MatchedSet] = (), count: int = 0) -> Calculation:
    total = round(sum(step.amount for step in steps), 2)
    difference = round(cut - total, 2)
    fit = "exact" if abs(difference) <= CALCULATION_TOLERANCE else "less" if difference > 0 else "more"
    return Calculation(room_method=method, steps=steps, total=total, difference=difference, fit=fit, item_sets=list(sets), item_set_count=count)


def room_check(amounts: Sequence[float], groups: Sequence[ChargeGroup], policy: PolicyCuts) -> Literal["not_asked", "no_room_line", "within_limit", "above_limit"]:
    if policy.room_limit_per_day is None:
        return "not_asked"
    bill = _Bill(amounts, groups, policy)
    return "no_room_line" if not bill.of["room"] else "above_limit" if bill.room_cut >= 0.01 else "within_limit"


def whole_percent(cut: float, bill_total: float) -> Optional[int]:
    """The round percentage of the bill that was cut, if it is one. A question to ask, not a finding."""
    if bill_total < LOWEST_BILL_FOR_A_PERCENTAGE:
        return None
    return next((p for p in ROUND_PERCENTAGES if abs(cut - bill_total * p / 100) <= CALCULATION_TOLERANCE), None)


def calculations(
    cut: float, descriptions: Sequence[str], amounts: Sequence[float], groups: Sequence[ChargeGroup], consumables: Sequence[int], policy: PolicyCuts,
) -> List[Calculation]:
    """One calculation for each way the given policy facts can be applied, best fit first."""
    bill = _Bill(amounts, groups, policy)
    other = [i for i, group in enumerate(groups) if group == "other" and amounts[i] > 0]
    paise = [round(amounts[i] * 100) for i in other]
    marked = tuple(i for i in consumables if i in set(other))

    def with_items(method: Optional[RoomMethod], plain: Calculation) -> Calculation:
        kept = bill.kept_of_other(method)
        wanted = plain.difference / kept
        slack = CALCULATION_TOLERANCE / kept
        candidates = [tuple(other[i] for i in found) for found in find_sets(paise, round(wanted * 100), 2, round(slack * 100))]
        if len(marked) > 2 and abs(sum(amounts[i] for i in marked) - wanted) <= slack:
            candidates.insert(0, marked)
        if len(candidates) > MAX_CHECKED:
            return plain.model_copy(update={"item_set_count": len(candidates)})
        # Worked out again from the start, so that what is shown is what was checked.
        fitting = [c for c in candidates if _calculation(method, bill.steps(method, sum(amounts[i] for i in c)), cut).fit == "exact"]
        if not fitting or len(fitting) > MAX_REPORTED:
            return plain.model_copy(update={"item_set_count": len(fitting)})
        sets = [
            MatchedSet(line_indexes=list(c), descriptions=[descriptions[i] for i in c], total=round(sum(amounts[i] for i in c), 2)) for c in fitting
        ]
        return _calculation(method, bill.steps(method, sets[0].total), cut, sets, len(sets))

    found = []
    for method in bill.methods():
        plain = _calculation(method, bill.steps(method), cut)
        found.append(with_items(method, plain) if plain.fit == "less" else plain)
    return sorted(found, key=lambda c: (c.fit != "exact", bool(c.item_sets), c.fit == "more", abs(c.difference)))
