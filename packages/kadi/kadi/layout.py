"""
Kadi — rebuilding the visual rows of a page from positioned text.

A PDF text layer and OCR both return a table one cell at a time. Billing rules read one
line at a time, so cells that share a visual row are put back on one line, left to right.
Two lists of charges printed side by side are read one after the other (ADR-051).

Limits: two columns of prose are still joined across the columns, and so are two lists
without a heading over each of them.
"""

import itertools
import math
import os
import re
import statistics
from typing import Iterable, List, Optional, Sequence, Tuple

from kadi.line_items import is_summary_line, names_a_section_total

# (four corners clockwise from top-left, text)
Box = Tuple[Sequence[Sequence[float]], str]

# Two boxes are on one row when their centres are closer than this share of a box height.
_SAME_ROW = 0.55
# A gap wider than this share of a box height separates columns. It is written as two
# spaces, which is what the redaction labels read as "value follows" (kadi/privacy).
_COLUMN_GAP = 1.0


def _slope(boxes: List[Box]) -> float:
    """The page's skew as rise per unit of width, from boxes wide enough to measure it."""
    slopes = []
    for quad, _ in boxes:
        (x0, y0), (x1, y1) = quad[0], quad[1]
        height = math.dist(quad[0], quad[3])
        if x1 - x0 >= 3 * height > 0:
            slopes.append((y1 - y0) / (x1 - x0))
    return statistics.median(slopes) if slopes else 0.0


def rows_from_boxes(boxes: Iterable[Box]) -> List[str]:
    """The page's lines, top to bottom, each joined left to right."""
    boxes = list(boxes)
    slope = _slope(boxes)
    placed = []
    for quad, text in boxes:
        x = sum(p[0] for p in quad) / 4
        left = min(p[0] for p in quad)
        right = max(p[0] for p in quad)
        y = sum(p[1] for p in quad) / 4
        height = math.dist(quad[0], quad[3])
        placed.append((y - x * slope, x, height, str(text), left, right))
    placed.sort()

    rows: List[list] = []
    for y, x, height, text, left, right in placed:
        if rows:
            last_y, _, last_height = rows[-1][-1][:3]
            if y - last_y <= _SAME_ROW * min(height, last_height):
                rows[-1].append((y, x, height, text, left, right))
                continue
        rows.append([(y, x, height, text, left, right)])
    return _in_reading_order([_cells(sorted(row, key=lambda c: c[1])) for row in rows])


Cell = Tuple[float, float, str]  # left, right, text


def _cells(words: list) -> List[Cell]:
    """The words of a row as table cells: words closer than a column gap belong together."""
    groups = [[words[0]]]
    for previous, word in zip(words, words[1:]):
        if word[4] - previous[5] > _COLUMN_GAP * min(previous[2], word[2]):
            groups.append([word])
        else:
            groups[-1].append(word)
    return [(group[0][4], max(w[5] for w in group), " ".join(w[3] for w in group)) for group in groups]


def _join(cells: List[Cell]) -> str:
    return "  ".join(text for _, _, text in cells)


# --- Two lists side by side --------------------------------------------------------
# Only the heading can tell two lists from one table with words in its middle (the maker of a medicine, a doctor, a
# remark): over two lists the item column is named twice. Without such a heading the page is left as it is.
_ITEM_WORDS = {
    "description", "particular", "item", "service", "name", "detail", "investigation", "test", "procedure", "medicine", "charge",
    "विवरण", "तपशील",
}
_LEAD_WORDS = {"s", "sr", "sl", "no", "#", "serial", "date", "code", "क्र", "अ", "क्रमांक", "दिनांक", "तारीख"}
_AMOUNT_WORDS = {
    "amount", "amt", "rs", "₹", "inr", "total", "charge", "charges", "price", "rate", "value", "cost", "fee", "fees",
    "रक्कम", "राशि", "राशी", "रुपये", "रु", "शुल्क", "एकूण", "कुल", "दर",
}
_BESIDE_AMOUNT = {"net", "gross", "bill", "billed", "final", "unit", "in"}
_HEADING_WORD = re.compile(r"[\w₹#\u0900-\u097f]+")
_MONEY = re.compile(r"^(?:₹|rs\.?|inr)?\s*\d[\d,. ]*(?:/-|/=|-)?$", re.IGNORECASE)
_WORD = re.compile(r"[^\W\d_]{2,}|[\u0900-\u0963]{2,}")
_NO_AMOUNT = {"", "nil", "free", "included", "incl", "na", "n/a", "nc"}  # written where an amount would stand
_TOTAL = re.compile(r"^\W*(?:(?:sub|grand|net)\W*)?total\W*\w?\W*$", re.IGNORECASE)
_LEAST_ROWS = 3  # rows that must show a charge in every list
_LONGEST_HEADING = 40  # letters in one cell
_MOST_CELLS = 40  # in a heading, and in a row that helps to find the gutter
_ROWS_FOR_GUTTER = 40


