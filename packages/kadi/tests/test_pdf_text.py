"""PDFs in English, Hindi and Marathi. v1.2.0 printed every Devanagari letter and "₹" as a black square."""

import io
import re
from concurrent.futures import ThreadPoolExecutor

import pytest

pytest.importorskip("reportlab")
pytest.importorskip("uharfbuzz")

from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.platypus import SimpleDocTemplate

from kadi import pdf_text
from kadi.pdf_text import BUILD_LOCK, FONT, FONT_BOLD, Text, printable, register_fonts

HINDI = "विषय: अस्पताल के बिल में शुल्क, क्लिनिकल स्थिति और ₹1,234.50 का लिखित स्पष्टीकरण दें।"
MARATHI = "रुग्णालयाच्या बिलातील वैद्यकीय शस्त्रक्रियेची माहिती द्यावी. तुमच्या दुसऱ्या प्रश्नाचे उत्तर ₹899.75"


def pdf(*texts: str) -> bytes:
    register_fonts()
    style = ParagraphStyle("body", fontName=FONT, fontSize=10, leading=15)
    out = io.BytesIO()
    with BUILD_LOCK:
        SimpleDocTemplate(out, pageCompression=0).build([Text(t, style) for t in texts])
    return out.getvalue()


def spoken(data: bytes) -> str:
    """What a reader copies or reads aloud: the text stored behind the shaped letters."""
    return " ".join(bytes.fromhex(m).decode("utf-16-be") for m in re.findall(r"/ActualText <FEFF([0-9A-F]+)>", data.decode("latin-1")))


@pytest.mark.parametrize("text", [HINDI, MARATHI])
def test_the_real_words_are_stored_behind_the_shaped_letters(text):
    assert spoken(pdf(text)) == text


def test_a_paragraph_over_several_pages_keeps_every_word_once_and_in_order():
    words = [f"{w}{n}" for n in range(400) for w in ("स्थिति", "₹1,234.50", "Laparoscopic")]
    data = pdf("<br/>".join([" ".join(words[:50]), " ".join(words[50:])]))
    assert data.count(b"/ActualText") > 1
    assert spoken(data).split() == words


def test_markup_and_escaped_characters_are_read_as_text():
    assert spoken(pdf("<b>कुल</b> राशि &lt; ₹5 &amp; शेष")) == "कुल राशि < ₹5 & शेष"


def test_devanagari_is_shaped_and_english_is_left_as_it_is():
    pymupdf = pytest.importorskip("pymupdf")
    register_fonts()
    style = ParagraphStyle("body", fontName=FONT, fontSize=10, leading=15)
    assert Text("विषय", style).style.shaping and not Text("Subject ₹5", style).style.shaping
    page = pymupdf.open(stream=pdf("Reference ₹1,234.50 – paid"), filetype="pdf")[0]
    assert page.get_text().strip() == "Reference ₹1,234.50 – paid"


@pytest.mark.parametrize("font", [FONT, FONT_BOLD])
def test_the_font_has_every_character_a_letter_uses(font):
    register_fonts()
    has = pdfmetrics.getFont(font).face.charToGlyph
    needed = [*map(chr, range(32, 127)), *map(chr, range(0x900, 0x980)), *"₹–—‘’“”•…§×°।"]
    assert [c for c in needed if ord(c) not in has] == []


def test_characters_the_font_lacks_are_written_another_way():
    assert printable("Hb\u202f≥\u202f5\u2011day \u26a0") == "Hb\u00a0>=\u00a05-day "


def test_without_the_shaping_library_no_misspelt_pdf_is_made(monkeypatch):
    monkeypatch.setattr(pdf_text.pdfmetrics, "getRegisteredFontNames", lambda: [])
    monkeypatch.setattr("reportlab.pdfbase.ttfonts.uharfbuzz", None)
    with pytest.raises(RuntimeError, match="uharfbuzz"):
        register_fonts()


def test_pdfs_made_at_the_same_time_do_not_mix_their_letters():
    texts = [f"{HINDI} {n}" if n % 2 else f"{MARATHI} {n}" for n in range(16)]
    with ThreadPoolExecutor(8) as pool:
        assert [spoken(d) for d in pool.map(pdf, texts)] == texts
