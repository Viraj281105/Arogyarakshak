"""
BillNyay: checks on a bill that need no rate list (ADR-047).

Four questions a careful reader would put to the hospital: is the same line there twice, do the lines add up to the
total, do the days fit the stay, and is care billed next to a package that usually includes it. A finding is never a
verdict: a test can be done twice in a day, and we may have missed a line. A check that is not sure stays silent, or
says why it could not be made.
"""

import re
from collections import defaultdict
from dataclasses import dataclass, replace
from datetime import date
from typing import Any, Dict, Iterable, List, Literal, Mapping, Optional, Tuple

from pydantic import BaseModel

from billnyay.rate_basis import line_quantity
from kadi.bill_words import read_in_english
from kadi.line_items import looks_like_medicine, names_a_section_total


@dataclass(frozen=True)
class BillLine:
    line_id: Optional[str]
    item_name: str
    charged: float
    document: Optional[str] = None
    number: int = 0  # its place on the bill
    wording: str = ""  # the name in English, which the patterns below read
    understood: bool = True  # False when a Hindi or Marathi word is unknown: it may be the one that explains the charge


def _worded(line: BillLine) -> BillLine:
    reading = read_in_english(line.item_name)
    return replace(line, wording=reading.text, understood=reading.complete)


class FindingLine(BaseModel):
    line_id: Optional[str] = None
    item_name: str
    charged: float


class BillFinding(BaseModel):
    kind: Literal["repeated_line", "total_differs", "more_days_than_stay", "beside_package"]
    # "Document 2 (.pdf)": which of the person's documents this is about.
    document: Optional[str] = None
    lines: List[FindingLine] = []
    lines_total: float
    # total_differs
    stated_total: Optional[float] = None
    difference: Optional[float] = None
    # more_days_than_stay
    days_billed: Optional[int] = None
    days_possible: Optional[int] = None
    admission: Optional[str] = None
    discharge: Optional[str] = None
    # beside_package
    package: Optional[FindingLine] = None


class NotChecked(BaseModel):
    check: Literal["total", "days"]
    # not_read: the document was added before these facts were kept.
    reason: Literal["not_read", "partly_read", "no_total", "unclear", "no_dates"]
    document: Optional[str] = None


class BillChecks(BaseModel):
    findings: List[BillFinding] = []
    not_checked: List[NotChecked] = []


_ROUNDING = 2.0
_MOST_ADJUSTMENTS = 6
_MOST_CANDIDATES = 14

_DATE_IN_NAME = re.compile(r"\d{1,2}[./\-](?:\d{1,2}|[a-z]{3})[./\-]\d{2,4}|\d{4}-\d{2}-\d{2}", re.IGNORECASE)
# Care and supplies that are normally billed again and again during a stay.
_NORMALLY_REPEATS = re.compile(
    r"\b(?:room|ward|bed|icu|iccu|nicu|picu|hdu|nursing|visits?|consultations?|consultants?|doctor|rmo|physiotherapy|dressings?|monitoring|diet|food|meals?|"
    r"nebuli[sz]ation|injections?|oxygen|ventilator|pump|dialysis|sessions?|syringes?|needles?|gloves?|masks?|cannula|cotton|gauze|bandages?|"
    r"iv\s+(?:set|fluids?)|saline|medicines?|drugs?|pharmacy|consumables?|disposables?|ppe|kit|sugar|glucose|grbs|rbs)\b",
    re.IGNORECASE,
)

_ROOM = re.compile(r"\b(?:room|ward|bed|cabin|suite|icu|iccu|nicu|picu|sicu|micu|hdu)\b", re.IGNORECASE)
_NOT_A_ROOM = re.compile(
    r"\b(?:attendants?|companions?|visitors?|consult\w*|visits?|doctor|physician|procedures?|monitor\w*|nursing|medicines?|drugs?|kits?|sheets?|linen|"
    r"bed\s*(?:pan|side)|recovery|service|operation|labou?r|delivery|emergency|casualty|ventilator|oxygen|pump|diet|rmo)\b",
    re.IGNORECASE,
)
_DAILY_CARE = re.compile(r"\b(?:nursing|rmo|monitor(?:ing)?|pump|ventilator|oxygen|diet)\b", re.IGNORECASE)
_SAYS_DAYS = re.compile(r"\b\d{1,3}\s*(?:days?|nights?)\b", re.IGNORECASE)

