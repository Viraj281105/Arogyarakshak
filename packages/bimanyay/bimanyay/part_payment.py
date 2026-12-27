"""
A part payment worked out forward from what the person's own policy says (I8, ADR-061 and ADR-062).

The person gives the limits they read in the policy. Nothing is guessed: a rule the person did not give is not used. Each
calculation starts at the bill, shows every step with its figures, and is compared with the amount the insurer cut. It never
says which way the insurer used, or that it was right or wrong.

Policies differ on which charges a room limit also lowers, and no rule in force settles it (`data/legal_sources/README.md`).
So all three usual ways are worked out. A deductible, a limit on the claim and a co-payment come after the cuts on lines, in that
order; policies differ here too, so another order is shown when only that one fits. What a calculation leaves over is looked for
among the other lines of the bill (one line, two lines, or all possible consumables together), in the usual order only.
"""

import math
import re
from itertools import combinations, permutations
from typing import Any, Dict, List, Literal, NamedTuple, Optional, Sequence, Tuple

from pydantic import BaseModel, Field, model_validator

from kadi.bill_words import read_in_english
from kadi.line_categories import LineCategory, categorise_line

TOLERANCE_PAISE = 50
CALCULATION_TOLERANCE = 1.0  # rupees: insurers round, and not all in the same way
MAX_REPORTED = 5
MAX_CHECKED = 200  # more candidate sets than this point nowhere, and working each one out would be slow
ROUND_PERCENTAGES = (5, 10, 15, 20, 25, 30)
LOWEST_BILL_FOR_A_PERCENTAGE = 1000  # on a tiny bill a rupee either way makes almost any percentage fit
ROUND_SUM = 5000  # deductibles are usually a multiple of this
DAYS_TOLERANCE = 0.005

ChargeGroup = Literal["room", "related", "medicines", "other"]
RoomMethod = Literal["room_only", "related_charges", "everything_but_medicines"]
Rule = Literal["not_covered", "item_limit", "room_limit", "same_share", "deductible", "claim_limit", "co_payment"]

_GROUPS: Dict[LineCategory, ChargeGroup] = {
    LineCategory.ROOM: "room", LineCategory.DOCTOR: "related", LineCategory.TREATMENT: "related", LineCategory.MEDICINES: "medicines",
}
# Sorted with the room on a bill, but not what a room limit is about: intensive care has its own limit in most policies.
_NOT_THE_ROOM = re.compile(r"\b(?:[a-z]?ic{1,2}u|ccu|hdu|intensive care|laundry|attendants?)\b", re.IGNORECASE)
_SAYS_DAYS = re.compile(r"\b(\d{1,3})\s*(?:days?|nights?)\b", re.IGNORECASE)


class MatchedSet(BaseModel):
    line_indexes: List[int]
    descriptions: List[str]
    total: float


class PolicyCuts(BaseModel):
    """What the person reads in their policy. None means not given, and is never filled in."""

    room_limit_per_day: Optional[float] = Field(None, ge=1, le=100_000_000, allow_inf_nan=False)
    room_days: Optional[float] = Field(None, ge=0.01, le=366, allow_inf_nan=False)
    co_payment_percent: Optional[float] = Field(None, ge=0, le=99.99, allow_inf_nan=False, description="0 means the policy has none.")
    deductible: Optional[float] = Field(None, ge=0, le=100_000_000, allow_inf_nan=False, description="0 means the policy has none.")
    claim_limit: Optional[float] = Field(None, ge=1, le=1_000_000_000, allow_inf_nan=False, description="The most the policy pays for this claim.")

    @model_validator(mode="after")
    def _limit_needs_days(self) -> "PolicyCuts":
        if self.room_limit_per_day is not None and self.room_days is None:
            raise ValueError("Give the number of days for the room limit.")
        return self


class ChargeLine(NamedTuple):
    description: str
    amount: float
    group: ChargeGroup
    limit: Optional[float] = None  # the most the policy pays for this item; not used on a room line
    days: Optional[float] = None  # how long this charge was for; only for a room line


class Step(BaseModel):
    """One cut, with every figure needed to redo it. not_covered: the items. item_limit: base minus that line's limit.
    room_limit: base, plus whole_stay x days / room_days, minus the limit x days. same_share: base x room_cut / room_charge.
    deductible: that sum, or base if smaller. claim_limit: base minus the limit. co_payment: that percentage of base."""

    rule: Rule
    base: float = Field(..., description="The amount this rule is applied to.")
    amount: float = Field(..., description="The amount it takes off.")
    line_index: Optional[int] = Field(None, description="The line an item limit is for, or the room when there were several.")
    days: Optional[float] = Field(None, description="The days this room limit counts.")
    whole_stay: Optional[float] = Field(None, description="Room charges for the whole stay, spread over the rooms by days.")
    room_cut: Optional[float] = None
    room_charge: Optional[float] = None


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


