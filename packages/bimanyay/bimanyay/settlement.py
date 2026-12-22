"""
Settlement explainer: which common policy rules give exactly the amount an insurer paid (B3, PROTOTYPE).

Not used by the app and not tested on a real settlement. Rules, sources, gaps and results:
docs/evaluation/settlement-explainer.md.

* Every combination of the known rules is tried. One is kept when its arithmetic gives the paid amount within Rs 1.
* It never says which combination the insurer used, or that the insurer was right or wrong.
* A flexible combination fits many amounts, so its fit says little. Each is weighed by the share of its settings that
  give this amount, and all are compared with a cut from a rule not modelled here. When that is as good an
  explanation, the outcome is ``could_be_chance``.
* The weights below are assumptions, not measured frequencies, so they order the list and are never shown.

Pure arithmetic on what the caller passes in. Nothing is stored or logged.
"""

import math
from bisect import bisect_left, bisect_right
from collections import defaultdict
from enum import Enum
from typing import Dict, FrozenSet, Iterator, List, Literal, NamedTuple, Optional, Tuple

from pydantic import BaseModel, Field, model_validator

TOLERANCE = 1.0  # rupees: settlements are rounded, and not always the same way
MAX_LINES = 200
MAX_CANDIDATE_ITEMS = 16  # every subset of the doubtful items is tried up to this many
CO_PAYMENTS = (5, 10, 15, 20, 25, 30)
CLAIM_LIMIT_STEP = 5000
LOWEST_ROOM_LIMIT = 1000  # 1% of a Rs 1 lakh policy
MAX_SETTINGS_SHOWN = 6
EXTRA_RULE_WEIGHT = 0.5  # each further rule in a combination halves its weight
UNKNOWN_RULE_WEIGHT = 8.0  # chosen on the development seed
CHANCE_THRESHOLD = 0.5
SHOWN_SHARE = 0.95  # the list stops once it holds this share of the weight


class Category(str, Enum):
    ROOM = "room"
    ICU = "icu"
    ASSOCIATED = "associated"  # doctors, theatre, anaesthesia, procedures: IRDAI's "associate medical expenses"
    DIAGNOSTIC = "diagnostic"
    MEDICINE = "medicine"
    IMPLANT = "implant"
    CONSUMABLE = "consumable"
    NON_MEDICAL = "non_medical"
    OTHER = "other"


class Cause(str, Enum):
    ITEMS_NOT_COVERED = "items_not_covered"
    ROOM_LIMIT = "room_limit"
    CLAIM_LIMIT = "claim_limit"
    CO_PAYMENT = "co_payment"


RoomMethod = Literal["room_only", "related_charges", "everything_but_medicines"]


class SettlementLine(BaseModel):
    description: str = Field(..., min_length=1, max_length=200)
    amount: float = Field(..., gt=0, le=100_000_000, allow_inf_nan=False)
    category: Category


class PolicyFacts(BaseModel):
    """What the person can read in their policy. None means not known, never "there is none"."""

    room_limit_per_day: Optional[float] = Field(None, gt=0, allow_inf_nan=False)
    no_room_limit: bool = False
    co_payment_percent: Optional[float] = Field(None, ge=0, lt=100, allow_inf_nan=False, description="0 means no co-payment.")
    claim_limit: Optional[float] = Field(None, gt=0, allow_inf_nan=False, description="The sum insured left, or a limit for this treatment.")

    @model_validator(mode="after")
    def _one_answer_about_the_room(self) -> "PolicyFacts":
        if self.no_room_limit and self.room_limit_per_day is not None:
            raise ValueError("Give a room limit or say there is none, not both.")
        return self


