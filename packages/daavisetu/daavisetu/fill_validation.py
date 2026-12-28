"""
DaaviSetu — validation of a filled PDF before download (#82).

The issue asked for a "mock OCR parse" of the filled fields. A filled AcroForm is a
digitally generated PDF, so OCR would only re-read text we wrote ourselves. Instead this
module parses the filled file back (the machine read-back a downstream system would do)
and checks, field by field, the things that make a printed form unreadable or wrong:

errors (``passed`` becomes False):
  * ``missing_field``  — the template has no field with that name, so the value was dropped;
  * ``value_mismatch`` — the field holds something other than the value we wrote;
  * ``truncated``      — the field's /MaxLen is shorter than the value.
warnings (the value is in the file, but not whole on paper):
  * ``overflows_box``  — at the field's font size (or the smallest readable size, for
    auto-size fields) the text is wider than the box, so it will be clipped in print;
  * ``unprintable_characters`` — characters outside Latin-1 (e.g. Devanagari), which the
    standard PDF fonts used by most AcroForm templates cannot draw.

Width is estimated with Helvetica metrics, the usual AcroForm default; a template using
another font can differ slightly.
"""

from __future__ import annotations

import re
from typing import Dict, List, Literal, Optional, Tuple

from pydantic import BaseModel, Field
from pypdf import PdfReader
from reportlab.pdfbase.pdfmetrics import stringWidth

from daavisetu.form_filler import MalformedPdfError, _read_pdf

Status = Literal["ok", "missing_field", "value_mismatch", "truncated", "overflows_box", "unprintable_characters"]
ERROR_STATUSES = {"missing_field", "value_mismatch", "truncated"}

_DA_FONT = re.compile(r"/[^\s/]+\s+([\d.]+)\s+Tf")
_MULTILINE_FLAG = 1 << 12  # /Ff bit 13
_PADDING_PT = 4.0  # 2 pt inner margin either side, as viewers draw it


class FieldCheck(BaseModel):
    field_name: str
    status: Status
    severity: Literal["ok", "warning", "error"]
    detail: str = ""


class FillValidation(BaseModel):
    passed: bool = Field(..., description="False if any field has an error-level problem.")
    checks: List[FieldCheck]

    @property
    def problems(self) -> List[FieldCheck]:
        return [c for c in self.checks if c.status != "ok"]

    @property
    def unfit_fields(self) -> List[FieldCheck]:
        """Fields whose value would be wrong, cut off or unreadable on the printed form: such a file is not handed over.
        A form that has no such field at all is not one of them; the header names it."""
        return [c for c in self.problems if c.status != "missing_field"]

    @property
    def nothing_filled(self) -> bool:
        return bool(self.checks) and all(c.status == "missing_field" for c in self.checks)

    def header_value(self) -> str:
        """Short ASCII summary for an HTTP header, e.g. 'failed; missing_field=policy_number'."""
        problems = self.problems
        if not problems:
            return "passed"
        parts = "; ".join(f"{c.status}={c.field_name}" for c in problems)
        return ("failed; " if not self.passed else "warnings; ") + parts


def _widget_geometry(reader: PdfReader) -> Dict[str, Tuple[float, float, Optional[float], int, Optional[int]]]:
    """field name -> (box width, box height, font size or None for auto, field flags, /MaxLen)."""
    out: Dict[str, Tuple[float, float, Optional[float], int, Optional[int]]] = {}
    for page in reader.pages:
        for annot_ref in page.get("/Annots") or []:
            annot = annot_ref.get_object()
            if annot.get("/Subtype") != "/Widget":
                continue
            parent = annot.get("/Parent")
            parent = parent.get_object() if parent is not None else None
            name = annot.get("/T") or (parent.get("/T") if parent is not None else None)
            if name is None or str(name) in out:
                continue
            rect = [float(x) for x in annot.get("/Rect", [0, 0, 0, 0])]
            da = str(annot.get("/DA") or (parent.get("/DA") if parent is not None else "") or "")
            m = _DA_FONT.search(da)
            size = float(m.group(1)) if m else None
            flags = int(annot.get("/Ff") or (parent.get("/Ff") if parent is not None else 0) or 0)
            max_len = annot.get("/MaxLen")
            if max_len is None and parent is not None:
                max_len = parent.get("/MaxLen")
            out[str(name)] = (
                abs(rect[2] - rect[0]), abs(rect[3] - rect[1]), size or None, flags,
                int(max_len) if max_len is not None else None,
            )
    return out


def validate_filled_pdf(
    filled_bytes: bytes,
    expected_values: Dict[str, str],
    min_readable_font_pt: float = 6.0,
) -> FillValidation:
    """Checks that every expected value is present, intact and printable in ``filled_bytes``.

    Raises MalformedPdfError if the filled file itself cannot be parsed.
    """
    reader = _read_pdf(filled_bytes)
    fields = reader.get_fields() or {}
    geometry = _widget_geometry(reader)
    checks: List[FieldCheck] = []

    for name, expected in expected_values.items():
        expected = "" if expected is None else str(expected)
        field = fields.get(name)
        if field is None:
            checks.append(FieldCheck(field_name=name, status="missing_field", severity="error",
                                     detail="The template has no field with this name; the value was not written."))
            continue

        found = str(field.get("/V") or "")
        geo = geometry.get(name)
        max_len = field.get("/MaxLen")
        if max_len is None and geo is not None:
            max_len = geo[4]
        if max_len is not None and len(expected) > int(max_len):
            checks.append(FieldCheck(field_name=name, status="truncated", severity="error",
                                     detail=f"Value has {len(expected)} characters; the field allows {int(max_len)}."))
            continue
        if found != expected:
            checks.append(FieldCheck(field_name=name, status="value_mismatch", severity="error",
                                     detail="The field does not hold the value that was written."))
            continue

        if any(ord(ch) > 0xFF for ch in expected):
            checks.append(FieldCheck(field_name=name, status="unprintable_characters", severity="warning",
                                     detail="Contains characters (e.g. Devanagari) that standard PDF form fonts cannot print."))
            continue

        if geo is not None:
            width, height, size, flags, _ = geo
            font_pt = size if size else min_readable_font_pt
            text_width = stringWidth(expected, "Helvetica", font_pt) + _PADDING_PT
            if flags & _MULTILINE_FLAG:
                lines_needed = max(1, -(-int(text_width) // max(int(width - _PADDING_PT), 1)))
                fits = lines_needed * font_pt * 1.15 <= height
            else:
                fits = text_width <= width
            if not fits:
                checks.append(FieldCheck(field_name=name, status="overflows_box", severity="warning",
                                         detail=f"At {font_pt:g} pt the text needs about {text_width:.0f} pt; the box is {width:.0f} pt wide."))
                continue

        checks.append(FieldCheck(field_name=name, status="ok", severity="ok"))

    passed = not any(c.status in ERROR_STATUSES for c in checks)
    return FillValidation(passed=passed, checks=checks)


__all__ = ["FieldCheck", "FillValidation", "MalformedPdfError", "validate_filled_pdf"]