def days_of(description: str) -> Optional[float]:
    """The days a room line gives in its own words: "Ward 3 days"."""
    found = _SAYS_DAYS.search(read_in_english(description).text)
    return float(found.group(1)) if found and 0 < int(found.group(1)) <= 366 else None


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
    def __init__(self, lines: Sequence[ChargeLine], policy: PolicyCuts) -> None:
        self.policy = policy
        self.total = sum(line.amount for line in lines)
        self.room = sum(line.amount for line in lines if line.group == "room")
        # A line with its own limit is held to that, and is not lowered a second time by the room share.
        own = [i for i, line in enumerate(lines) if line.limit is not None and line.group != "room"]
        self.free = {g: sum(a.amount for i, a in enumerate(lines) if a.group == g and i not in set(own)) for g in ("related", "other")}
        self.item_steps: List[Dict[str, Any]] = [
            {"rule": "item_limit", "base": lines[i].amount, "amount": lines[i].amount - (lines[i].limit or 0), "line_index": i}
            for i in own if lines[i].amount - (lines[i].limit or 0) >= 0.005
        ]
        self.days_found: Optional[float] = None
        self.room_steps = self._room_steps(lines) if policy.room_limit_per_day is not None else []
        self.room_cut = sum(step["amount"] for step in self.room_steps)
        given = {"deductible": policy.deductible, "claim_limit": policy.claim_limit, "co_payment": policy.co_payment_percent}
        self.claim_rules: Tuple[str, ...] = tuple(rule for rule, value in given.items() if value)

    def _room_steps(self, lines: Sequence[ChargeLine]) -> List[Dict[str, Any]]:
        """One cut for each room above the limit. Rooms are kept apart only when their days add up to the whole stay."""
        limit, stay = self.policy.room_limit_per_day or 0.0, self.policy.room_days or 0.0
        parts = [(i, a.amount, a.days) for i, a in enumerate(lines) if a.group == "room" and a.days is not None and a.days < stay - DAYS_TOLERANCE]
        found = sum(days for _, _, days in parts)
        apart = bool(parts) and abs(found - stay) <= DAYS_TOLERANCE
        if parts and not apart:
            self.days_found = found
        whole = self.room - sum(amount for _, amount, _ in parts) if apart else 0.0
        rooms = parts if apart else [(None, self.room, stay)]
        steps = [
            {"rule": "room_limit", "base": amount, "amount": amount + whole * days / stay - limit * days, "line_index": i, "days": days, "whole_stay": whole or None}
            for i, amount, days in rooms
        ]
        return [step for step in steps if step["amount"] >= 0.01]

    def methods(self) -> List[Optional[RoomMethod]]:
        if not self.room_steps:
            return [None] if self.claim_rules or self.item_steps else []
        found: List[Optional[RoomMethod]] = ["room_only"]
        if self.free["related"]:
            found.append("related_charges")
        if self.free["other"]:
            found.append("everything_but_medicines")
        return found

    def orders(self) -> List[Tuple[str, ...]]:
        """The usual order first. Neither wording read for the prototype gives one full order."""
        return list(permutations(self.claim_rules))

    def _line_steps(self, method: Optional[RoomMethod], not_covered: float) -> List[Dict[str, Any]]:
        found: List[Dict[str, Any]] = [{"rule": "not_covered", "base": not_covered, "amount": not_covered}, *self.item_steps]
        if method:
            base = {"room_only": 0.0, "related_charges": self.free["related"]}.get(method, self.free["related"] + self.free["other"] - not_covered)
            share = {"room_cut": _paise(self.room_cut), "room_charge": _paise(self.room)}
            found += [*self.room_steps, {"rule": "same_share", "base": base, "amount": base * self.room_cut / self.room, **share}]
        return found

    def steps(self, method: Optional[RoomMethod], order: Sequence[str], not_covered: float = 0.0) -> List[Step]:
        found = self._line_steps(method, not_covered)
        left = self.total - sum(step["amount"] for step in found)
        for rule in order:
            if rule == "deductible":
                amount = min(self.policy.deductible or 0.0, left)
            elif rule == "claim_limit":
                amount = max(left - (self.policy.claim_limit or 0.0), 0.0)
            else:
                amount = left * (self.policy.co_payment_percent or 0.0) / 100
            found.append({"rule": rule, "base": left, "amount": amount})
            left -= amount
        return [Step(**{**step, "base": _paise(step["base"]), "amount": _paise(step["amount"])}) for step in found if step["amount"] >= 0.005]

    def missing_items(self, method: Optional[RoomMethod], cut: float) -> Tuple[float, float]:
        """How much of the other lines must be left out to reach the cut, and how exact that is. Undoes the usual order from its end."""
        paid, kept = self.total - cut, 1.0
        for rule in reversed(self.claim_rules):
            if rule == "co_payment":
                kept = 1 - (self.policy.co_payment_percent or 0.0) / 100
                paid /= kept
            elif rule == "deductible":
                paid += self.policy.deductible or 0.0
        share = 1 - self.room_cut / self.room if method == "everything_but_medicines" else 1.0
        admissible = self.total - sum(step["amount"] for step in self._line_steps(method, 0.0))
        return (admissible - paid) / share, CALCULATION_TOLERANCE / (kept * share)


