"""SEC-02 regression: the LLM-drafted appeal letter (document-derived, untrusted) must
never crash or inject markup when compiled into the ReportLab appeal packet PDF."""

from billnyay.tools.pdf_compiler import compile_appeal_packet_bytes


def test_compiles_a_normal_appeal_letter():
    letter = (
        "### SUBJECT LINE: Formal Notice of Representation & Appeal\n\n"
        "Dear Sir/Madam,\n\nWe write to appeal the denial of claim #1234.\n\n"
        "Sincerely,\nPolicyholder"
    )
    pdf_bytes = compile_appeal_packet_bytes(letter)
    assert pdf_bytes.startswith(b"%PDF")


def test_survives_unescaped_angle_brackets_that_previously_crashed_reportlab():
    """Before the fix, ReportLab's Paragraph parser treated '<' as the start of a tag;
    malformed/unclosed markup raised inside doc.build(), turning any denial letter or
    OCR excerpt containing a stray '<' into a 500 on every appeal draft/download."""
    letter = "Denial reason: <script>alert(1)</script>\n\nPolicy clause: <unclosed tag here"
    pdf_bytes = compile_appeal_packet_bytes(letter)
    assert pdf_bytes.startswith(b"%PDF")


def test_survives_ampersand_and_normal_medical_comparison_text():
    letter = (
        "Lab findings: Hb < 5.0 mg/dL, ALT > 200 U/L.\n\n"
        "Johnson & Johnson supplies were billed at AT&T Tower Pharmacy."
    )
    pdf_bytes = compile_appeal_packet_bytes(letter)
    assert pdf_bytes.startswith(b"%PDF")


def test_survives_malformed_markup_in_a_heading_line():
    letter = "### Section <b onmouseover=alert(1)>Title\n\nBody text follows."
    pdf_bytes = compile_appeal_packet_bytes(letter)
    assert pdf_bytes.startswith(b"%PDF")


def test_fuzz_a_battery_of_adversarial_and_normal_paragraphs():
    payloads = [
        "<script>alert(1)</script>",
        "unterminated <tag attr='x",
        "5 < 10 and 10 > 5",
        "AT&T Hospital & Research Centre",
        "normal clinical text with no markup at all",
        "",
    ]
    for payload in payloads:
        pdf_bytes = compile_appeal_packet_bytes(f"Dear Sir,\n\n{payload}\n\nSincerely.")
        assert pdf_bytes.startswith(b"%PDF"), f"PDF build failed for payload: {payload!r}"


def test_empty_letter_still_compiles():
    pdf_bytes = compile_appeal_packet_bytes("")
    assert pdf_bytes.startswith(b"%PDF")


def test_every_page_carries_the_provenance_footer_and_no_dsc_claim():
    """The footer must state provenance and must never imply a licensed digital signature."""
    import io

    pypdf = __import__("pytest").importorskip("pypdf")
    long_letter = "\n\n".join(f"Paragraph {i}: " + ("clinical text " * 40) for i in range(60))
    pdf_bytes = compile_appeal_packet_bytes(long_letter)
    reader = pypdf.PdfReader(io.BytesIO(pdf_bytes))
    assert len(reader.pages) >= 2
    for page in reader.pages:
        text = page.extract_text()
        assert "Prepared with ArogyaRakshak" in text
        assert "not a digital signature certificate" in text
    assert "Page 2" in reader.pages[1].extract_text()


HINDI_LETTER = "विषय: बिल का स्पष्टीकरण\n\nमहोदय,\n- नेबुलाइज़ेशन: ₹1,234.50 (CGHS CC012)\n\nभवदीय,\nपॉलिसीधारक"


def _embedded_fonts(pdf_bytes):
    pymupdf = __import__("pytest").importorskip("pymupdf")
    doc = pymupdf.open(stream=pdf_bytes, filetype="pdf")
    return doc, {f[3].split("+")[-1] for page in doc for f in page.get_fonts() if f[1] != "n/a"}


def test_a_hindi_letter_is_not_a_page_of_black_squares():
    """v1.2.0 used Helvetica, which has no Devanagari and no rupee sign."""
    doc, fonts = _embedded_fonts(compile_appeal_packet_bytes(HINDI_LETTER))
    assert any("NotoSansDevanagari" in f for f in fonts)
    text = "".join(doc[0].get_text().split())
    for words in ("₹1,234.50", "CGHS", "CC012"):
        assert words in text


def test_the_page_number_does_not_touch_the_note_beside_it():
    doc, _ = _embedded_fonts(compile_appeal_packet_bytes("Dear Sir,"))
    words = [w for w in doc[0].get_text("words") if w[1] > 780]
    page = next(w for w in words if w[4] == "Page")
    note = max(w[2] for w in words if w[4] != "Page" and abs(w[1] - page[1]) < 3 and w[0] < page[0])
    assert note < page[0] - 20
    assert max(w[2] for w in words) <= 595 - 39
