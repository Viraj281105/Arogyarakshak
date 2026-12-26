"""Text in the PDFs of every module: one font for English, Hindi, Marathi and the rupee sign.

ReportLab's built-in Helvetica has no Devanagari and no "₹", so both were printed as black squares. A font alone is not
enough: Devanagari letters join and change places, and without shaping "विषय" is printed as "वषिय". ReportLab shapes the
text when ``uharfbuzz`` is installed. Shaped text cannot be copied or read aloud from the PDF, so the real text is stored
behind it (/ActualText).

Nothing else in Kadi imports this module, so ReportLab is loaded only by a module that makes PDFs.
"""

import re
import threading
from pathlib import Path
from typing import Any

from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph

FONT = "NotoSansDevanagari"
FONT_BOLD = "NotoSansDevanagari-Bold"
_FONTS = Path(__file__).parent / "fonts"

# Registered fonts are shared by the whole process, and shaping adds glyphs to them. Hold this while a PDF is built.
BUILD_LOCK = threading.RLock()

_DEVANAGARI = re.compile(r"[\u0900-\u097f]")
# Characters a drafted letter may hold and the font does not have.
_PLAIN = str.maketrans({"\u202f": "\u00a0", "\u2007": "\u00a0", "\u2009": " ", "\u2011": "-", "\u2010": "-", "\u200b": "",
                        "\ufeff": "", "\u2265": ">=", "\u2264": "<=", "\u2192": "->", "\u26a0": ""})


def printable(text: str) -> str:
    """``text`` with the characters the font lacks written another way. Use it before the text is escaped for ReportLab."""
    return text.translate(_PLAIN)


def register_fonts() -> None:
    with BUILD_LOCK:
        if FONT in pdfmetrics.getRegisteredFontNames():
            return
        for name in (FONT_BOLD, FONT):
            font = TTFont(name, str(_FONTS / f"{name if name == FONT_BOLD else FONT + '-Regular'}.ttf"))
            if not font.shapable:
                raise RuntimeError("uharfbuzz is not installed: Hindi and Marathi PDFs would be misspelt.")
            pdfmetrics.registerFont(font)
        pdfmetrics.registerFontFamily(FONT, normal=FONT, bold=FONT_BOLD, italic=FONT, boldItalic=FONT_BOLD)


class Text(Paragraph):
    """A paragraph in any of the three languages. Its style must use `FONT` or `FONT_BOLD`."""

    def __init__(self, text: Any, style: Any = None, bulletText: Any = None, frags: Any = None, **kwargs: Any) -> None:
        shaped = frags is None and _DEVANAGARI.search(text)
        if shaped:
            style = ParagraphStyle(f"{style.name}-shaped", parent=style, shaping=1)
        super().__init__(text, style, bulletText, frags, **kwargs)
        # The words as they were given. They are lost when the text is shaped.
        self.words = (
            "".join("\n" if getattr(f, "lineBreak", False) else f.text for f in self.frags).split()
            if shaped else []
        )

    def split(self, availWidth: float, availHeight: float) -> list:
        parts = super().split(availWidth, availHeight)
        if self.words and len(parts) == 2:
            first = sum(len(line[1]) if isinstance(line, tuple) else line.wordCount for line in parts[0].blPara.lines)
            parts[0].words, parts[1].words = self.words[:first], self.words[first:]
        elif self.words and len(parts) == 1:
            parts[0].words = self.words
        return parts

    def draw(self) -> None:
        if self.words:
            text = " ".join(self.words).encode("utf-16-be").hex().upper()
            self.canv._code.append(f"/Span <</ActualText <FEFF{text}>>> BDC")
        super().draw()
        if self.words:
            self.canv._code.append("EMC")