def _calculation(method: Optional[RoomMethod], steps: List[Step], cut: float, sets: Sequence[MatchedSet] = (), count: int = 0) -> Calculation:
    total = round(sum(step.amount for step in steps), 2)
    difference = round(cut - total, 2)
    fit = "exact" if abs(difference) <= CALCULATION_TOLERANCE else "less" if difference > 0 else "more"
    return Calculation(room_method=method, steps=steps, total=total, difference=difference, fit=fit, item_sets=list(sets), item_set_count=count)


RoomCheck = Literal["not_asked", "no_room_line", "within_limit", "above_limit"]


def room_check(lines: Sequence[ChargeLine], policy: PolicyCuts) -> Tuple[RoomCheck, Optional[float]]:
    """Whether the room limit applies, and the days found on the room lines when they do not add up to the stay."""
    if policy.room_limit_per_day is None:
        return "not_asked", None
    bill = _Bill(lines, policy)
    return "no_room_line" if not bill.room else "above_limit" if bill.room_steps else "within_limit", bill.days_found


def whole_percent(cut: float, bill_total: float) -> Optional[int]:
    """The round percentage of the bill that was cut, if it is one. A question to ask, not a finding."""
    if bill_total < LOWEST_BILL_FOR_A_PERCENTAGE:
        return None
    return next((p for p in ROUND_PERCENTAGES if abs(cut - bill_total * p / 100) <= CALCULATION_TOLERANCE), None)


def round_sum(cut: float) -> Optional[float]:
    """The cut itself when it is a round sum, as most deductibles are. A question to ask, not a finding."""
    return cut if cut % ROUND_SUM == 0 else None


def calculations(cut: float, lines: Sequence[ChargeLine], consumables: Sequence[int], policy: PolicyCuts) -> List[Calculation]:
    """One calculation for each way the given policy facts can be applied, best fit first."""
    bill = _Bill(lines, policy)
    other = [i for i, line in enumerate(lines) if line.group == "other" and line.amount > 0 and line.limit is None]
    paise = [round(lines[i].amount * 100) for i in other]
    marked = tuple(i for i in consumables if i in set(other))
    usual, *others = bill.orders()

    def with_items(method: Optional[RoomMethod], plain: Calculation) -> Calculation:
        wanted, slack = bill.missing_items(method, cut)
        candidates = [tuple(other[i] for i in found) for found in find_sets(paise, round(wanted * 100), 2, round(slack * 100))]
        if len(marked) > 2 and abs(sum(lines[i].amount for i in marked) - wanted) <= slack:
            candidates.insert(0, marked)
        if len(candidates) > MAX_CHECKED:
            return plain.model_copy(update={"item_set_count": len(candidates)})
        # Worked out again from the start, so that what is shown is what was checked.
        fitting = [c for c in candidates if _calculation(method, bill.steps(method, usual, sum(lines[i].amount for i in c)), cut).fit == "exact"]
        if not fitting or len(fitting) > MAX_REPORTED:
            return plain.model_copy(update={"item_set_count": len(fitting)})
        sets = [
            MatchedSet(line_indexes=list(c), descriptions=[lines[i].description for i in c], total=round(sum(lines[i].amount for i in c), 2))
            for c in fitting
        ]
        return _calculation(method, bill.steps(method, usual, sets[0].total), cut, sets, len(sets))

    def best(method: Optional[RoomMethod]) -> Optional[Calculation]:
        plain = _calculation(method, bill.steps(method, usual), cut)
        if not plain.steps:
            return None  # the limits given cut nothing on this bill
        if plain.fit == "exact":
            return plain
        for order in others:
            tried = _calculation(method, bill.steps(method, order), cut)
            if tried.fit == "exact":
                return tried
        return with_items(method, plain) if plain.fit == "less" else plain

    found = [c for c in map(best, bill.methods()) if c is not None]
    return sorted(found, key=lambda c: (c.fit != "exact", bool(c.item_sets), c.fit == "more", abs(c.difference)))
