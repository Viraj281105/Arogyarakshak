"""How far a clause reaches, the items inside it, and its text as slices of the pages."""

import re
from dataclasses import dataclass, field
from functools import cached_property
from typing import Dict, Iterator, List, Optional, Sequence, Set, Tuple

from kadi.policy_document.models import MAX_CLAUSE_CHARS, ClausePassage
from kadi.policy_document.outline import Marker, out_of_order, read_markers
from kadi.policy_document.pages import Line, PolicyPage, read_lines
from kadi.policy_document.words import roman, to_roman

_LONG_REST = 25  # lines

@dataclass(frozen=True)
class Span:
    """Lines ``first`` to ``last`` (not included) of a clause that starts at ``marker``."""

    marker: Marker
    last: int
    end_unsure: bool = False


@dataclass
class Outline:
    pages: Sequence[PolicyPage] = field(repr=False)
    lines: List[Line] = field(repr=False)
    markers: List[Marker] = field(repr=False)
    mixed: Set[int]  # pages whose columns were not read one after the other

    @cached_property
    def _places(self) -> dict:
        return {m.at: k for k, m in enumerate(self.markers)}

    @cached_property
    def parents(self) -> List[Optional[Marker]]:
        """For each marker the clause or section it stands in: the nearest part, or number that its own number begins with, before it.
        Worked out once, in one pass, because a policy can repeat one heading many thousand times."""
        found: List[Optional[Marker]] = []
        part: Optional[Marker] = None
        numbers: Dict[Tuple[str, ...], Marker] = {}  # the last of each number since that part
        for marker in self.markers:
            if marker.kind == "part":
                found.append(None)
                part, numbers = marker, {}
                continue
            around = [numbers[marker.key[:n]] for n in range(len(marker.key)) if marker.key[:n] in numbers]
            found.append(max(around, key=lambda m: m.at) if around else part)
            if marker.kind == "number":
                numbers[marker.key] = marker
        return found

    def place(self, marker: Marker) -> int:
        return self._places[marker.at]


def read_outline(pages: Sequence[PolicyPage]) -> Outline:
    lines, mixed = read_lines(pages)
    markers = read_markers(lines)
    return Outline(pages, lines, markers, mixed | out_of_order(markers, lines))


def _opens_a_list(outline: Outline, marker: Marker, heading: Marker) -> bool:
    """"1." belongs to the clause when the line before it is the heading or ends in a colon."""
    before = outline.lines[marker.at - 1]
    return marker.at - 1 == heading.at or before.text.endswith((":", "-", "–")) or _end_of_heading(outline, heading) == marker.at - 1


def _end_of_heading(outline: Outline, marker: Marker) -> int:
    at = marker.at
    while at + 1 < len(outline.lines) and outline.lines[at + 1].page == outline.lines[at].page and outline.lines[at + 1].start < marker.heading[1]:
        at += 1
    return at


def _comes_again(outline: Outline, place: int, number: int) -> bool:
    """Whether the same whole number starts a line once more before the numbering starts again."""
    for marker in outline.markers[place + 1:]:
        if marker.kind == "part" or (marker.whole_number and marker.key == ("1",)):
            return False
        if marker.whole_number and int(marker.key[0]) == number:
            return True
    return False


def span_of(outline: Outline, marker: Marker) -> Span:
    """The clause as far as it can be followed. It stops, unsure, before a page without text."""
    span = _to_the_next(outline, marker)
    for at in range(marker.at + 1, span.last):
        if outline.lines[at].page - outline.lines[at - 1].page > 1:
            return Span(marker, at, True)
    return span