class SettlementInput(BaseModel):
    lines: List[SettlementLine] = Field(..., min_length=1, max_length=MAX_LINES)
    room_days: Optional[float] = Field(None, gt=0, le=366, allow_inf_nan=False)
    paid_amount: float = Field(..., ge=0, allow_inf_nan=False)
    policy: PolicyFacts = Field(default_factory=PolicyFacts)

    @model_validator(mode="after")
    def _amounts_agree(self) -> "SettlementInput":
        if self.paid_amount > sum(line.amount for line in self.lines) + TOLERANCE:
            raise ValueError("The amount paid is more than the bill.")
        if self.room_days is None and any(line.category is Category.ROOM for line in self.lines):
            raise ValueError("Give the number of days for the room charge.")
        return self


class Step(BaseModel):
    label: str
    amount: float


class Setting(BaseModel):
    """One way the same rules give the paid amount."""

    room_limit_per_day: Optional[float] = None
    room_method: Optional[RoomMethod] = None
    co_payment_percent: Optional[float] = None
    claim_limit: Optional[float] = None
    excluded_total: Optional[float] = None
    item_sets: int = Field(0, description="How many different sets of items have a total that fits. The items are known only when this is 1.")


class Explanation(Setting):
    """A combination of rules. The fields of Setting and the steps describe its first setting."""

    causes: List[Cause]
    settings: List[Setting] = Field(..., description="Up to six settings of these rules that fit, this one first.")
    setting_count: int
    example_items: List[str] = Field(default_factory=list, description="One set of items with that total. Others may exist.")
    steps: List[Step] = Field(..., description="From the bill total down to the paid amount, to redo by hand.")
    questions: List[str]


NOTICE = (
    "This is arithmetic on the bill and the amount paid. It lists rules that would give this amount. It does not show which "
    "rule the insurer used, or whether it was right to. Ask the insurer in writing for each deduction and its clause."
)


class SettlementResult(BaseModel):
    outcome: Literal["paid_in_full", "nothing_paid", "explained", "could_be_chance", "no_explanation"]
    explanations: List[Explanation] = Field(default_factory=list)
    less_likely_combinations: int = 0
    next_question: Optional[Cause] = Field(None, description="The policy fact that would narrow the list most.")
    questions: List[str] = Field(default_factory=list)
    bill_total: float
    paid_amount: float
    not_paid: float
    items_searched_as_groups_only: bool = False
    notice: str = NOTICE


class _Room(NamedTuple):
    method: Optional[RoomMethod]
    limit: float
    weight: float


class _Fit(NamedTuple):
    causes: FrozenSet[Cause]
    weight: float
    room: Optional[_Room]
    co_payment: float
    claim_limit: Optional[float]
    items: Tuple[int, ...]
    item_sets: int


class _Subsets:
    """Totals of every subset of a few amounts, for "how many subsets fall in this range, and which is one"."""

    def __init__(self, indexes: List[int], paise: List[int]) -> None:
        totals: Dict[int, List[int]] = {0: [1, 0]}  # total -> [how many subsets, one of them as a bit mask]
        for bit, index in enumerate(indexes):
            grown = {t: list(v) for t, v in totals.items()}
            for total, (count, mask) in totals.items():
                entry = grown.setdefault(total + paise[index], [0, mask | 1 << bit])
                entry[0] += count
            totals = grown
        self._indexes = indexes
        self._keys = sorted(totals)
        self._masks = [totals[k][1] for k in self._keys]
        self._running = [0]
        for key in self._keys:
            self._running.append(self._running[-1] + totals[key][0])
        self.count = self._running[-1]

    def between(self, low: float, high: float) -> Tuple[int, Tuple[int, ...]]:
        start = bisect_left(self._keys, max(low * 100, 1))  # at least one paisa: the empty set is "no items removed"
        end = bisect_right(self._keys, high * 100)
        if end <= start:
            return 0, ()
        mask = self._masks[start]
        items = tuple(i for bit, i in enumerate(self._indexes) if mask >> bit & 1)
        return self._running[end] - self._running[start], items


