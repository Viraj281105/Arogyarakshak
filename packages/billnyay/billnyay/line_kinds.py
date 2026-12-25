"""
BillNyay: the kind of each bill line, and what each kind adds up to (ADR-048).

When a line is matched to a row of the CGHS list, that row's own speciality decides, where it settles the matter. All
other lines go by their words (`kadi.line_categories`). It shows where the money went and changes no comparison.
"""

import re
from collections import defaultdict
from typing import Dict, Iterable, List, Literal, Optional, Tuple

from pydantic import BaseModel

from kadi.line_categories import LineCategory, categorise_line

LineKind = Literal["room", "doctor", "treatment", "tests", "medicines", "supplies", "implants", "fees", "unsorted"]

# The first that fits: "ENT Investigation" is a test, "ENT Procedure" is treatment.
_SPECIALITIES = [
    (LineCategory.TESTS, re.compile(r"investigation|biops", re.IGNORECASE)),
    (LineCategory.DOCTOR, re.compile(r"^consultation$", re.IGNORECASE)),
    (LineCategory.TREATMENT, re.compile(r"procedure|surgery|therapy", re.IGNORECASE)),
]


class KindTotal(BaseModel):
    kind: LineKind
    lines: int
    amount: float


def kind_of_line(name: str, speciality: Optional[str] = None) -> LineKind:
    """``speciality`` is that of the CGHS row the line was matched with, if any."""
    if speciality:
        for category, pattern in _SPECIALITIES:
            if pattern.search(speciality):
                return category.value
    return categorise_line(name).value


def money_by_kind(lines: Iterable[Tuple[LineKind, float]]) -> List[KindTotal]:
    """Largest first; what could not be sorted comes last."""
    amounts: Dict[LineKind, List[float]] = defaultdict(list)
    for kind, amount in lines:
        amounts[kind].append(amount)
    groups = [KindTotal(kind=kind, lines=len(own), amount=round(sum(own), 2)) for kind, own in amounts.items()]
    return sorted(groups, key=lambda g: (g.kind == "unsorted", -g.amount, g.kind))
