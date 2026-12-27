"""
Match an insurer's part-payment deduction to lines of the person's own itemised bill (roadmap 4.4).

Pure arithmetic on numbers the person typed or confirmed: which bill lines, added together, equal the amount
the insurer deducted. It never says the insurer was wrong or right. A match shows where the money may have gone,
so the person can ask the insurer to name the lines; no match is a normal answer (the insurer may have applied a
percentage, a sub-limit or a room-rent proportion that no sum of lines reproduces). When the person gives what their
policy says about its limits, `part_payment` works those out as well (ADR-061, ADR-062).

* amounts are compared in whole paise; a candidate must equal the deduction within TOLERANCE_PAISE;
* sets of one or two lines are searched on any bill (hashed); sets of three or four only on bills of at most
  MAX_LINES_FOR_DEEP_SEARCH lines, so the cost stays bounded;
* more than MAX_REPORTED matches means the numbers do not point anywhere: the answer is ``too_many``, never a pick;
* a line whose description contains a word often treated as a non-payable consumable is flagged. That word list
  is a heuristic of this project, **not** the insurer's or IRDAI's list; the policy's own list governs.

Nothing here is stored; the text of the descriptions exists only for the call.
"""

from typing import List, Literal, Optional

from pydantic import BaseModel, Field, field_validator

from bimanyay.part_payment import (
    MAX_REPORTED, Calculation, ChargeGroup, ChargeLine, MatchedSet, PolicyCuts, RoomCheck, calculations, days_of, find_sets, group_of,
    room_check, round_sum, whole_percent,
)
from kadi.line_categories import LineCategory

MAX_ITEMS = 500
MAX_LINES_FOR_DEEP_SEARCH = 40
MAX_SET_SIZE = 4
MAX_DESCRIPTION_CHARS = 200

# Heuristic only. Lower-case fragments; matched inside the description.
CONSUMABLE_HINTS = (
    "glove", "mask", "syringe", "cap ", "gown", "drape", "disposable", "registration", "admission charge",
    "attendant", "toiletr", "sanitiz", "cotton", "gauze", "bandage", "tape", "razor", "thermometer",
    "service charge", "file charge", "documentation", "telephone", "tv ", "laundry", "diet charge",
)

NOTICE = (
    "This is arithmetic on the amounts you entered, not a finding about the insurer. A match shows lines that add "
    "up to the deduction; it does not show these were the lines the insurer meant. Ask the insurer, in writing, "
    "for the lines it deducted and the policy clause for each."
)
CONSUMABLE_NOTICE = (
    "Lines marked as possible consumables use a short word list of this project, not the insurer's or IRDAI's "
    "list. Check your own policy's list of items it does not pay for."
)


class BillLine(BaseModel):
    description: str = Field(..., min_length=1, max_length=MAX_DESCRIPTION_CHARS)
    amount: float = Field(..., ge=0, le=100_000_000)
    kind: Optional[LineCategory] = Field(None, description="BillNyay's kind for this line, if it has one.")
    group: Optional[ChargeGroup] = Field(None, description="The person's own choice of how a room limit treats this line. It wins over kind.")
    limit: Optional[float] = Field(None, ge=0, le=100_000_000, allow_inf_nan=False, description="The most the policy pays for this item. Not used on a room line.")
    days: Optional[float] = Field(None, ge=0.01, le=366, allow_inf_nan=False, description="How many days this room charge is for. If empty, read from the line.")

    @field_validator("description")
    @classmethod
    def _strip(cls, value: str) -> str:
        value = " ".join(value.split())
        if not value:
            raise ValueError("a bill line needs a description")
        return value


class DeductionMatchInput(BaseModel):
    deducted_amount: float = Field(..., gt=0, le=100_000_000, description="The amount the insurer did not pay.")
    lines: List[BillLine] = Field(..., min_length=1, max_length=MAX_ITEMS)
    policy: Optional[PolicyCuts] = Field(None, description="What the person reads in their policy. Only what is given is used.")