class _Bill:
    def __init__(self, data: SettlementInput) -> None:
        self.lines, self.paid, self.policy = data.lines, data.paid_amount, data.policy
        self.total = self._sum(set(Category))
        self.room = self._sum({Category.ROOM})
        self.days = data.room_days or 0.0
        self.rate = self.room / self.days if self.room else 0.0
        self.related = self._sum({Category.ASSOCIATED})
        self.not_medicine = self.total - self.room - self._sum({Category.MEDICINE})
        paise = [round(line.amount * 100) for line in self.lines]
        non_medical = tuple(i for i, line in enumerate(self.lines) if line.category is Category.NON_MEDICAL)
        doubtful = tuple(i for i, line in enumerate(self.lines) if line.category in (Category.NON_MEDICAL, Category.CONSUMABLE))
        # The two usual ways to cut items: every non-medical one, or the consumables as well.
        self.item_groups = {g: sum(paise[i] for i in g) / 100 for g in dict.fromkeys((non_medical, doubtful)) if g}
        self.groups_only = len(doubtful) > MAX_CANDIDATE_ITEMS
        self.subsets = _Subsets(list(doubtful), paise) if doubtful and not self.groups_only else None

    def _sum(self, categories: set) -> float:
        return sum(line.amount for line in self.lines if line.category in categories)

    def rooms(self) -> Iterator[Optional[_Room]]:
        """Every room rule the policy allows. None: no room cut."""
        known = self.policy.room_limit_per_day
        if self.policy.no_room_limit or not self.room or (known is not None and known >= self.rate):
            yield None
            return
        if known is None:
            yield None
            step = 500 if self.rate <= 30000 else 1000
            limits = [float(v) for v in range(LOWEST_ROOM_LIMIT, math.ceil(self.rate), step)]
            if not limits:
                return
        else:
            limits = [known]
        methods: List[RoomMethod] = ["room_only"]
        if self.related:
            methods.append("related_charges")
        if self.not_medicine > self.related:
            methods.append("everything_but_medicines")
        for method in methods:
            for limit in limits:
                yield _Room(method, limit, 1 / (len(methods) * len(limits)))

    def co_payments(self) -> List[Tuple[float, float]]:
        known = self.policy.co_payment_percent
        return [(known, 1.0)] if known is not None else [(0.0, 1.0)] + [(float(p), 1 / len(CO_PAYMENTS)) for p in CO_PAYMENTS]

    def room_cut(self, room: Optional[_Room], excluded: float) -> Tuple[float, float]:
        """(cut from the room charge, cut from the other charges) once the excluded items are out."""
        if room is None:
            return 0.0, 0.0
        base = {"room_only": 0.0, "related_charges": self.related}.get(room.method or "", self.not_medicine - excluded)
        return (self.rate - room.limit) * self.days, base * (1 - room.limit / self.rate)


def _fits(bill: _Bill) -> List[_Fit]:
    fits: List[_Fit] = []

    def keep(causes: List[Cause], weight: float, room=None, co_payment=0.0, claim_limit=None, items=(), item_sets=0) -> None:
        weight *= EXTRA_RULE_WEIGHT ** (len(causes) - 1)
        fits.append(_Fit(frozenset(causes), weight, room, co_payment, claim_limit, items, item_sets))

    known_limit = bill.policy.claim_limit
    for co_payment, co_weight in bill.co_payments():
        kept = 1 - co_payment / 100
        co_cause = [Cause.CO_PAYMENT] if co_payment else []
        low, high = (bill.paid - TOLERANCE) / kept, (bill.paid + TOLERANCE) / kept  # admissible amount that would give the payment
        for room in bill.rooms():
            fixed, share = bill.room_cut(room, 0.0)
            admissible = bill.total - fixed - share
            # Each excluded rupee lowers the payment by less than a rupee when the room share is cut from it too.
            per_rupee = room.limit / bill.rate if room and room.method == "everything_but_medicines" else 1.0
            causes = ([Cause.ROOM_LIMIT] if room else []) + co_cause
            weight = co_weight * (room.weight if room else 1.0)
            if known_limit is not None and low > known_limit + TOLERANCE:
                continue  # more than the policy's own limit
            if causes and low <= admissible <= high:
                keep(causes, weight, room, co_payment)
            need_low, need_high = (admissible - high) / per_rupee, (admissible - low) / per_rupee
            ways = len(bill.item_groups) + (1 if bill.subsets else 0)
            count, items = bill.subsets.between(need_low, need_high) if bill.subsets else (0, ())
            groups = [group for group, total in bill.item_groups.items() if need_low <= total <= need_high]
            if groups or count:
                # One fit for all the item sets with this total: a usual way of cutting items weighs more than an odd set.
                share_of_sets = count / bill.subsets.count if bill.subsets else 0.0
                keep([Cause.ITEMS_NOT_COVERED] + causes, weight / ways * (len(groups) + share_of_sets), room, co_payment,
                     items=groups[0] if groups else items, item_sets=max(count, len(groups)))
        # A limit on the claim hides every cut before it, so only the limit and the co-payment can be seen.
        if known_limit is not None:
            limits, limit_weight = [known_limit], 1.0
        else:
            count = max(1, math.ceil(bill.total / CLAIM_LIMIT_STEP) - 1)
            nearest = round(bill.paid / kept / CLAIM_LIMIT_STEP) * CLAIM_LIMIT_STEP
            limits, limit_weight = [float(nearest)], 1 / count
        for limit in limits:
            if low <= limit <= high and 0 < limit < bill.total:
                keep([Cause.CLAIM_LIMIT] + co_cause, co_weight * limit_weight, co_payment=co_payment, claim_limit=limit)
    return fits


