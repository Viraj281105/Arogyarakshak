"""
BillNyay — PDF Appeal Packet Compiler.

Generates a formal, beautifully formatted ReportLab PDF appeal document containing
the formal appeal letter, audit findings, clinical evidence, and regulatory support.
"""

import io
import os
from datetime import datetime
from typing import Any, Dict, Optional
from xml.sax.saxutils import escape as _xml_escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import HRFlowable, SimpleDocTemplate, Spacer

from kadi.pdf_text import BUILD_LOCK, FONT, FONT_BOLD, Text, printable, register_fonts

PURPLE = colors.HexColor("#1e3a8a")
DARK = colors.HexColor("#0f172a")
MUTED = colors.HexColor("#475569")
BORDER = colors.HexColor("#cbd5e1")


FOOTER_NOTE = (  # two lines: in one, the page number was printed over its end
    "Prepared with ArogyaRakshak. Integrity: the SHA-256 of this file can be checked against the value shown",
    "when it was generated. This is not a digital signature certificate.",
)


def _draw_footer(canvas, doc) -> None:
    """Quiet footer on every page: provenance, honest integrity wording and the page number.
    Deliberately not a diagonal watermark - this is a formal letter sent to an insurer."""
    canvas.saveState()
    canvas.setFont(FONT, 7)
    canvas.setFillColor(MUTED)
    canvas.drawString(40, 26, FOOTER_NOTE[0])
    canvas.drawString(40, 16, FOOTER_NOTE[1])
    canvas.drawRightString(A4[0] - 40, 16, f"Page {doc.page}")
    canvas.restoreState()


def _styles():
    register_fonts()
    base = getSampleStyleSheet()

    def add(name, **kw):
        if name not in base:
            base.add(ParagraphStyle(name=name, **kw))
        return base[name]

    add("HeaderTitle", fontName=FONT_BOLD, fontSize=20, textColor=PURPLE, leading=24, alignment=TA_CENTER)
    add("HeaderSub", fontName=FONT, fontSize=11, textColor=MUTED, leading=15, alignment=TA_CENTER)
    add("SectionHead", fontName=FONT_BOLD, fontSize=13, textColor=PURPLE, leading=18, spaceAfter=4)
    add("LetterBody", fontName=FONT, fontSize=10, textColor=DARK, leading=15, alignment=TA_JUSTIFY)
    return base


def _append_annex(story: list, clinical_annex: str, styles) -> None:
    """ADR-011: the clinical-statement annex (or the notice that none exists), rendered
    verbatim. Reviewer-typed text is untrusted markup to ReportLab exactly like the
    LLM-drafted letter, so every line is XML-escaped before any tag is added."""
    story.append(Spacer(1, 10))
    story.append(HRFlowable(width="100%", thickness=1, color=BORDER))
    story.append(Spacer(1, 8))
    for block in clinical_annex.split("\n\n"):
        raw = block.strip()
        if not raw:
            continue
        text = _xml_escape(printable(raw)).replace("\n", "<br/>")
        style = styles["SectionHead"] if raw.startswith("ANNEXURE") and "\n" not in raw else styles["LetterBody"]
        story.append(Text(text, style))
        story.append(Spacer(1, 6))


def _build_story(appeal_letter: str, styles, clinical_annex: Optional[str] = None) -> list:
    """Shared story-building logic for both the file-path and in-memory compilers,
    so the two can never silently render different documents."""
    story = []

    # Title Banner
    story.append(Text("ArogyaRakshak — BillNyay Formal Appeal Packet", styles["HeaderTitle"]))
    story.append(Spacer(1, 4))
    story.append(Text(f"Generated: {datetime.now().strftime('%d %B %Y')} | Medical Bill & Insurance Audit Support", styles["HeaderSub"]))
    story.append(Spacer(1, 8))
    story.append(HRFlowable(width="100%", thickness=1.5, color=PURPLE))
    story.append(Spacer(1, 14))

    # Appeal Letter Paragraphs
    # SEC-02: `appeal_letter` is LLM-drafted from document-derived (untrusted) facts —
    # it can legitimately contain '<', '>' or '&' (e.g. "Hb < 5.0 mg/dL"). ReportLab's
    # Paragraph parses its text as a small XML/HTML dialect, so passing that straight
    # through either raises on malformed "tags" or, worse, lets attacker-controlled text
    # inject real markup. Untrusted content is XML-escaped BEFORE any markup this
    # function itself adds (the "### " heading strip, the "\n" -> "<br/>" line break) so
    # the escaping can never touch tags the app intentionally generated.
    paragraphs = appeal_letter.split("\n\n") if appeal_letter else ["No letter text provided."]
    for p in paragraphs:
        raw = p.strip()
        is_heading = raw.startswith("### ") or raw.startswith("## ") or raw.startswith("# ")
        if is_heading:
            clean_title = _xml_escape(printable(raw.lstrip("#").strip()))
            story.append(Text(clean_title, styles["SectionHead"]))
            story.append(Spacer(1, 4))
        else:
            text = _xml_escape(printable(raw)).replace("\n", "<br/>")
            story.append(Text(text, styles["LetterBody"]))
            story.append(Spacer(1, 8))

    if clinical_annex:
        _append_annex(story, clinical_annex, styles)

    return story


def compile_appeal_packet(
    appeal_letter: str,
    output_path: str,
    case_meta: Optional[Dict[str, Any]] = None,
) -> str:
    """Compiles appeal letter text into a formal PDF appeal document on disk."""
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)

    doc = SimpleDocTemplate(
        output_path,
        pagesize=A4,
        leftMargin=40,
        rightMargin=40,
        topMargin=40,
        bottomMargin=40,
    )
    with BUILD_LOCK:
        doc.build(_build_story(appeal_letter, _styles()), onFirstPage=_draw_footer, onLaterPages=_draw_footer)
    return output_path


def compile_appeal_packet_bytes(
    appeal_letter: str,
    case_meta: Optional[Dict[str, Any]] = None,
    clinical_annex: Optional[str] = None,
) -> bytes:
    """Compiles appeal letter text into a formal PDF and returns its bytes directly,
    with no file written to disk — used by the appeal PDF-download/signing endpoint
    (#66), consistent with how DawaCheck/DaaviSetu build PDFs entirely in-memory."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=40,
        rightMargin=40,
        topMargin=40,
        bottomMargin=40,
    )
    with BUILD_LOCK:
        doc.build(
            _build_story(appeal_letter, _styles(), clinical_annex),
            onFirstPage=_draw_footer,
            onLaterPages=_draw_footer,
        )
    return buffer.getvalue()
