"""
DaaviSetu: the finished information sheet is read back before anyone gets it (P4, ADR-069).

Each value must be found in the box beside its own label, letter for letter, inside the lines of that box. If one is not,
there is no PDF, and the person is told which field failed. The check looks at what is drawn: Hindi and Marathi text also
carries a hidden copy of its words, which would still be whole if a letter were missing on the paper.
"""

import re
from decimal import Decimal, InvalidOperation
from functools import lru_cache
from pathlib import Path
from typing import List, Literal, Optional, Sequence, Tuple

import uharfbuzz
from pydantic import BaseModel
from pypdf.errors import PyPdfError
from reportlab.pdfbase import pdfmetrics
from reportlab.platypus.doctemplate import LayoutError

import kadi.pdf_text
from daavisetu.drawn_text import DrawnPage, TextRun, read_pages
from daavisetu.generator import ClaimData, check_policy_limit, generate_preauth_pdf
from daavisetu.schema import FORM_SECTIONS as LABELS
from daavisetu.schema import LEFT_FOR_HOSPITAL_TEXT
from daavisetu.sheet_progress import HOSPITAL_FIELDS
from kadi.pdf_text import FONT, printable, register_fonts

Reason = Literal["cannot_be_printed", "too_long", "not_found", "cut_off"]
_EDGE = 0.75  # points: the width of a ruled line
# Joined glyphs are counted and measured, not read: a mark such as the anusvara has no width of its own.
_WIDTH_SLACK = 0.01
_NUMBER = re.compile(r"INR([\d,]{1,20}\.\d\d)")

Box = Tuple[float, float, float, float]  # left, bottom, right, top


class SheetProblem(BaseModel):
    field: str
    reason: Reason


class SheetCheckFailed(Exception):
    """The sheet did not read back as entered. Names the fields, never their values."""

    def __init__(self, problems: Sequence[SheetProblem]) -> None:
        self.problems = list(problems)
        super().__init__("; ".join(f"{p.field}: {p.reason}" for p in self.problems))


def _letters(text: str) -> str:
    """Without white space: a line break inside a long value loses nothing."""
    return "".join(text.split())


def _entered(data: ClaimData, name: str) -> str:
    value = getattr(data, name)
    return "" if value is None else str(value).strip()


def _prints(text: str) -> bool:
    register_fonts()
    known = pdfmetrics.getFont(FONT).face.charToGlyph
    return all(ord(ch) in known for ch in _letters(printable(text)))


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


def _drawn_in_full(run: TextRun) -> bool:
    if run.behind is None:
        return True
    count, width = _expected_glyphs(run.behind)
    return run.glyphs == count and abs(run.glyph_width - width) <= width * _WIDTH_SLACK


def _between(marks: Sequence[float], at: float) -> Optional[int]:
    return next((i for i in range(len(marks) - 1) if marks[i] - _EDGE <= at < marks[i + 1]), None)


def _box_beside(page: DrawnPage, label: str) -> Optional[Box]:
    """The box to the right of the one that holds ``label``, found from the ruled lines on the page."""
    run = next((r for r in page.runs if _letters(r.words) == _letters(label)), None)
    if run is None:
        return None
    left, _, baseline = run.pieces[0]
    upright = sorted({round(x0, 1) for x0, y0, x1, y1 in page.lines if abs(x0 - x1) < 0.1 and min(y0, y1) <= baseline <= max(y0, y1)})
    level = sorted({round(y0, 1) for x0, y0, x1, y1 in page.lines if abs(y0 - y1) < 0.1 and min(x0, x1) <= left <= max(x0, x1)})
    column, row = _between(upright, left), _between(level, baseline)
    if column is None or row is None or column + 2 >= len(upright):
        return None
    return upright[column + 1], level[row], upright[column + 2], level[row + 1]


def _starts_in(run: TextRun, box: Box) -> bool:
    left, _, baseline = run.pieces[0]
    return box[0] - _EDGE <= left < box[2] and box[1] - _EDGE <= baseline <= box[3] + _EDGE


def _stays_in(run: TextRun, box: Box, page: DrawnPage) -> bool:
    return all(
        box[0] - _EDGE <= left and right <= min(box[2], page.width) + _EDGE and max(box[1], 0) <= baseline <= min(box[3], page.height)
        for left, right, baseline in run.pieces
    )


def _same_amount(found: str, entered: str) -> bool:
    match = _NUMBER.fullmatch(_letters(found))
    try:
        return bool(match) and Decimal(match.group(1).replace(",", "")) == Decimal(entered)
    except InvalidOperation:
        return False


def _field_problem(pages: Sequence[DrawnPage], name: str, entered: str) -> Optional[Reason]:
    if not entered and name not in HOSPITAL_FIELDS:
        return "not_found"
    if not _prints(entered):
        return "cannot_be_printed"
    for page in pages:
        box = _box_beside(page, LABELS[name])
        if box is None:
            continue
        runs = [r for r in page.runs if _starts_in(r, box)]
        found = " ".join(r.words for r in runs)
        if not entered:
            same = _letters(found) == _letters(LEFT_FOR_HOSPITAL_TEXT)
        elif name == "estimated_cost":
            same = _same_amount(found, entered)
        else:
            same = _letters(found) == _letters(printable(entered))
        if not same or not all(_drawn_in_full(r) for r in runs):
            return "not_found"
        return None if all(_stays_in(r, box, page) for r in runs) else "cut_off"
    return "not_found"


def sheet_problems(pdf: bytes, data: ClaimData) -> List[SheetProblem]:
    """Every field of ``data`` that does not read back from ``pdf``. Empty when the sheet is good."""
    try:
        pages = read_pages(pdf)
    except (PyPdfError, ValueError, KeyError, IndexError, TypeError, AttributeError, OSError):
        pages = []
    problems = [
        SheetProblem(field=name, reason=reason)
        for name in LABELS
        if (reason := _field_problem(pages, name, _entered(data, name)))
    ]
    limit = check_policy_limit(data.estimated_cost, data.sum_insured)
    if limit and limit.exceeds_limit:
        printed = _letters(" ".join(r.words for page in pages for r in page.runs))
        if _letters(f"₹{data.sum_insured:,.2f}") not in printed:
            problems.append(SheetProblem(field="sum_insured", reason="not_found"))
    return problems


def checked_sheet(claim_id: str, data: ClaimData) -> bytes:
    """The sheet as a PDF that was read back, or SheetCheckFailed. The only way a sheet should reach a person."""
    unprintable = [SheetProblem(field=n, reason="cannot_be_printed") for n in LABELS if not _prints(_entered(data, n))]
    if unprintable:
        raise SheetCheckFailed(unprintable)
    try:
        pdf = generate_preauth_pdf(claim_id=claim_id, claim_input=data)
    except LayoutError:
        longest = max(LABELS, key=lambda n: len(_entered(data, n)))
        raise SheetCheckFailed([SheetProblem(field=longest, reason="too_long")]) from None
    problems = sheet_problems(pdf, data)
    if problems:
        raise SheetCheckFailed(problems)
    return pdf
