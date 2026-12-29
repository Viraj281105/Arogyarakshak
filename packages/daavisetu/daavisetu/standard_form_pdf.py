"""
DaaviSetu: the standard cashless form on our own paper (P1, ADR-074).

Same fields, labels and order as the official form, in our layout. The family's answers are printed; every field of the doctor,
the hospital and the declarations stays empty and says whose it is. No PDF leaves this module before it was read back.
"""

import io
from typing import Any, List, Mapping, Optional, Sequence
from xml.sax.saxutils import escape

from pypdf.errors import PyPdfError
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Spacer, Table, TableStyle
from reportlab.platypus.doctemplate import LayoutError

from daavisetu.drawn_boxes import drawn_in_full, letters, prints, rows_beside, runs_in, stays_in, words_in
from daavisetu.drawn_text import DrawnPage, read_pages
from daavisetu.standard_form import DECLARATION_POINTS, FIELD, FIELDS, PARTS, QUESTIONS, SOURCE, FormField, Who
from daavisetu.standard_form_answers import AnswerProblem, AnswersRefused, printed_words
from kadi.pdf_text import BUILD_LOCK, FONT, FONT_BOLD, Text, printable, register_fonts

WHOSE: Mapping[Who, str] = {
    "family": "Patient or family", "doctor": "Treating doctor or hospital", "hospital": "Hospital", "declaration": "On the hospital's own form",
}
NOT_OFFICIAL = "This is not an IRDAI or insurer form."
_WIDTHS = [46, 200, 187, 90]
_INK, _RULE, _TINT = colors.HexColor("#0f172a"), colors.HexColor("#94a3b8"), colors.HexColor("#f1f5f9")


def _style(name: str, size: float, bold: bool = False, **more: Any) -> ParagraphStyle:
    # The circular asks insurers for letters of at least 10 points on this form, so labels and answers have that size too.
    return ParagraphStyle(name, fontName=FONT_BOLD if bold else FONT, fontSize=size, leading=size * 1.3, textColor=_INK, **more)


def _row(field: FormField, answers: Mapping[str, str]) -> List[Text]:
    cell, small = _style("Cell", 10), _style("Small", 8)
    label = escape(field.label) + (f"<br/><font size=\"8\">{escape(field.hint)}</font>" if field.hint else "")
    answer = printable(printed_words(field, answers.get(field.id)))
    return [Text(field.ref, small), Text(label, cell), Text(escape(answer), cell), Text(escape(WHOSE[field.who]), small)]


def _part_table(number: int, heading: str, answers: Mapping[str, str]) -> Table:
    bold, small = _style("PartHeading", 10, bold=True), _style("Small", 8)
    rows: List[List[Any]] = [[Text(f"Part {number}. {escape(heading)}", bold), "", "", Text("Who fills this", small)]]
    style = [
        ("SPAN", (0, 0), (2, 0)), ("GRID", (0, 0), (-1, -1), 0.5, _RULE), ("BACKGROUND", (0, 0), (-1, 0), _TINT),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]
    heights: List[Optional[float]] = [None]
    asked = None
    for field in (f for f in FIELDS if f.part == number):
        if field.under and field.under != asked:
            style.append(("SPAN", (1, len(rows)), (3, len(rows))))
            rows.append([Text(field.under, small), Text(escape(QUESTIONS[field.under]), bold), "", ""])
            heights.append(None)
        asked = field.under
        rows.append(_row(field, answers))
        heights.append(56 if field.kind in ("seal", "signature") else None)
    return Table(rows, colWidths=_WIDTHS, rowHeights=heights, repeatRows=1, style=TableStyle(style))


