"""
DaaviSetu: the finished information sheet is read back before anyone gets it (P4, ADR-069).

Each value must be found in the box beside its own label, letter for letter, inside the lines of that box. If one is not,
there is no PDF, and the person is told which field failed. The check looks at what is drawn: Hindi and Marathi text also
carries a hidden copy of its words, which would still be whole if a letter were missing on the paper.
"""

import re
from decimal import Decimal, InvalidOperation
from typing import List, Literal, Optional, Sequence

from pydantic import BaseModel
from pypdf.errors import PyPdfError
from reportlab.platypus.doctemplate import LayoutError

from daavisetu.drawn_boxes import drawn_in_full, letters, prints, rows_beside, runs_in, stays_in
from daavisetu.drawn_text import DrawnPage, read_pages
from daavisetu.generator import ClaimData, check_policy_limit, generate_preauth_pdf
from daavisetu.schema import FORM_SECTIONS as LABELS
from daavisetu.schema import LEFT_FOR_HOSPITAL_TEXT
from daavisetu.sheet_progress import HOSPITAL_FIELDS
from kadi.pdf_text import printable

Reason = Literal["cannot_be_printed", "too_long", "not_found", "cut_off"]
_NUMBER = re.compile(r"INR([\d,]{1,20}\.\d\d)")


class SheetProblem(BaseModel):
    field: str
    reason: Reason


class SheetCheckFailed(Exception):
    """The sheet did not read back as entered. Names the fields, never their values."""

    def __init__(self, problems: Sequence[SheetProblem]) -> None:
        self.problems = list(problems)
        super().__init__("; ".join(f"{p.field}: {p.reason}" for p in self.problems))


def _entered(data: ClaimData, name: str) -> str:
    value = getattr(data, name)
    return "" if value is None else str(value).strip()


def _same_amount(found: str, entered: str) -> bool:
    match = _NUMBER.fullmatch(letters(found))
    try:
        return bool(match) and Decimal(match.group(1).replace(",", "")) == Decimal(entered)
    except InvalidOperation:
        return False


def _field_problem(pages: Sequence[DrawnPage], name: str, entered: str) -> Optional[Reason]:
    if not entered and name not in HOSPITAL_FIELDS:
        return "not_found"
    if not prints(entered):
        return "cannot_be_printed"
    for page in pages:
        boxes = next(rows_beside(page, LABELS[name]), None)
        if boxes is None:
            continue
        box = boxes[0]
        runs = runs_in(page, box)
        found = " ".join(r.words for r in runs)
        if not entered:
            same = letters(found) == letters(LEFT_FOR_HOSPITAL_TEXT)
        elif name == "estimated_cost":
            same = _same_amount(found, entered)
        else:
            same = letters(found) == letters(printable(entered))
        if not same or not all(drawn_in_full(r) for r in runs):
            return "not_found"
        return None if all(stays_in(r, box, page) for r in runs) else "cut_off"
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
        printed = letters(" ".join(r.words for page in pages for r in page.runs))
        if letters(f"₹{data.sum_insured:,.2f}") not in printed:
            problems.append(SheetProblem(field="sum_insured", reason="not_found"))
    return problems


def checked_sheet(claim_id: str, data: ClaimData) -> bytes:
    """The sheet as a PDF that was read back, or SheetCheckFailed. The only way a sheet should reach a person."""
    unprintable = [SheetProblem(field=n, reason="cannot_be_printed") for n in LABELS if not prints(_entered(data, n))]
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
