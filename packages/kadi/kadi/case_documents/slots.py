"""
Where a form prints the value of a label (ADR-077).

A printed form writes "Label : value", or puts the label and the value in two cells of a row, or in a heading row with the values
below, or puts the value on the next line. ``slots`` returns those places. A label counts only at the start of a cell, so "sum insured"
inside a sentence, or as part of a longer label ("Restore of sum insured"), is not one.
"""

import re
from dataclasses import dataclass
from typing import Iterator, List, Optional, Tuple

_GAP = re.compile(r"[ \t]{2,}|\t|[ \t]*\|[ \t]*")
_LEAD = re.compile(r"[ \t|]*(?:(?:\(?(?:\d{1,2}|[a-zA-Z]|[ivx]{1,4})[.)]|[-•*·▪●►>#])[ \t]*)?")
_NOTE = re.compile(r"[ \t]*\([^()\n]{0,60}\)")
_SEPARATOR = re.compile(r"[ \t]*(?:\.{2,}|[:：=\-–—])[ \t]*(?:[:\-–|][ \t]*)?")
_OTHER_LABEL = re.compile(r"(?:^|[ \t]{2,}|\t|\|)[^\W\d_][^:：\n|]{1,40}[:：]")
_MAX_TABLE_ROWS = 12
_MAX_LINE = 600


@dataclass(frozen=True)
class Slot:
    label_start: int
    label: str
    note: str  # what stands in brackets after the label: "(Rs. in lakhs)"
    start: int  # of the value
    end: int
    marked: bool  # a colon, a gap or a new cell separates label and value


@dataclass(frozen=True)
class Row:
    start: int
    end: int


def rows(text: str) -> List[Row]:
    """The lines that hold something."""
    out, at = [], 0
    for line in text.split("\n"):
        if line.strip():
            out.append(Row(at, at + len(line)))
        at += len(line) + 1
    return out


def cells(text: str, row: Row) -> List[Tuple[int, int]]:
    """The cells of a line: parts with two spaces, a tab or a bar between them."""
    out, at = [], row.start
    end = min(row.end, row.start + _MAX_LINE)
    for gap in _GAP.finditer(text, row.start, end):
        if text[at:gap.start()].strip():
            out.append((at, gap.start()))
        at = gap.end()
    if text[at:end].strip():
        out.append((at, end))
    return [(a + len(text[a:b]) - len(text[a:b].lstrip()), a + len(text[a:b].rstrip())) for a, b in out]


def _starts_a_cell(text: str, row: Row, at: int) -> bool:
    before = text[row.start:at]
    if _LEAD.fullmatch(before):
        return True
    return bool(re.search(r"(?:[ \t]{2,}|\t|\|[ \t]*)(?:[-•*(][ \t]*)?$", before[-12:]))


def _follows_a_value(text: str, row: Row, at: int) -> bool:
    """ "Admitted: 12/03/2026 Discharged: 15/03/2026": the word before ends a value, it is not the first word of this label."""
    before = text[max(row.start, at - 80) : at]
    return bool(re.search(r"[:：].*(?:[0-9][^ \t]*|[,;.)])[ \t]+$", before))


def slots(text: str, label: "re.Pattern[str]", any_label: "re.Pattern[str]") -> Iterator[Slot]:
    """Every place where ``label`` has a value. ``any_label`` knows all labels of the form: a cell that is a label is not a value."""
    lines = rows(text)
    for index, row in enumerate(lines):
        end = min(row.end, row.start + _MAX_LINE)
        for m in label.finditer(text, row.start, end):
            note = _NOTE.match(text, m.end(), end)
            after = note.end() if note else m.end()
            after += text.startswith(".", after) and not text.startswith("..", after)  # "Policy No.: 12"
            separator = _SEPARATOR.match(text, after, end)
            colon = bool(separator and re.search(r"[:：]", separator.group()))
            if not (_starts_a_cell(text, row, m.start()) or colon and _follows_a_value(text, row, m.start())):
                continue
            gap = _GAP.match(text, after, end)
            at = separator.end() if separator else gap.end() if gap else after
            words = note.group().strip(" \t()") if note else ""

            def slot(start: int, stop: int, marked: bool) -> Slot:
                return Slot(m.start(), m.group(), words, start, stop, marked)

            if text[at:end].strip():
                at += len(text[at:end]) - len(text[at:end].lstrip())
                if not separator and gap and (any_label.match(text, at) or _is_a_heading_row(text, lines, index)):
                    yield from (slot(a, b, True) for a, b in _below(text, lines, index, m.start()))
                    continue
                if not separator and not gap and text[after : after + 1] not in (" ", "\t"):
                    continue  # the label goes on: "Policy Numbers"
                yield slot(at, _cell_end(text, at, end), bool(separator or gap))
            elif separator or not text[after:end].strip():
                yield from (slot(a, b, True) for a, b in _below(text, lines, index, m.start()))


def _is_a_heading_row(text: str, lines: List[Row], index: int) -> bool:
    """Three or more words side by side without a figure, over a row of as many cells with one."""
    row = lines[index]
    if index + 1 >= len(lines) or re.search(r"[0-9:：]", text[row.start : row.end]):
        return False
    below = lines[index + 1]
    here = len(cells(text, row))
    return here >= 3 and len(cells(text, below)) == here and bool(re.search(r"[0-9]", text[below.start : below.end]))


def _cell_end(text: str, at: int, end: int) -> int:
    gap = _GAP.search(text, at, end)
    stop = gap.start() if gap else end
    # "Admitted: 12/03/2026 Discharged: 15/03/2026" with one space between.
    inner = re.search(r"[ \t](?=[A-Z][A-Za-z./]*(?:[ \t][A-Za-z./]+){0,3}[ \t]?:(?!\d))", text[at:stop])
    return at + inner.start() if inner and inner.start() > 0 else stop


def _below(text: str, lines: List[Row], index: int, label_at: int) -> List[Tuple[int, int]]:
    """The value under a label: the same column of the rows below a heading row, or the whole next line."""
    heading = cells(text, lines[index])
    column = next((k for k, (a, b) in enumerate(heading) if a <= label_at < b), None)
    if column is None or index + 1 >= len(lines):
        return []
    if len(heading) == 1:
        below = lines[index + 1]
        found = cells(text, below)
        if not found or _OTHER_LABEL.search(text[below.start : below.end]):
            return []
        return [found[0]]
    out = []
    for row in lines[index + 1 : index + 1 + _MAX_TABLE_ROWS]:
        found = cells(text, row)
        if len(found) != len(heading):
            break
        out.append(found[column])
    return out


def whole_cell(text: str, slot: Slot) -> Optional[str]:
    value = text[slot.start : slot.end].strip(" \t|:")
    return value or None
