"""
Kadi — rebuilding the visual rows of a page from positioned text.

A PDF text layer and OCR both return a table one cell at a time. Billing rules read one
line at a time, so cells that share a visual row are put back on one line, left to right.

Limit: text set side by side in two columns of prose is joined across the columns too.
"""

import math
import statistics
from typing import Iterable, List, Sequence, Tuple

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
    return [_join(sorted(row, key=lambda c: c[1])) for row in rows]


def _join(cells: list) -> str:
    line = cells[0][3]
    for previous, cell in zip(cells, cells[1:]):
        wide = cell[4] - previous[5] > _COLUMN_GAP * min(previous[2], cell[2])
        line += ("  " if wide else " ") + cell[3]
    return line


def pdf_page_text(page, fallback: str) -> str:
    """A PDF page's text layer laid out as visual rows, or ``fallback`` without word boxes."""
    words = page.get_text("words")
    if not isinstance(words, list) or not words:
        return fallback
    boxes = [(((x0, y0), (x1, y0), (x1, y1), (x0, y1)), word) for x0, y0, x1, y1, word, *_ in words]
    return "\n".join(rows_from_boxes(boxes))
