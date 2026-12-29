"""
The lines of a policy, without what is printed on every page.

A line keeps its place in its page, so what is quoted later is a slice of the page and not a copy put together again.
"""

import re
from collections import defaultdict
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Sequence, Set, Tuple

from kadi.denial_letter.fields import normalise_digits

# Rows at the top and at the bottom of a page where a running header or footer may stand.
_EDGE = 3
_PAGE_NUMBER = re.compile(
    r"^\W*(?:page|pg\.?|पृष्ठ|पान)\W*\d{1,4}(?:\W*(?:of|/|में से|पैकी)?\W*\d{1,4})?\W*$|^[\s\-–|]*\d{1,4}[\s\-–|]*$|^\W*\d{1,4}\W*(?:\||of|/)\W*(?:page|\d{1,4})\W*$",
    re.IGNORECASE)
_NUMBER_AT_AN_END = re.compile(r"^(\d{1,4})[\s|]+(?=[^\W\d_])|[\s|]+(\d{1,4})$")
_HEADING = re.compile(r"(?:section|part|chapter|clause|भाग|खंड|\d{1,2}\.)[ \t]*[\w\u0900-\u097F]", re.IGNORECASE)
_WORDS = re.compile(r"(?:[^\W\d_]|[\u0900-\u097F]){2,}")
_MARKER = re.compile(r"^[(\w.\-)]{1,12}[ \t]{2,}")


@dataclass(frozen=True)
class PolicyPage:
    """One page as Kadi read it. ``number`` is its place in the file; None for text that came without pages."""

    number: Optional[int]
    text: str = field(repr=False)  # the person's document: never in logs or tracebacks


@dataclass(frozen=True)
class Line:
    page: int  # index into the pages
    row: int
    start: int  # in the page's text
    end: int
    text: str = field(repr=False)  # with plain digits, one character for one, so places are the same


def pages_from_text(text: str) -> List[PolicyPage]:
    """Typed or plain text. A form feed, which many programs write between pages, starts a new page."""
    parts = text.split("\f")
    if len(parts) == 1:
        return [PolicyPage(None, text)]
    return [PolicyPage(n, part) for n, part in enumerate(parts, start=1)]


def _lines(pages: Sequence[PolicyPage]) -> List[List[Line]]:
    out = []
    for index, page in enumerate(pages):
        rows: List[Line] = []
        at = 0
        for raw in normalise_digits(page.text).split("\n"):
            text = raw.strip()
            if text:
                start = at + raw.index(text[0])
                rows.append(Line(index, len(rows), start, start + len(text), text))
            at += len(raw) + 1
        out.append(rows)
    return out


def _as_compared(line: Line) -> str:
    """The line with a page number at either end replaced by its distance from the page's place in the file."""
    text = " ".join(line.text[:200].split()).casefold()
    match = _NUMBER_AT_AN_END.search(text)
    if match:
        distance = int(match.group(1) or match.group(2)) - line.page
        text = f"{text[:match.start()]} #{distance} {text[match.end():]}"
    return text


def _page_furniture(pages: List[List[Line]]) -> Set[Tuple[int, int]]:
    """(page, row) of page numbers and of lines that stand in the same place on many pages."""
    dropped: Set[Tuple[int, int]] = set()
    if len(pages) < 2:
        return dropped
    places: Dict[Tuple[str, int], List[Line]] = defaultdict(list)
    inside: Set[str] = set()
    for rows in pages:
        for line in rows:
            from_top, from_bottom = line.row, line.row - len(rows)
            if from_top >= _EDGE and from_bottom < -_EDGE:
                inside.add(_as_compared(line))
            elif len(line.text) <= 60 and _PAGE_NUMBER.match(line.text):
                dropped.add((line.page, line.row))
            else:
                text = _as_compared(line)
                if from_top < _EDGE:
                    places[text, from_top].append(line)
                if from_bottom >= -_EDGE:
                    places[text, from_bottom].append(line)
    for (text, _), lines in places.items():
        if len(_WORDS.findall(text)) < 2:
            continue
        # The name of a section is printed only on its own pages; the first one may be the heading itself.
        if _HEADING.match(text):
            if len(lines) >= 2:
                dropped.update((x.page, x.row) for x in lines[0 if text in inside else 1:])
        elif len(lines) >= max(2, 0.4 * len(pages)):
            dropped.update((x.page, x.row) for x in lines)
    return dropped


def _crosses_columns(text: str) -> bool:
    """Words on both sides of a gap, which is how Kadi writes a row that crosses two columns. A table with short cells is not one."""
    cells = re.split(r"[ \t]{2,}", _MARKER.sub("", text[:400]))
    return sum(len(_WORDS.findall(c)) >= 3 for c in cells) >= 2


def read_lines(pages: Sequence[PolicyPage]) -> Tuple[List[Line], Set[int]]:
    """(lines in reading order, pages whose two columns were read across)."""
    by_page = _lines(pages)
    dropped = _page_furniture(by_page)
    kept = [line for rows in by_page for line in rows if (line.page, line.row) not in dropped]
    mixed = set()
    for index, rows in enumerate(by_page):
        across = sum(_crosses_columns(line.text) for line in rows)
        if across >= 5 and across >= 0.4 * len(rows):
            mixed.add(index)
    return kept, mixed
