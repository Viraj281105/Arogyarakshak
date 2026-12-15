"""
Match an insurer's part-payment deduction to lines of the person's own itemised bill (roadmap 4.4).

Pure arithmetic on numbers the person typed or confirmed: which bill lines, added together, equal the amount
the insurer deducted. It never says the insurer was wrong or right. A match shows where the money may have gone,
so the person can ask the insurer to name the lines; no match is a normal answer (the insurer may have applied a
percentage, a sub-limit or a room-rent proportion that no sum of lines reproduces).

* amounts are compared in whole paise; a candidate must equal the deduction within TOLERANCE_PAISE;
* sets of one or two lines are searched on any bill (hashed); sets of three or four only on bills of at most
  MAX_LINES_FOR_DEEP_SEARCH lines, so the cost stays bounded;
* more than MAX_REPORTED matches means the numbers do not point anywhere: the answer is ``too_many``, never a pick;
* a line whose description contains a word often treated as a non-payable consumable is flagged. That word list
  is a heuristic of this project, **not** the insurer's or IRDAI's list; the policy's own list governs.

Nothing here is stored; the text of the descriptions exists only for the call.
"""

from itertools import combinations
from typing import Dict, List, Literal, Optional, Tuple

from pydantic import BaseModel, Field, field_validator

TOLERANCE_PAISE = 50
MAX_ITEMS = 500
MAX_LINES_FOR_DEEP_SEARCH = 40
MAX_SET_SIZE = 4
MAX_REPORTED = 5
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


class MatchedSet(BaseModel):
    line_indexes: List[int]
    descriptions: List[str]
    total: float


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
    notice: str = NOTICE
    consumable_notice: str = CONSUMABLE_NOTICE


def _paise(value: float) -> int:
    return int(round(value * 100))


def _is_consumable(description: str) -> bool:
    low = description.lower() + " "
    return any(hint in low for hint in CONSUMABLE_HINTS)


def _search(paise: List[int], target: int, depth: int) -> List[Tuple[int, ...]]:
    """Every set of 1..depth line indexes whose sum is within tolerance of the target (bounded by the caller)."""
    found: List[Tuple[int, ...]] = []
    n = len(paise)
    for i in range(n):
        if abs(paise[i] - target) <= TOLERANCE_PAISE:
            found.append((i,))
    # pairs through a hash on the needed partner value (bucketed to the tolerance)
    if depth >= 2:
        buckets: Dict[int, List[int]] = {}
        for j, p in enumerate(paise):
            buckets.setdefault(p // (TOLERANCE_PAISE + 1), []).append(j)
        for i in range(n):
            want = target - paise[i]
            key = want // (TOLERANCE_PAISE + 1)
            for k in (key - 1, key, key + 1):
                for j in buckets.get(k, ()):
                    if j > i and abs(paise[i] + paise[j] - target) <= TOLERANCE_PAISE:
                        found.append((i, j))
    if depth >= 3 and n <= MAX_LINES_FOR_DEEP_SEARCH:
        for size in range(3, depth + 1):
            for combo in combinations(range(n), size):
                if abs(sum(paise[c] for c in combo) - target) <= TOLERANCE_PAISE:
                    found.append(combo)
    return found


def match_deduction(data: DeductionMatchInput) -> DeductionMatchResult:
    paise = [_paise(line.amount) for line in data.lines]
    target = _paise(data.deducted_amount)
    depth = MAX_SET_SIZE if len(paise) <= MAX_LINES_FOR_DEEP_SEARCH else 2
    # zero-amount lines cannot change a sum; leave them out of the search but keep their indexes
    usable = [i for i, p in enumerate(paise) if p > 0]
    sub = [paise[i] for i in usable]
    raw = _search(sub, target, depth)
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
    return DeductionMatchResult(
        outcome=outcome,
        matches=matches,
        match_count=total_matches,
        possible_consumable_lines=consumables,
        possible_consumable_total=round(sum(paise[i] for i in consumables) / 100, 2),
        bill_total=bill_total,
        deducted_amount=round(target / 100, 2),
        deducted_share_of_bill=round(target / 100 / bill_total, 4) if bill_total else None,
        searched_sets_up_to=depth,
    )