def _rupees(value: float) -> str:
    return f"Rs {value:,.2f}".removesuffix(".00")


_ROOM_LABEL = {
    "related_charges": "Same share cut from doctors', theatre and procedure charges",
    "everything_but_medicines": "Same share cut from every other charge except medicines",
}


def _questions(fit: _Fit) -> List[str]:
    out = []
    if Cause.ITEMS_NOT_COVERED in fit.causes:
        out.append("Which bill items did you not cover, and under which clause or list?")
    if fit.room:
        out.append("What daily room limit did you apply, and which charges did you reduce because of it?")
        if fit.room.method == "everything_but_medicines":
            out.append(
                "Did you also reduce tests, consumables, implants or ICU charges because of the room? IRDAI's circular of "
                "11 June 2020 (IRDAI/HLT/REG/CIR/151/06/2020) leaves these out of such a cut. Does it apply to this policy?"
            )
        if fit.room.method != "room_only":
            out.append("Does this hospital charge different rates for the same service in different rooms? The cut depends on that.")
    if Cause.CLAIM_LIMIT in fit.causes:
        out.append(f"Did you apply a limit of {_rupees(fit.claim_limit or 0)} to this claim, and where is it in the policy?")
    if Cause.CO_PAYMENT in fit.causes:
        out.append(f"Did you apply a co-payment of {fit.co_payment:g}%, and where is it in the policy?")
    return out


def _setting(bill: _Bill, fit: _Fit) -> Dict[str, object]:
    return {
        "room_limit_per_day": fit.room.limit if fit.room else None,
        "room_method": fit.room.method if fit.room else None,
        "co_payment_percent": fit.co_payment or None,
        "claim_limit": fit.claim_limit,
        "excluded_total": round(sum(bill.lines[i].amount for i in fit.items), 2) if fit.items else None,
        "item_sets": fit.item_sets,
    }