_PACKAGE = re.compile(r"\bpackage\b", re.IGNORECASE)
_NOT_A_PACKAGE = re.compile(
    r"\b(?:non|not|outside|excluded?|exclusions?|excluding|excl|extra|beyond|over|health|check\s*-?\s*up|checkup|chemo\w*)\b", re.IGNORECASE
)
# Annexure II of the CGHS rate list, "Definition of CGHS Package Rate", items II to XXI. Medicines, tests and
# implants are left out: which of them belong to the treatment cannot be told from a name.
_IN_A_PACKAGE = re.compile(
    r"\b(?:admission|registration|room\s+rent|(?:ward|bed|icu|iccu)\s+(?:charges?|rent)|diet|ana?esthe\w*|operation\s+theat(?:re|er)|ot\s+charges?|"
    r"operation\s+charges?|surgeon\w*|nursing|dressings?|injection\s+charges?|monitoring|oxygen|o2\s+charges?|ventilator|physiotherapy|"
    r"(?:blood\s+)?transfusion|infusion\s+pump|syringe\s+pump|surgical\s+disposables?|consumables?\s+charges?)\b",
    re.IGNORECASE,
)
_NOT_IN_A_PACKAGE = re.compile(r"\b(?:implants?|stents?|lens|lenses|mesh|valves?)\b", re.IGNORECASE)


def _public(line: BillLine) -> FindingLine:
    return FindingLine(line_id=line.line_id, item_name=line.item_name, charged=line.charged)


def _sum(lines: Iterable[BillLine]) -> float:
    return round(sum(line.charged for line in lines), 2)


def _repeated(lines: List[BillLine]) -> List[BillFinding]:
    groups: Dict[Tuple[str, float], List[BillLine]] = defaultdict(list)
    for line in lines:
        if line.charged > 0:
            groups[(" ".join(line.item_name.lower().split()), line.charged)].append(line)
    return [
        BillFinding(kind="repeated_line", document=same[0].document, lines=[_public(x) for x in same], lines_total=_sum(same))
        for same in groups.values()
        if len(same) > 1 and (_DATE_IN_NAME.search(same[0].wording) or not (_NORMALLY_REPEATS.search(same[0].wording) or looks_like_medicine(same[0].wording)))
    ]


def _numbers(value: Any) -> List[float]:
    if not isinstance(value, list):
        return []
    return [float(v) for v in value if isinstance(v, (int, float)) and not isinstance(v, bool) and v > 0]


def _explained(gap: float, adjustments: List[float]) -> bool:
    """True when adding or taking off some of the stated taxes, discounts or payments closes the gap. One read as a
    charge by mistake counts twice."""
    reachable = {0.0}
    for amount in adjustments:
        reachable = {round(r + step * amount, 2) for r in reachable for step in (-2, -1, 0, 1)}
    return any(abs(r - gap) <= _ROUNDING for r in reachable)


def _listed_twice(lines: List[BillLine]) -> List[float]:
    """Amounts of lines that may only sum up other lines: equal to a run of others, or to one other line."""
    charges = [line.charged for line in lines]
    runs = set()
    for start in range(len(charges)):
        running = charges[start]
        for end in range(start + 1, len(charges)):
            running += charges[end]
            runs.add(round(running, 2))
    names = defaultdict(set)
    for line in lines:
        names[line.charged].add(line.item_name.lower())
    return [c for c in charges if c > 0 and (round(c, 2) in runs or len(names[c]) > 1)]


def _may_be_listed_twice(extra: float, lines: List[BillLine]) -> bool:
    candidates = _listed_twice(lines)
    if len(candidates) > _MOST_CANDIDATES:
        return True  # too many ways to be sure
    reachable = {0.0}
    for amount in candidates:
        reachable |= {round(r + amount, 2) for r in reachable}
    return any(r > 0 and abs(r - extra) <= _ROUNDING for r in reachable)


