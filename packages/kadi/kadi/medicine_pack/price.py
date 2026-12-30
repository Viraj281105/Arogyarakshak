"""The printed price of the pack and how much it is for (ADR-078). The price of one tablet ("USP Rs. 2.05 per tablet") is another figure."""

import re
from typing import List, Optional, Tuple

from kadi.case_documents.slots import Row, cells, rows
from kadi.denial_letter.models import LetterFact, fact_from
from kadi.medicine_pack.words import SOLID

Reading = Tuple[str, str]  # value, the words it came from

_LABEL = re.compile(r"(?<![A-Za-z])(?:M[ \t]?\.?[ \t]?R[ \t]?\.?[ \t]?P|Max(?:imum|\.)?[ \t]+Retail[ \t]+Price)(?=Rs|INR|[^A-Za-z]|$)", re.IGNORECASE)
_CURRENCY = re.compile(r"₹|(?:Rs|INR)(?![A-Za-z])|रु(?![\u0900-\u097F])", re.IGNORECASE)
_UNIT = rf"(?:{SOLID}|Vials?|Ampoules?|ml|gms?|g)"
_COUNT = rf"(?<![0-9.,/x×*\-])[0-9]{{1,4}}[ \t]{{0,3}}{_UNIT}(?![A-Za-z0-9])"
# What may stand between the label and the figure.
_BETWEEN = re.compile(
    rf"[ \t:.,()\-–=*]{{1,20}}|\n|₹|(?:Rs|INR)(?![A-Za-z])|(?:incl(?:usive|\.)?[ \t]*(?:of[ \t]*)?(?:all[ \t]*)?tax(?:es)?)|(?:per|for)[ \t]+{_COUNT}|(?:per|for)[ \t]+(?:strip|pack|bottle|tube|vial|box)(?![A-Za-z])",
    re.IGNORECASE)
_FIGURE = re.compile(r"(?P<sum>[0-9]{1,3}(?:,[0-9]{2,3})+(?:\.[0-9]{1,2})?|[0-9]{1,6}(?:\.[0-9]{1,2})?)(?![0-9.,]?[0-9])(?![ \t]{0,3}(?:%|[x×]))")
_A_DATE = re.compile(r"[ \t]?/[ \t]?[0-9]{2,4}(?![0-9])(?![ \t]*[A-Za-z])")
_OF_ONE = re.compile(rf"[ \t]{{0,4}}(?:/|per[ \t]|each)[ \t]{{0,3}}(?:one[ \t]+|1[ \t]*)?(?:{_UNIT}|units?)(?![A-Za-z])", re.IGNORECASE)
_A_COUNT = re.compile(rf"[ \t]{{0,3}}(?:{_UNIT}|mg|mcg|IU|units?|days?|years?|°)(?![A-Za-z])", re.IGNORECASE)
_MOST_STEPS = 14


def _sum_at(text: str, at: int, end: int, currency: bool) -> Optional[Tuple[str, int]]:
    found = _FIGURE.match(text, at, end)
    if not found or _A_DATE.match(text, found.end()) or _OF_ONE.match(text, found.end()) or _A_COUNT.match(text, found.end()):
        return None
    value = found.group("sum").replace(",", "")
    # A bare whole number after "MRP" may be a batch number or a price that lost its point.
    return (value, found.end()) if (currency or "." in value) and float(value) > 0 else None


def _under_the_label(text: str, lines: List[Row], index: int, at: int) -> Optional[Tuple[int, int]]:
    """The cell below the label, when the label is one of several headings."""
    heading = cells(text, lines[index])
    column = next((k for k, (a, b) in enumerate(heading) if a <= at < b), None)
    below = cells(text, lines[index + 1]) if index + 1 < len(lines) else []
    return below[column] if column is not None and len(heading) > 1 and len(below) == len(heading) else None


def read_price(text: str, original: str) -> LetterFact:
    found: List[Reading] = []
    lines = rows(text)
    for index, row in enumerate(lines):
        for label in _LABEL.finditer(text, row.start, row.end):
            at, currency = label.end(), False
            for _ in range(_MOST_STEPS):
                step = _BETWEEN.match(text, at)
                if not step:
                    break
                if step.group() == "\n" and _under_the_label(text, lines, index, label.start()):
                    break
                currency = currency or bool(_CURRENCY.search(step.group()))
                at = step.end()
            got = _sum_at(text, at, len(text), currency)
            if got:
                found.append((got[0], original[label.start() : got[1]].strip()))
                continue
            cell = _under_the_label(text, lines, index, label.start())
            if cell:
                sign = _CURRENCY.match(text, cell[0])
                start = sign.end() + len(text[sign.end() : cell[1]]) - len(text[sign.end() : cell[1]].lstrip(" .")) if sign else cell[0]
                got = _sum_at(text, start, cell[1], currency or bool(sign))
                if got:
                    found.append((got[0], original[cell[0] : got[1]].strip()))
    return fact_from(found)


_FOR = re.compile(rf"(?:(?<![A-Za-z])(?:for|per)[ \t]+|/[ \t]?|(?<=\.[0-9]{{2}})[ \t]{{1,3}})(?P<count>{_COUNT})", re.IGNORECASE)
_NAMED = re.compile(
    rf"(?<![A-Za-z])(?:(?:strip|pack|box|bottle|blister|tube)s?[ \t]+(?:of|contains?)|contents?|pack(?=[ \t]*:)|to[ \t]+make|net[ \t]*(?:qty|quantity|wt|weight|vol(?:ume)?|contents?)?|qty)[ \t.:\-]{{0,6}}(?P<count>{_COUNT})",
    re.IGNORECASE)
_ALONE = re.compile(rf"\W{{0,3}}(?:1[ \t]*[x×][ \t]*)?(?P<count>{_COUNT})(?:[ \t]+(?:cartridge|vial|bottle|tube|ampoule|pen)|[ \t]+with[ \t].{{1,60}})?\W{{0,3}}", re.IGNORECASE)


def _one(found: List[str]) -> LetterFact:
    """ "15 Tablets" and "15 TABS" are the same."""
    seen = {}
    for words in found:
        number, unit = re.match(r"([0-9]+)[ \t]*([A-Za-z]+)", words).groups()
        seen.setdefault((int(number), unit[:3].lower()), words)
    return fact_from([(words, words) for words in seen.values() if not re.match(r"0+(?![0-9])", words)])


def read_contents(text: str, original: str) -> LetterFact:
    """What the price is for, if the price says so; otherwise the count printed by itself or after "strip of"."""
    priced, printed = [], []
    for row in rows(text):
        line = text[row.start : row.end]

        def words(match: "re.Match[str]", start: int) -> str:
            return " ".join(original[start + match.start("count") : start + match.end("count")].split())

        label = _LABEL.search(line)
        if label:
            priced += [words(m, row.start) for m in _FOR.finditer(line)]
        printed += [words(m, row.start) for m in _NAMED.finditer(line)]
        for a, b in cells(text, row):
            alone = _ALONE.fullmatch(text[a:b])
            if alone:
                printed.append(words(alone, a))
    return _one(priced or printed)