def _explain(bill: _Bill, fits: List[_Fit]) -> Explanation:
    fits = sorted(fits, key=lambda f: -f.weight)
    fit = fits[0]
    excluded = sum(bill.lines[i].amount for i in fit.items)
    steps = [Step(label="Bill total", amount=round(bill.total, 2))]

    def less(label: str, amount: float) -> None:
        if amount > 0.005:
            steps.append(Step(label=label, amount=-round(amount, 2)))

    left = bill.total
    if fit.claim_limit is not None:
        less(f"Above the claim limit of {_rupees(fit.claim_limit)}", bill.total - fit.claim_limit)
        left = fit.claim_limit
    else:
        less("Items not covered", excluded)
        fixed, share = bill.room_cut(fit.room, excluded)
        if fit.room:
            less(f"Room charge above {_rupees(fit.room.limit)} a day, for {bill.days:g} days", fixed)
            less(_ROOM_LABEL.get(fit.room.method or "", ""), share)
        left -= excluded + fixed + share
    less(f"Co-payment of {fit.co_payment:g}%", left * fit.co_payment / 100)
    return Explanation(
        causes=[c for c in Cause if c in fit.causes],
        **_setting(bill, fit),
        settings=[Setting(**_setting(bill, f)) for f in fits[:MAX_SETTINGS_SHOWN]],
        setting_count=len(fits),
        example_items=[bill.lines[i].description for i in fit.items],
        steps=steps,
        questions=_questions(fit),
    )


def _next_question(fits: List[_Fit]) -> Optional[Cause]:
    """The fact whose answer leaves the least doubt. Facts in the person's own policy come first."""
    answers = {
        Cause.ROOM_LIMIT: lambda f: f.room.limit if f.room else None,
        Cause.CO_PAYMENT: lambda f: f.co_payment,
        Cause.CLAIM_LIMIT: lambda f: f.claim_limit,
        Cause.ITEMS_NOT_COVERED: lambda f: f.items,
    }

    def doubt(answer) -> float:
        by_answer: Dict[object, Dict[FrozenSet[Cause], float]] = defaultdict(lambda: defaultdict(float))
        for f in fits:
            by_answer[answer(f)][f.causes] += f.weight
        return -sum(w * math.log(w / sum(group.values())) for group in by_answer.values() for w in group.values())

    now = doubt(lambda f: None)
    gain = {cause: now - doubt(answer) for cause, answer in answers.items()}
    in_policy = max((c for c in answers if c is not Cause.ITEMS_NOT_COVERED), key=lambda c: gain[c])
    if gain[in_policy] > 0.01 * now > 0:
        return in_policy
    return Cause.ITEMS_NOT_COVERED if gain[Cause.ITEMS_NOT_COVERED] > 0.01 * now > 0 else None


def explain_settlement(data: SettlementInput) -> SettlementResult:
    bill = _Bill(data)
    base = {
        "bill_total": round(bill.total, 2), "paid_amount": bill.paid, "not_paid": round(max(bill.total - bill.paid, 0.0), 2),
        "items_searched_as_groups_only": bill.groups_only,
    }
    if bill.paid >= bill.total - TOLERANCE:
        return SettlementResult(outcome="paid_in_full", **base)
    ask = ["Please list every deduction from this bill, with its amount and the policy clause for each."]
    if bill.paid == 0:
        return SettlementResult(outcome="nothing_paid", questions=ask, **base)
    fits = _fits(bill)
    if not fits:
        return SettlementResult(outcome="no_explanation", questions=ask, **base)

    combinations: Dict[FrozenSet[Cause], List[_Fit]] = defaultdict(list)
    for fit in fits:
        combinations[fit.causes].append(fit)
    ranked = sorted(combinations.values(), key=lambda group: -sum(f.weight for f in group))
    weight = sum(f.weight for f in fits)
    # A cut from a rule not modelled here could be any amount, and small cuts are taken to be more common than large ones.
    unknown_rule = UNKNOWN_RULE_WEIGHT * (2 * TOLERANCE + 1) / max(bill.total - bill.paid, 100.0) / math.log(max(bill.total, 1000.0) / 100)
    shown: List[List[_Fit]] = []
    for group in ranked:
        if shown and sum(f.weight for g in shown for f in g) >= SHOWN_SHARE * weight:
            break
        shown.append(group)
    return SettlementResult(
        outcome="could_be_chance" if unknown_rule > CHANCE_THRESHOLD * (unknown_rule + weight) else "explained",
        explanations=[_explain(bill, group) for group in shown],
        less_likely_combinations=len(ranked) - len(shown),
        next_question=_next_question([f for group in shown for f in group]),
        questions=ask,
        **base,
    )