def _total(lines: List[BillLine], facts: Optional[Mapping[str, Any]]) -> Tuple[Optional[BillFinding], Optional[str]]:
    """(finding, reason it could not be checked)"""
    if facts is None:
        return None, "not_read"
    if facts.get("complete") is not True:
        return None, "partly_read"
    totals = _numbers(facts.get("totals"))
    if not totals:
        return None, "no_total"
    adjustments = _numbers(facts.get("adjustments"))
    added = _sum(lines)
    if any(abs(added - total) <= _ROUNDING for total in totals):
        return None, None
    if len(lines) < 2 or len(adjustments) > _MOST_ADJUSTMENTS:
        return None, "unclear"
    if any(_explained(total - added, adjustments) for total in totals):
        return None, None
    if any(names_a_section_total(line.item_name) for line in lines):
        return None, "unclear"  # it may sum up lines that are also here
    stated = max(totals)
    if added > stated and _may_be_listed_twice(added - stated, lines):
        return None, "unclear"
    return BillFinding(
        kind="total_differs", document=lines[0].document, lines_total=added, stated_total=stated,
        difference=round(abs(added - stated), 2),
    ), None


def _day(value: Any) -> Optional[date]:
    try:
        return date.fromisoformat(value) if isinstance(value, str) else None
    except ValueError:
        return None


def stay_of(facts: Optional[Mapping[str, Any]]) -> Optional[Tuple[date, date]]:
    """The first and the last day of the stay, when both were read and fit together."""
    first, last = _day((facts or {}).get("admission")), _day((facts or {}).get("discharge"))
    return None if first is None or last is None or last < first else (first, last)


def _days(lines: List[BillLine], facts: Optional[Mapping[str, Any]]) -> Tuple[List[BillFinding], Optional[str]]:
    rooms: List[Tuple[BillLine, int]] = []
    others: List[Tuple[BillLine, int]] = []
    for line in lines:
        count = line_quantity(line.wording, "per_day")
        if not count:
            continue
        if _ROOM.search(line.wording) and not _NOT_A_ROOM.search(line.wording):
            rooms.append((line, int(count)))
        elif _DAILY_CARE.search(line.wording) and _SAYS_DAYS.search(line.wording):
            others.append((line, int(count)))
    if not rooms and not others:
        return [], None
    dates = stay_of(facts)
    if dates is None:
        return [], "not_read" if facts is None else "no_dates"
    first, last = dates
    # The first and the last day may both be billed.
    stay = (last - first).days + 1
    findings = []
    # A day of moving between rooms may be billed in both.
    for group, possible in [(rooms, stay + len(rooms) - 1)] + [([one], stay) for one in others]:
        billed = sum(count for _, count in group)
        if group and billed > possible:
            group_lines = [line for line, _ in group]
            findings.append(BillFinding(
                kind="more_days_than_stay", document=group_lines[0].document, lines=[_public(x) for x in group_lines],
                lines_total=_sum(group_lines), days_billed=billed, days_possible=possible,
                admission=first.isoformat(), discharge=last.isoformat(),
            ))
    return findings, None


def _beside_package(lines: List[BillLine]) -> Optional[BillFinding]:
    packages = [x for x in lines if _PACKAGE.search(x.wording)]
    if not packages or any(_NOT_A_PACKAGE.search(x.wording) for x in packages):
        return None
    beside = [
        x for x in lines
        if x not in packages and x.charged > 0 and _IN_A_PACKAGE.search(x.wording) and not _NOT_IN_A_PACKAGE.search(x.wording)
    ]
    if not beside:
        return None
    return BillFinding(
        kind="beside_package", document=packages[0].document, lines=[_public(x) for x in beside], lines_total=_sum(beside),
        package=_public(packages[0]),
    )


def check_bill(lines: Iterable[BillLine], facts_by_document: Mapping[Optional[str], Any]) -> BillChecks:
    """``facts_by_document`` holds what `kadi.bill_facts` read from each document, by the document's label."""
    documents: Dict[Optional[str], List[BillLine]] = defaultdict(list)
    for line in lines:
        documents[line.document].append(_worded(line))
    checks = BillChecks()
    for document in sorted(documents, key=lambda d: d or ""):
        own = sorted(documents[document], key=lambda x: x.number)
        facts = facts_by_document.get(document)
        facts = facts if isinstance(facts, dict) else None
        total, total_reason = _total(own, facts)
        understood = [x for x in own if x.understood]
        days, days_reason = _days(understood, facts)
        checks.findings += [f for f in (total, *_repeated(understood), *days, _beside_package(understood)) if f]
        for check, reason in (("total", total_reason), ("days", days_reason)):
            if reason:
                checks.not_checked.append(NotChecked(check=check, reason=reason, document=document))
    return checks