def _item_word(word: str) -> Optional[str]:
    """The item heading a word stands for, allowing one wrong, missing or extra letter in a long word."""
    for known in (word, word[:-1] if word.endswith("s") else word):
        if known in _ITEM_WORDS:
            return known
        for other in _ITEM_WORDS if len(known) >= 6 else ():
            if abs(len(known) - len(other)) <= 1:
                same = len(os.path.commonprefix([known, other]))
                same += len(os.path.commonprefix([known[same:][::-1], other[same:][::-1]]))
                if max(len(known), len(other)) - same <= 1:
                    return other
    return None


def _heading_words(cell: Cell) -> List[str]:
    return _HEADING_WORD.findall(cell[2].lower()) if len(cell[2]) <= _LONGEST_HEADING else []


def _item_heading(cell: Cell) -> Optional[str]:
    """``"item name"`` for "Item Name" or "Sr. Item Name", None for any other heading."""
    words = _heading_words(cell)
    while words and words[0] in _LEAD_WORDS:
        words = words[1:]
    names = [_item_word(w) for w in words if w != "of"]
    if not names or None in names or ("charge" in names and names != ["charge"] and "of" not in words):
        return None  # "Service Charges" is an amount
    return " ".join(names)


def _is_lead_heading(cell: Cell) -> bool:
    """Whether the column may stand before the item: "S.No", "Date", "Item Code"."""
    words = _heading_words(cell)
    return bool(words) and words[-1] in _LEAD_WORDS and all(w in _LEAD_WORDS or w in _ITEM_WORDS for w in words)


def _is_amount_heading(cell: Cell) -> bool:
    words = _heading_words(cell)
    return any(w in _AMOUNT_WORDS for w in words) and all(w in _AMOUNT_WORDS or w in _BESIDE_AMOUNT for w in words)


def _is_heading(row: List[Cell]) -> bool:
    """Whether a row can name the columns of a table: words only, and an amount or at least three columns."""
    if len(row) < 2 or any(_MONEY.match(c[2]) for c in row):
        return False
    return any(map(_is_amount_heading, row)) or sum(not re.search(r"\d", c[2]) and c[2].strip(" .-()").lower() not in _NO_AMOUNT for c in row) >= 3


def _lists_in(heading: List[Cell]) -> List[List[Cell]]:
    """The heading cut into one part for each list, or nothing when it does not name the item column again."""
    if not 4 <= len(heading) <= _MOST_CELLS or not _is_heading(heading) or not _is_amount_heading(heading[-1]):
        return []
    items = [(i, name) for i, name in enumerate(map(_item_heading, heading)) if name]
    if any(name != "charge" for _, name in items):  # beside another item heading, "Charges" is an amount
        items = [(i, name) for i, name in items if name != "charge"]
    if len(items) < 2 or len({name for _, name in items}) > 1:
        return []
    starts = []
    for i, _ in items:
        while i and _is_lead_heading(heading[i - 1]):
            i -= 1
        starts.append(i)
    ends = [*starts[1:], len(heading)]
    if starts[0] or not all(_is_amount_heading(heading[end - 1]) and end - 1 > i for end, (i, _) in zip(ends, items)):
        return []
    return [heading[start:end] for start, end in zip(starts, ends)]


def _is_charge(cells: List[Cell], amount: Cell) -> bool:
    """A name and one figure under the ``amount`` heading, and nothing behind it."""
    return (
        len(cells) >= 2 and bool(_MONEY.match(cells[-1][2])) and cells[-1][1] > amount[0]
        and (cells[-2][0] + cells[-2][1]) / 2 <= amount[0] and any(map(_is_name, cells[:-1]))
    )


def _is_name(cell: Cell) -> bool:
    return bool(_WORD.search(cell[2])) and not _MONEY.match(cell[2]) and cell[2].strip(" .:").lower() not in ("rs", "inr")