class DeductionMatchResult(BaseModel):
    outcome: Literal["one_match", "several_matches", "no_match", "too_many"]
    matches: List[MatchedSet] = Field(default_factory=list)
    match_count: int = 0
    possible_consumable_lines: List[int] = Field(default_factory=list)
    possible_consumable_total: float = 0.0
    bill_total: float
    deducted_amount: float
    deducted_share_of_bill: Optional[float] = None
    searched_sets_up_to: int
    policy: PolicyCuts = Field(default_factory=PolicyCuts, description="The policy facts that were used.")
    groups: List[ChargeGroup] = Field(default_factory=list, description="How a room limit treats each line, in the order sent.")
    line_days: List[Optional[float]] = Field(default_factory=list, description="The days used for each room line, in the order sent.")
    room_check: RoomCheck = "not_asked"
    room_days_found: Optional[float] = Field(None, description="Set when the days on the room lines do not add up to room_days: the rooms are then taken together.")
    calculations: List[Calculation] = Field(default_factory=list, description="One for each way the given policy facts can be applied, best fit first.")
    whole_percent: Optional[int] = Field(None, description="Set when the deduction is this round percentage of the bill and no co-payment was given.")
    round_sum: Optional[float] = Field(None, description="Set when the deduction is a round sum that no lines explain and no deductible was given.")
    notice: str = NOTICE
    consumable_notice: str = CONSUMABLE_NOTICE


def _paise(value: float) -> int:
    return int(round(value * 100))


def _is_consumable(description: str) -> bool:
    low = description.lower() + " "
    return any(hint in low for hint in CONSUMABLE_HINTS)


def match_deduction(data: DeductionMatchInput) -> DeductionMatchResult:
    paise = [_paise(line.amount) for line in data.lines]
    target = _paise(data.deducted_amount)
    depth = MAX_SET_SIZE if len(paise) <= MAX_LINES_FOR_DEEP_SEARCH else 2
    # zero-amount lines cannot change a sum; leave them out of the search but keep their indexes
    usable = [i for i, p in enumerate(paise) if p > 0]
    sub = [paise[i] for i in usable]
    raw = find_sets(sub, target, depth, deep=len(sub) <= MAX_LINES_FOR_DEEP_SEARCH)
    # smallest sets first: a single line that equals the deduction beats three that happen to add up
    raw.sort(key=lambda c: (len(c), c))
    # drop sets that merely add lines to a smaller matching set (cannot happen with positive amounts, kept for safety)
    sets = [tuple(usable[c] for c in combo) for combo in raw]
    total_matches = len(sets)

    if total_matches == 0:
        outcome = "no_match"
    elif total_matches > MAX_REPORTED:
        outcome = "too_many"
    elif total_matches == 1:
        outcome = "one_match"
    else:
        outcome = "several_matches"

    shown = sets[:MAX_REPORTED] if outcome in ("one_match", "several_matches") else []
    matches = [
        MatchedSet(
            line_indexes=list(s),
            descriptions=[data.lines[i].description for i in s],
            total=round(sum(paise[i] for i in s) / 100, 2),
        )
        for s in shown
    ]
    consumables = [i for i, line in enumerate(data.lines) if _is_consumable(line.description)]
    bill_total = round(sum(paise) / 100, 2)
    deducted = round(target / 100, 2)
    policy = data.policy or PolicyCuts()
    groups = [line.group or group_of(line.description, line.kind) for line in data.lines]
    days = [(line.days or days_of(line.description)) if group == "room" else None for line, group in zip(data.lines, groups)]
    charges = [ChargeLine(line.description, p / 100, group, line.limit, d) for line, p, group, d in zip(data.lines, paise, groups, days)]
    checked, days_found = room_check(charges, policy)
    return DeductionMatchResult(
        outcome=outcome,
        matches=matches,
        match_count=total_matches,
        possible_consumable_lines=consumables,
        possible_consumable_total=round(sum(paise[i] for i in consumables) / 100, 2),
        bill_total=bill_total,
        deducted_amount=deducted,
        deducted_share_of_bill=round(target / 100 / bill_total, 4) if bill_total else None,
        searched_sets_up_to=depth,
        policy=policy,
        groups=groups,
        line_days=days,
        room_check=checked,
        room_days_found=days_found,
        calculations=calculations(deducted, charges, consumables, policy),
        whole_percent=whole_percent(deducted, bill_total) if policy.co_payment_percent is None else None,
        round_sum=round_sum(deducted) if outcome == "no_match" and policy.deductible is None else None,
    )
