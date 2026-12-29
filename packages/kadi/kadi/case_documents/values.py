"""
The values of a form: dates, sums of money, numbers and text (ADR-077). The readers of single dates and figures are those of the
rejection letter; here is only what a form adds, such as "From 00:00 hrs of 01/04/2025" or an amount in a column headed "in lakhs".
"""

import re
from typing import Callable, Dict, Iterable, List, Optional, Pattern, Tuple

from kadi.case_documents.slots import Slot, slots, whole_cell
from kadi.denial_letter.amount_figures import mentions, read_figure
from kadi.denial_letter.amount_figures import _CURRENCY, _NUM
from kadi.denial_letter.letter_date import _short_year_date_at, date_at
from kadi.denial_letter.models import MAX_QUOTE_CHARS, LetterFact, fact_from, quote_from

Reading = Tuple[str, str]  # value, quote
Span = Tuple[str, int]  # value, end

_EDGE = r"(?<![A-Za-z\u0900-\u097F])"
_AFTER = r"(?:'s)?(?![A-Za-z\u0900-\u097F])"


def _with_spaces(form: str) -> str:
    """" ?" and "[ ]?" stand for spaces that may be missing, " " for one or more."""
    return form.replace("[ ]?", "\0").replace(" ?", "\0").replace(" ", r"[ \t]+").replace("\0", r"[ \t]*")


def label(*forms: str) -> "Pattern[str]":
    """A label in any of these forms, as whole words. A space stands for one or more spaces."""
    joined = "|".join(_with_spaces(form) for form in forms)
    return re.compile(rf"{_EDGE}(?:{joined}){_AFTER}", re.IGNORECASE)


def union(patterns: Iterable["Pattern[str]"]) -> "Pattern[str]":
    return re.compile("|".join(f"(?:{p.pattern})" for p in patterns), re.IGNORECASE)


def blanked(text: str, spans: Iterable[Tuple[int, int]]) -> str:
    """The text with these parts empty, every other character in its place."""
    for start, end in spans:
        text = text[:start] + re.sub(r"[^\n]", " ", text[start:end]) + text[end:]
    return text


def read_slots(
    text: str, original: str, wanted: "Pattern[str]", every_label: "Pattern[str]", value_of: Callable[[str, Slot], Optional[Span]]
) -> List[Reading]:
    """(value, words it came from) for each place where the label has a value that ``value_of`` accepts."""
    found = []
    for slot in slots(text, wanted, every_label):
        got = value_of(text, slot)
        if got:
            found.append((got[0], quote(original, slot, got[1])))
    return found


def quote(original: str, slot: Slot, end: int) -> str:
    """Label and value when they stand together; the value alone when it stands in a table below its label."""
    start = slot.label_start if original.count("\n", slot.label_start, slot.start) == 0 else slot.start
    return quote_from(original, start, min(end, start + MAX_QUOTE_CHARS))


# ---- dates

_TIME = r"(?:[0-2]?[0-9][:.][0-5][0-9](?::[0-5][0-9])?(?![.:/\-]?[0-9])[ \t]*(?:hrs?\.?|hours|a\.?m\.?|p\.?m\.?)?)"  # not the start of 05.02.2026
_BEFORE_A_DATE = re.compile(
    rf"(?:(?:{_TIME}|from|w\.?e\.?f\.?|on|of|the|midnight|hrs?\.?|hours|दि\.|दिनांक)(?![A-Za-z\u0900-\u097F])[ \t,:\-–]*){{0,6}}", re.IGNORECASE)
_JOINS = re.compile(r"(?<![A-Za-z])(?:to|till|until|upto|through)(?![A-Za-z])|[\-–—]|से|तक|ते|पासून|पर्यंत|\n", re.IGNORECASE)
_MAX_BETWEEN = 80


def date_from(text: str, at: int) -> Optional[Span]:
    at = _BEFORE_A_DATE.match(text, at).end()
    return date_at(text, at) or _short_year_date_at(text, at)