def _is_total(cells: List[Cell]) -> bool:
    name = re.sub(r"[\d,./\-₹ ]+$", "", " ".join(c[2] for c in cells[:6])[:120])
    return bool(_TOTAL.match(name)) or is_summary_line(name) or ("total" in name.lower() and names_a_section_total(name))


def _split(cells: List[Cell], gutters: List[float]) -> Optional[List[List[Cell]]]:
    """The cells of each list, or None when one lies across a gutter."""
    parts: List[List[Cell]] = [[] for _ in range(len(gutters) + 1)]
    for cell in cells:
        if any(cell[0] < x < cell[1] for x in gutters):
            return None
        parts[sum(x <= cell[0] for x in gutters)].append(cell)
    return parts


def _gutter(rows: List[List[Cell]], amount: Cell, following: Cell) -> Optional[float]:
    """Where to cut between the heading ``amount`` of one list and the first heading of the ``following`` one: behind the
    amounts and before anything else, so that a serial number stays with its name."""
    rows = [row for row in rows if len(row) <= _MOST_CELLS]
    tried = []
    for row in rows:
        behind = next((k for k, c in enumerate(row) if c[1] > amount[0] and _MONEY.match(c[2])), len(row))
        if behind + 1 < len(row):
            left, right = max(row[behind][1], amount[1]), min(row[behind + 1][0], following[0])
            if left < right:
                tried.append((left + right) / 2)
    return min(tried, key=lambda x: (sum(_split(row, [x]) is None for row in rows), x), default=None)


def _side_by_side(rows: List[List[Cell]], at: int) -> Optional[Tuple[List[str], int]]:
    """``(lines, next row)`` when row ``at`` is the heading of lists that stand side by side."""
    lists = _lists_in(rows[at])
    if not lists:
        return None
    near = list(itertools.takewhile(lambda row: not _is_heading(row), rows[at + 1:at + 1 + _ROWS_FOR_GUTTER]))
    gutters = [_gutter(near, one[-1], other[0]) for one, other in zip(lists, lists[1:])]
    if None in gutters:
        return None
    body: list = []  # for each row its lists, or None when it does not fit them
    charges = last = 0
    after_total = False
    for i in range(at + 1, len(rows)):
        if _is_heading(rows[i]):
            break
        parts = _split(rows[i], gutters)
        found = [_is_charge(part, one[-1]) for part, one in zip(parts, lists)] if parts else []
        # "Net Payable" on one side and only its figure on the other is one line.
        if not parts or (not any(found) and any(part and not any(map(_is_name, part)) for part in parts)):
            if (body and body[-1] is None) or _is_total(rows[i]):
                break
            body.append(None)
            continue
        body.append(parts)
        totals = [_is_total(part) for part in parts]
        if any(totals):
            # The total of one list may stand beside a charge of the other. It belongs to the lists only if they go on below.
            if not any(f and not t for f, t in zip(found, totals)):
                break
            after_total = True
        elif all(found):
            after_total = False
            last = len(body)
            # The same names on both sides compare two prices of one charge.
            charges += len({_join(part[:-1]).lower() for part in parts}) > 1
        elif any(found) and not after_total:
            last = len(body)
    if charges < _LEAST_ROWS or 2 * body[:last].count(None) > charges:
        return None
    columns = [[_join(one)] for one in lists]
    for row, parts in zip(rows[at + 1:], body[:last]):
        if parts is None:  # a line across the lists, such as a remark
            columns[0].append(_join(row))
            continue
        for column, part in zip(columns, parts):
            if part:
                column.append(_join(part))
    return [line for column in columns for line in column], at + 1 + last


def _in_reading_order(rows: List[List[Cell]]) -> List[str]:
    lines: List[str] = []
    at = 0
    while at < len(rows):
        found = _side_by_side(rows, at)
        if found:
            lines += found[0]
            at = found[1]
        else:
            lines.append(_join(rows[at]))
            at += 1
    return lines


def pdf_page_text(page, fallback: str) -> str:
    """A PDF page's text layer laid out as visual rows, or ``fallback`` without word boxes."""
    words = page.get_text("words")
    if not isinstance(words, list) or not words:
        return fallback
    boxes = [(((x0, y0), (x1, y0), (x1, y1), (x0, y1)), word) for x0, y0, x1, y1, word, *_ in words]
    return "\n".join(rows_from_boxes(boxes))