def _to_the_next(outline: Outline, marker: Marker) -> Span:
    """The clause up to the next one of its level. ``end_unsure`` when a list inside it and the next clause look the same."""
    def ends(at: Marker, unsure: bool = False) -> Span:
        return Span(marker, at.at, unsure)

    lead = int(marker.key[0]) if marker.kind == "number" and marker.key[0].isdigit() else None
    counted = 0  # the last number of a list inside the clause
    heading = marker
    place = outline.place(marker)
    for k in range(place + 1, len(outline.markers)):
        other = outline.markers[k]
        if other.kind == "part":
            return ends(other, marker.kind == "part" and other.style != marker.style)
        if marker.kind == "part" or other.kind == "item":
            continue
        if other.kind == "capitals":  # a heading without a number: most likely another subject
            return ends(other, True)
        if other.kind == "code":
            if marker.kind == "code":
                return ends(other)
            continue
        if not other.whole_number:
            if marker.kind == "number" and len(other.key) > len(marker.key) and other.key[: len(marker.key)] == marker.key:
                heading, counted = other, 0
                continue
            return ends(other, marker.kind == "number" and _numeric(other.key) < _numeric(marker.key))
        number = int(other.key[0])
        if number == counted + 1 and (counted or _opens_a_list(outline, other, heading)):
            if lead is None or number != lead + 1 or _comes_again(outline, k, number):
                counted = number
                continue
            return ends(other, True)
        return ends(other, lead is None or number <= lead or (counted > 0 and number != lead + 1))
    # Nothing starts after it. A long rest may be an annexure and not the clause.
    return Span(marker, len(outline.lines), marker.kind != "part" and len(outline.lines) - outline.markers[-1].at > _LONG_REST)


def _numeric(key: Tuple[str, ...]) -> Tuple[int, ...]:
    return tuple(int(k) if k.isdigit() else 0 for k in key)


def _following(label: str) -> Set[str]:
    """What the next item of the list may be called: "b" -> c, "ii" -> iii, "i" -> j or ii."""
    if label.isdigit():
        return {str(int(label) + 1)}
    names = {to_roman(roman(label) + 1)} if roman(label) else set()  # type: ignore[operator]
    if len(label) == 1 and "a" <= label < "z":
        names.add(chr(ord(label) + 1))
    return names


def items_in(outline: Outline, span: Span, label: str) -> Iterator[Span]:
    """The items called ``label`` inside a clause, one at a time: each one is followed to its end only when it is asked for."""
    first = outline.place(span.marker) + 1
    inside: List[Marker] = []
    for marker in outline.markers[first:]:
        if marker.at >= span.last:
            break
        inside.append(marker)
    for k, marker in enumerate(inside):
        if marker.key != (label,) or not (marker.kind == "item" or marker.whole_number):
            continue
        after = _following(label)
        last, unsure = span.last, span.end_unsure
        for other in inside[k + 1:]:
            same_style = other.style == marker.style and other.kind == marker.kind
            next_item = same_style and (other.key[0] in after or bool(re.match(r"[\u0900-\u097F]", label)))
            if next_item or (other.kind == "number" and not other.whole_number):
                last, unsure = other.at, False
                break
        yield Span(marker, last, unsure)


def _cut(text: str, room: int) -> str:
    end = text.rfind(" ", 0, room)
    return text[: end if end > 0 else room]


def passages_of(outline: Outline, span: Span) -> Tuple[List[ClausePassage], bool]:
    """(slices of the pages, whether the clause was too long to give whole). Lines left out as headers split a slice in two."""
    pieces: List[Tuple[int, int, int, int]] = []  # page, last row, start, end
    left, cut_short = MAX_CLAUSE_CHARS, False
    for at in range(span.marker.at, span.last):
        line = outline.lines[at]
        start = span.marker.start if at == span.marker.at else line.start
        joins = bool(pieces) and pieces[-1][0] == line.page and pieces[-1][1] == line.row - 1
        length = line.end - (pieces[-1][3] if joins else start)
        if length > left:
            cut_short = True
            if not pieces:
                text = outline.pages[line.page].text[start:line.end]
                pieces.append((line.page, line.row, start, start + len(_cut(text, left))))
            break
        left -= length
        pieces[-1 if joins else len(pieces):] = [(line.page, line.row, pieces[-1][2] if joins else start, line.end)]
    return [ClausePassage(page=outline.pages[p].number, text=outline.pages[p].text[a:b].strip()) for p, _, a, b in pieces], cut_short


def heading_of(outline: Outline, marker: Marker) -> str:
    start, end = marker.heading
    return outline.pages[outline.lines[marker.at].page].text[start:end].strip()


def parent_of(outline: Outline, marker: Marker) -> Optional[Marker]:
    """The clause or section a numbered clause stands in."""
    return outline.parents[outline.place(marker)]