def one_date(text: str, slot: Slot) -> Optional[Span]:
    """The date of the cell, unless a second one follows it."""
    first = date_from(text, slot.start)
    return None if first is None or first[1] > slot.end + 1 or second_date(text, first[1], slot.end) else first


def second_date(text: str, at: int, limit: Optional[int] = None) -> Optional[Span]:
    """The date after "to" or a dash, at most 80 characters on."""
    stop = min(len(text), at + _MAX_BETWEEN, limit if limit is not None else len(text))
    joined = _JOINS.search(text, at, stop)
    if not joined:
        return None
    for m in re.compile(r"(?<![0-9A-Za-z./\-])(?=[0-9A-Za-z\u0900-\u097F])").finditer(text, joined.end(), stop):
        got = date_at(text, m.start()) or _short_year_date_at(text, m.start())
        if got:
            return got
    return None


def two_dates(text: str, slot: Slot) -> Optional[Tuple[str, str, int]]:
    first = date_from(text, slot.start)
    second = second_date(text, first[1]) if first else None
    return (first[0], second[0], second[1]) if first and second else None


# ---- money and numbers

_SUM = re.compile(rf"(?:{_CURRENCY})?{_NUM}")
_NOT_A_SUM = re.compile(r"[ \t]*(?:%|per\b|/[ \t]*(?:day|night)|times\b|x\b|प्रति)", re.IGNORECASE)
_IN_LAKHS = re.compile(r"lakhs?|lacs?|लाख", re.IGNORECASE)
_YEARS = re.compile(r"([0-9]{1,2})[ \t]*(?:completed[ \t]+)?(?:years?|yrs?\.?|वर्षे?|साल)?[ \t]*(?:completed|पूर्ण)?\.?$", re.IGNORECASE)


def one_amount(text: str, slot: Slot) -> Optional[Span]:
    """A sum in rupees. In a column headed "in lakhs" a small bare figure is in lakhs; without such a heading it is refused."""
    m = _SUM.match(text, slot.start)
    if m:
        got = read_figure(text, m.group(1), m.end())
        if not got or _NOT_A_SUM.match(text, got[1]):
            return None
        value, end = got
        if float(value) < 1000:
            if end != m.end() or not _IN_LAKHS.search(slot.note):
                return None
            value = str(int(round(float(value) * 100_000)))
        return value, end
    for start, end, value in mentions(text[slot.start : slot.end]):  # "Rupees Five Lakh only"
        if start == 0 and value != "0":
            return value, slot.start + end
    return None


def whole_years(text: str, slot: Slot) -> Optional[Span]:
    m = _YEARS.match(text[slot.start : slot.end].strip())
    return (str(int(m.group(1))), slot.end) if m and slot.marked else None


# ---- text

def text_that(*needed: str) -> Callable[[str, Slot], Optional[Span]]:
    """The whole cell as printed, when it holds one of these."""
    pattern = re.compile("|".join(needed), re.IGNORECASE)

    def value_of(text: str, slot: Slot) -> Optional[Span]:
        words = whole_cell(text, slot)
        return (words, slot.start + len(text[slot.start : slot.end].rstrip())) if words and slot.marked and pattern.search(words) else None

    return value_of


def in_the_document(value: str, original: str, text: str) -> str:
    """The value with the digits as the document writes them."""
    at = text.find(value)
    return original[at : at + len(value)] if at >= 0 else value


def written(readings: List[Reading]) -> LetterFact:
    """One fact from several readings; the same words in another case or spacing are one reading."""
    seen: Dict[str, Reading] = {}
    for value, words in readings:
        seen.setdefault(" ".join(value.split()).casefold().rstrip(" .,;"), (" ".join(value.split()), words[:MAX_QUOTE_CHARS]))
    return fact_from(list(seen.values()))