def _draw(reference: str, answers: Mapping[str, str]) -> bytes:
    register_fonts()
    title, note = _style("Title", 14, bold=True, alignment=1), _style("Note", 9)
    story: List[Any] = [
        Text("REQUEST FOR CASHLESS HOSPITALISATION: PART C (REVISED)", title),
        Spacer(1, 4),
        Text(f"<b>{NOT_OFFICIAL}</b> It is made by ArogyaRakshak and has the fields, words and order of the form in IRDAI circular "
             f"{SOURCE.circular} of 27 May 2019, pages {SOURCE.pages}. {SOURCE.not_known}", note),
        Spacer(1, 4),
        Text("Copy it to the form the hospital gives you, or ask the desk whether they accept it. Fill the empty boxes by hand in block "
             "letters. An empty box means that nobody has answered it yet.", note),
        Spacer(1, 4),
        Text(f"ArogyaRakshak reference: {escape(reference)}", note),
        Spacer(1, 8),
    ]
    for part in PARTS:
        if part.number == 5:
            story += [
                Text(f"<b>Do not sign this sheet.</b> The declarations ({DECLARATION_POINTS[6]} points for the patient, "
                     f"{DECLARATION_POINTS[7]} for the hospital) are not printed here. Read them on the hospital's own form and sign there.", note),
                Spacer(1, 6),
            ]
        story += [_part_table(part.number, part.heading, answers), Spacer(1, 10)]

    def footer(canvas: Any, doc: Any) -> None:
        canvas.setFont(FONT, 8)
        canvas.drawString(36, 20, f"{NOT_OFFICIAL} Page {doc.page}")

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, leftMargin=36, rightMargin=36, topMargin=34, bottomMargin=36,
                            title="Request for cashless hospitalisation, Part C: our own copy")
    with BUILD_LOCK:
        doc.build(story, onFirstPage=footer, onLaterPages=footer)
    return buffer.getvalue()


def _problem(pages: Sequence[DrawnPage], field: FormField, answers: Mapping[str, str]) -> bool:
    """Whether the row of ``field`` is missing, or holds anything else than it should. An empty box must be empty."""
    label, answer = f"{field.label} {field.hint}", printable(printed_words(field, answers.get(field.id)))
    for page in pages:
        for label_box, answer_box, who_box in rows_beside(page, field.ref, 3):
            if letters(words_in(page, label_box)) != letters(label) or letters(words_in(page, who_box)) != letters(WHOSE[field.who]):
                continue
            runs = runs_in(page, answer_box)
            return (letters(words_in(page, answer_box)) != letters(answer)
                    or not all(drawn_in_full(r) and stays_in(r, answer_box, page) for r in runs))
    return True


def form_problems(pdf: bytes, answers: Mapping[str, str]) -> List[str]:
    """The ids of all fields, answered or not, that do not read back from ``pdf`` as they should."""
    try:
        pages = read_pages(pdf)
    except (PyPdfError, ValueError, KeyError, IndexError, TypeError, AttributeError, OSError):
        pages = []
    return [field.id for field in FIELDS if _problem(pages, field, answers)]


def checked_standard_form(reference: str, answers: Mapping[str, str]) -> bytes:
    """The form as a PDF in which all fields were found again, or AnswersRefused. ``answers`` are the words to print:
    ``checked_answers`` and the three values of the confirmed sheet."""
    wrong = [n for n in answers if n not in FIELD or FIELD[n].who != "family"]
    if wrong:
        raise AnswersRefused([AnswerProblem(field=n[:60], reason="not_yours_to_fill") for n in wrong])
    unprintable = [n for n, words in answers.items() if not prints(words)]
    if unprintable:
        raise AnswersRefused([AnswerProblem(field=n, reason="cannot_be_printed") for n in unprintable])
    try:
        pdf = _draw(reference, answers)
    except LayoutError:
        longest = max(answers, key=lambda n: len(answers[n]))
        raise AnswersRefused([AnswerProblem(field=longest, reason="too_long")]) from None
    problems = form_problems(pdf, answers)
    if problems:
        raise AnswersRefused([AnswerProblem(field=n, reason="not_found") for n in problems])
    return pdf
