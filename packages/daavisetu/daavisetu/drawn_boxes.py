"""Finds a box on a finished PDF by its ruled lines, and checks that a value is drawn in it whole (P4, ADR-069, ADR-074)."""

from functools import lru_cache
from pathlib import Path
from typing import Iterator, List, Optional, Sequence, Tuple

import uharfbuzz
from reportlab.pdfbase import pdfmetrics

import kadi.pdf_text
from daavisetu.drawn_text import DrawnPage, TextRun
from kadi.pdf_text import FONT, printable, register_fonts

_EDGE = 0.75  # points: the width of a ruled line
# Joined glyphs are counted and measured, not read: a mark such as the anusvara has no width of its own.
_WIDTH_SLACK = 0.01

Box = Tuple[float, float, float, float]  # left, bottom, right, top


def letters(text: str) -> str:
    """Without white space: a line break inside a long value loses nothing."""
    return "".join(text.split())


def prints(text: str) -> bool:
    register_fonts()
    known = pdfmetrics.getFont(FONT).face.charToGlyph
    return all(ord(ch) in known for ch in letters(printable(text)))


@lru_cache(maxsize=1)
def _shaper() -> Tuple[uharfbuzz.Font, float]:
    path = Path(kadi.pdf_text.__file__).parent / "fonts" / f"{FONT}-Regular.ttf"
    face = uharfbuzz.Face(path.read_bytes())
    return uharfbuzz.Font(face), 1000 / face.upem


def _expected_glyphs(words: str) -> Tuple[int, float]:
    """How many glyphs the words need, and how wide they are together."""
    font, scale = _shaper()
    count, width = 0, 0
    for word in words.split():
        buffer = uharfbuzz.Buffer()
        buffer.add_str(word)
        buffer.guess_segment_properties()
        uharfbuzz.shape(font, buffer)
        count += len(buffer.glyph_infos)
        width += sum(p.x_advance for p in buffer.glyph_positions)
    return count, width * scale


def drawn_in_full(run: TextRun) -> bool:
    if run.behind is None:
        return True
    count, width = _expected_glyphs(run.behind)
    return run.glyphs == count and abs(run.glyph_width - width) <= width * _WIDTH_SLACK


def _between(marks: Sequence[float], at: float) -> Optional[int]:
    return next((i for i in range(len(marks) - 1) if marks[i] - _EDGE <= at < marks[i + 1]), None)


def rows_beside(page: DrawnPage, words: str, count: int = 1) -> Iterator[List[Box]]:
    """For each place on the page where a box holds just ``words``: the ``count`` boxes to the right of it, found from the
    ruled lines. A value a person typed can be the same as a printed word, so there can be more than one place."""
    for run in page.runs:
        if letters(run.words) != letters(words):
            continue
        left, _, baseline = run.pieces[0]
        upright = sorted({round(x0, 1) for x0, y0, x1, y1 in page.lines if abs(x0 - x1) < 0.1 and min(y0, y1) <= baseline <= max(y0, y1)})
        level = sorted({round(y0, 1) for x0, y0, x1, y1 in page.lines if abs(y0 - y1) < 0.1 and min(x0, x1) <= left <= max(x0, x1)})
        column, row = _between(upright, left), _between(level, baseline)
        if column is not None and row is not None and column + 1 + count < len(upright):
            yield [(upright[column + n], level[row], upright[column + n + 1], level[row + 1]) for n in range(1, count + 1)]


def runs_in(page: DrawnPage, box: Box) -> List[TextRun]:
    """The text that starts in ``box``."""
    return [r for r in page.runs if box[0] - _EDGE <= r.pieces[0][0] < box[2] and box[1] - _EDGE <= r.pieces[0][2] <= box[3] + _EDGE]


def words_in(page: DrawnPage, box: Box) -> str:
    return " ".join(r.words for r in runs_in(page, box))


def stays_in(run: TextRun, box: Box, page: DrawnPage) -> bool:
    return all(
        box[0] - _EDGE <= left and right <= min(box[2], page.width) + _EDGE and max(box[1], 0) <= baseline <= min(box[3], page.height)
        for left, right, baseline in run.pieces
    )
