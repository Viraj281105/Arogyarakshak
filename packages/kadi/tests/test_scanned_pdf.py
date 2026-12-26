"""A PDF made of pictures of pages is read, page by page, like the pictures themselves (ADR-051)."""

import fitz
import numpy as np
import pytest

import kadi.ocr.ocr_parser as ocr_module
from kadi.ocr.ocr_parser import parse_document

BOX = [(0.0, 0.0), (90.0, 0.0), (90.0, 12.0), (0.0, 12.0)]


class Reader:
    lines = [("ECG 300", 0.9)]
    failures = 0
    reads: list = []

    def __init__(self, languages, gpu=False, **kwargs):
        pass

    def readtext(self, image):
        Reader.reads.append(image.shape)
        if Reader.failures:
            Reader.failures -= 1
            raise RuntimeError("engine")
        return [(BOX, text, conf) for text, conf in Reader.lines]


@pytest.fixture
def reader(monkeypatch):
    import easyocr

    Reader.lines, Reader.failures, Reader.reads = [("ECG 300", 0.9)], 0, []
    monkeypatch.setattr(easyocr, "Reader", Reader)
    monkeypatch.setattr(ocr_module, "_easyocr_readers", {})
    for name in ("OCR_LANGUAGES", "OCR_MAX_PAGES", "OCR_FALLBACK_LANGUAGES", "OCR_DOCUMENT_BUDGET_SECONDS"):
        monkeypatch.delenv(name, raising=False)
    yield Reader
    ocr_module._easyocr_readers.clear()


def _picture():
    import cv2

    image = np.full((600, 420, 3), 255, np.uint8)
    cv2.putText(image, "ECG 300", (40, 100), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 2)
    return cv2.imencode(".png", image)[1].tobytes()


def _scan(pages, mark="", typed=0):
    doc = fitz.open()
    for _ in range(typed):
        doc.new_page().insert_text((40, 60), "Tax invoice for room rent and nursing charges.\nCBC 500")
    for _ in range(pages):
        page = doc.new_page()
        page.insert_image(page.rect, stream=_picture())
        if mark:
            page.insert_text((200, 830), mark, fontsize=8)
    data = doc.tobytes()
    doc.close()
    return data


def _letterhead(*rows):
    """A short typed page with a picture behind all of it."""
    doc = fitz.open()
    page = doc.new_page()
    page.insert_image(page.rect, stream=_picture())
    for n, (name, value) in enumerate(rows):
        page.insert_text((60, 200 + 20 * n), name)
        page.insert_text((400, 200 + 20 * n), value)
    return doc.tobytes()


def _spoilt(pdf, page=0, **keys):
    """The PDF with entries of the first picture of ``page`` changed."""
    doc = fitz.open(stream=pdf)
    xref = doc[page].get_images()[0][0]
    for key, value in keys.items():
        doc.xref_set_key(xref, key, value)
    return doc.tobytes()


def test_every_page_of_a_scan_is_read(reader):
    result = parse_document(_scan(3), "bill.pdf")
    assert result["extraction_ok"] and not result["partial"]
    assert [i["charged"] for i in result["line_items"]] == [300.0] * 3
    assert {s["page"] for s in result["ocr_segments"]} == {1, 2, 3}


def test_a_scanner_apps_mark_does_not_pass_for_the_text_of_the_page(reader):
    result = parse_document(_scan(1, mark="Scanned with SampleScanner"), "bill.pdf")
    assert [i["charged"] for i in result["line_items"]] == [300.0]


def test_a_short_typed_page_on_a_letterhead_keeps_its_exact_amounts(reader):
    Reader.lines = [("Coronary Stent 46,000.00", 0.9)]  # a misreading
    rows = [("Coronary Stent", "45,000.00"), ("Balloon Catheter", "8,000.00")]
    result = parse_document(_letterhead(*rows, ("Total", "53,000.00")), "bill.pdf")
    assert [i["charged"] for i in result["line_items"]] == [45000.0, 8000.0]
    assert Reader.reads == [] and not result["partial"]
    # Without a total that fits, the picture may hold the rest of the bill.
    for more in ([], [("Total", "61,000.00")]):
        result = parse_document(_letterhead(*rows, *more), "bill.pdf")
        assert [i["charged"] for i in result["line_items"]] == [45000.0, 8000.0]
        assert Reader.reads == [] and result["skipped_reasons"] == {"picture_behind_text": 1}


def test_typed_text_without_a_charge_stays_in_rows_when_the_picture_cannot_be_read(reader):
    Reader.failures = 1
    result = parse_document(_letterhead(("Claim number", "SAMPLE-1"), ("Status", "Closed")), "letter.pdf")
    assert "Claim number  SAMPLE-1" in result["full_text_content"]
    assert result["partial"] and result["skipped_reasons"] == {"ocr_failed": 1}


def test_a_typed_page_over_a_background_picture_is_not_read_by_ocr(reader):
    doc = fitz.open()
    page = doc.new_page()
    page.insert_image(page.rect, stream=_picture())
    page.insert_text((40, 60), "\n".join(f"Charge number {n} for the stay of the patient 500" for n in range(6)))
    result = parse_document(doc.tobytes(), "bill.pdf")
    assert Reader.reads == [] and len(result["line_items"]) == 6


def test_typed_and_scanned_pages_keep_their_order(reader):
    result = parse_document(_scan(1, typed=1), "bill.pdf")
    assert [i["charged"] for i in result["line_items"]] == [500.0, 300.0]
    assert result["pages_read"] == 2


def test_pages_beyond_the_limit_are_reported(reader, monkeypatch):
    monkeypatch.setenv("OCR_MAX_PAGES", "2")
    result = parse_document(_scan(4), "bill.pdf")
    assert result["partial"] and result["skipped_reasons"] == {"page_cap": 2} and result["pages_read"] == 2


def test_a_page_that_fails_does_not_lose_the_others(reader):
    Reader.failures = 1
    result = parse_document(_scan(2), "bill.pdf")
    assert result["skipped_reasons"] == {"ocr_failed": 1} and len(result["line_items"]) == 1


def test_an_unreadable_scan_is_a_failure_and_not_an_empty_bill(reader):
    Reader.lines = []
    result = parse_document(_scan(1), "bill.pdf")
    assert not result["extraction_ok"] and result["extraction_error"]


def test_a_sideways_picture_is_turned_before_it_is_read(reader, monkeypatch):
    import cv2

    monkeypatch.setattr(ocr_module, "may_lie_on_its_side", lambda image: image.shape[1] > image.shape[0])
    monkeypatch.setattr(ocr_module, "page_alone", lambda image: image)  # it would take the dark block for a shadow

    def readtext(self, image):
        # Only one of the two ways of turning it gives words.
        corner = image[: image.shape[0] // 4, : image.shape[1] // 2].mean()
        return [(BOX, "ECG 300", 0.95)] if corner < 200 else [(BOX, "8 8", 0.99)]

    monkeypatch.setattr(Reader, "readtext", readtext)
    page = np.full((1000, 700, 3), 255, np.uint8)
    page[: 250, : 350] = 60
    for turned in (np.rot90(page), np.rot90(page, 3)):
        data = cv2.imencode(".png", np.ascontiguousarray(turned))[1].tobytes()
        result = parse_document(data, "photo.png")
        assert result["ocr_segments"][0]["confidence"] == 0.95


def test_a_badly_read_picture_is_tried_the_other_way_up(reader, monkeypatch):
    import cv2

    page = np.full((1000, 700, 3), 255, np.uint8)
    cv2.putText(page, "ECG 300", (60, 940), cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 0, 0), 4)

    def readtext(self, image):  # the print belongs at the foot of the page
        low = image[image.shape[0] // 2 :].mean() < image[: image.shape[0] // 2].mean()
        return [(BOX, "ECG 300", 0.9)] if low and image.shape[0] > 900 else [(BOX, "0 8", 0.5)]

    monkeypatch.setattr(Reader, "readtext", readtext)
    monkeypatch.setattr(ocr_module, "_best_turn", lambda reader, img, turns, *rest: 2 if 2 in turns else 0)
    data = cv2.imencode(".png", np.ascontiguousarray(np.rot90(page, 2)))[1].tobytes()
    assert parse_document(data, "photo.png")["ocr_segments"][0]["confidence"] == 0.9


def test_a_page_is_not_turned_for_the_sake_of_confident_noughts_and_eights(reader):
    faint = [(BOX, "Nursing Care", 0.5), (BOX, "Diet Charges", 0.45)]
    upside_down = [(BOX, "8", 0.99), (BOX, "0 8 8", 0.97), (BOX, "IH", 0.9)]
    assert ocr_module._words_read(faint) > ocr_module._words_read(upside_down)
    assert ocr_module._words_read([(BOX, "खोली भाडे", 0.7)]) > 0 and ocr_module._words_read([]) == 0


def test_a_picture_that_cannot_be_prepared_is_read_as_it_came(reader, monkeypatch):
    def broken(image):
        raise ValueError("no page")

    monkeypatch.setattr(ocr_module, "page_alone", broken)
    result = parse_document(_picture(), "photo.png")
    assert result["extraction_ok"] and Reader.reads == [(600, 420, 3)]


# --- Pages that must not pass for read ----------------------------------------------
FOOTER = "Sample Hospital, Sample Road, Sample Nagar. Mail and phone at the desk. This bill is made by a computer and needs no signature."


def test_a_scan_in_strips_with_a_scanner_mark_is_read(reader):
    doc = fitz.open()
    page = doc.new_page()
    for n in range(4):
        strip = fitz.Rect(0, n * page.rect.height / 4, page.rect.width, (n + 1) * page.rect.height / 4)
        page.insert_image(strip, stream=_picture(), keep_proportion=False)
    page.insert_text((200, 830), "Scanned with SampleScanner", fontsize=8)
    assert [i["charged"] for i in parse_document(doc.tobytes(), "bill.pdf")["line_items"]] == [300.0]


def test_the_scan_is_found_behind_many_icons(reader):
    doc = fitz.open()
    page = doc.new_page()
    for n in range(25):
        dot = fitz.Pixmap(fitz.csRGB, fitz.IRect(0, 0, 5, 5))
        dot.clear_with(n)
        page.insert_image(fitz.Rect(n, 0, n + 5, 5), pixmap=dot)
    page.insert_image(page.rect, stream=_picture())
    page.insert_text((200, 830), "Scanned with SampleScanner", fontsize=8)
    assert [i["charged"] for i in parse_document(doc.tobytes(), "bill.pdf")["line_items"]] == [300.0]


@pytest.mark.parametrize("turn", [0, 90])
def test_a_long_typed_footer_does_not_pass_for_the_text_of_a_scan(reader, turn):
    doc = fitz.open(stream=_scan(1))
    doc[0].insert_text((40, 830), FOOTER, fontsize=7)
    doc[0].set_rotation(turn)
    assert [i["charged"] for i in parse_document(doc.tobytes(), "bill.pdf")["line_items"]] == [300.0]


def test_a_phone_number_in_the_foot_does_not_pass_for_a_charge(reader):
    result = parse_document(_scan(1, mark="Sample Hospital, Phone 020 2612 3456"), "bill.pdf")
    assert [i["charged"] for i in result["line_items"]] == [300.0]


def test_typed_text_over_a_picture_is_kept_and_the_unread_picture_reported(reader):
    doc = fitz.open(stream=_scan(1))
    doc[0].insert_text((60, 300), "\n".join(["The claim was looked at and is not payable under clause four of the policy."] * 5))
    result = parse_document(doc.tobytes(), "letter.pdf")
    assert Reader.reads == [] and result["full_text_content"].count("clause four") == 5
    assert result["partial"] and result["skipped_reasons"] == {"picture_behind_text": 1}
    assert result["pages_read"] == 0


def test_a_picture_inside_the_page_content_is_read(reader):
    doc = fitz.open()
    page = doc.new_page()
    xref = doc.get_new_xref()
    doc.update_object(xref, "<<>>")
    doc.update_stream(xref, b"q 595 0 0 842 0 0 cm BI /W 2 /H 2 /BPC 8 /CS /G ID abcd EI Q")
    page.set_contents(xref)
    assert len(parse_document(doc.tobytes(), "bill.pdf")["line_items"]) == 1


def test_a_page_of_letters_drawn_as_shapes_is_read(reader):
    doc = fitz.open()
    doc.new_page().insert_text((50, 100), "CBC 500")
    page = doc.new_page()
    for n in range(200):
        page.draw_line((50 + n * 2, 100), (51 + n * 2, 110))
    result = parse_document(doc.tobytes(), "bill.pdf")
    assert [i["charged"] for i in result["line_items"]] == [500.0, 300.0]


def test_a_blank_page_with_a_frame_is_blank(reader):
    doc = fitz.open()
    doc.new_page().insert_text((50, 100), "CBC 500")
    doc.new_page().draw_rect(fitz.Rect(20, 20, 575, 822))
    doc.new_page()
    result = parse_document(doc.tobytes(), "bill.pdf")
    assert Reader.reads == [] and not result["partial"] and result["pages_read"] == 3


# --- Pictures that are broken or far too large ---------------------------------------
BROKEN = [
    {"Filter": "/JPXDecode", "ColorSpace": "null"}, {"Width": "0"}, {"Width": "null"}, {"ColorSpace": "/NoSuchSpace"},
    {"Width": "26000", "Height": "26000"},
]


@pytest.mark.parametrize("keys", BROKEN, ids=[" ".join(k) for k in BROKEN])
def test_a_broken_picture_does_not_lose_the_other_pages(reader, keys):
    pdf = _spoilt(_scan(1, typed=1, mark="Scanned with SampleScanner"), page=1, **keys)
    result = parse_document(pdf, "bill.pdf")
    assert result["extraction_ok"] and 500.0 in [i["charged"] for i in result["line_items"]]
    # Newer versions of the PDF library can draw some of these pages; the others are reported.
    assert result["partial"] or len(result["line_items"]) == 2


def test_a_picture_that_decodes_to_nothing_is_reported(reader):
    """OCR reads only the mark of the scanner app then."""
    doc = fitz.open(stream=_scan(1, mark="Scanned with SampleScanner"))
    doc.update_stream(doc[0].get_images()[0][0], b"not a picture", compress=False, new=True)
    doc.xref_set_key(doc[0].get_images()[0][0], "Filter", "/DCTDecode")
    doc.xref_set_key(doc[0].get_images()[0][0], "DecodeParms", "null")
    result = parse_document(doc.tobytes(), "bill.pdf")
    assert result["partial"] and result["pages_read"] == 0


def test_a_page_that_cannot_be_examined_is_reported(reader, monkeypatch):
    real = ocr_module.assess_text_layer

    def assess(text):
        if "CBC" not in text:
            raise RuntimeError("damaged")
        return real(text)

    monkeypatch.setattr(ocr_module, "assess_text_layer", assess)
    result = parse_document(_scan(1, typed=1), "bill.pdf")
    assert [i["charged"] for i in result["line_items"]] == [500.0]
    assert result["partial"] and result["skipped_reasons"] == {"page_unreadable": 1}


def test_a_huge_picture_is_refused_before_it_is_decoded(reader, monkeypatch):
    def forbidden(*args, **kwargs):
        raise AssertionError("decodes the picture")

    monkeypatch.setattr(fitz.Page, "get_image_rects", forbidden)
    monkeypatch.setattr(fitz.Page, "get_pixmap", forbidden)
    pdf = _spoilt(_scan(1, mark="Scanned with SampleScanner"), Width="20000", Height="20000")
    assert parse_document(pdf, "bill.pdf")["skipped_reasons"] == {"unsafe_page_image": 1}


def test_a_picture_that_hides_its_size_is_refused_before_it_is_decoded(reader, monkeypatch):
    """The size in a JPEG 2000 file may be far above the size that the PDF gives for it."""
    import io

    from PIL import Image

    out = io.BytesIO()
    Image.new("L", (3000, 3000), 255).save(out, "JPEG2000")
    monkeypatch.setattr(ocr_module, "MAX_EMBEDDED_IMAGE_PIXELS", 1_000_000)
    doc = fitz.open(stream=_scan(1))
    xref = doc[0].get_images()[0][0]
    doc.update_stream(xref, out.getvalue(), compress=False, new=True)
    doc.xref_set_key(xref, "Filter", "/JPXDecode")
    doc.xref_set_key(xref, "DecodeParms", "null")
    monkeypatch.setattr(fitz.Page, "get_image_info", lambda *a, **k: pytest.fail("decodes the picture"))
    assert parse_document(doc.tobytes(), "bill.pdf")["skipped_reasons"] == {"unsafe_page_image": 1}


def test_many_large_pictures_on_one_page_are_refused_together(reader, monkeypatch):
    monkeypatch.setattr(ocr_module, "MAX_PAGE_PICTURE_PIXELS", 500_000)
    doc = fitz.open()
    page = doc.new_page()
    for n in range(3):
        sheet = fitz.Pixmap(fitz.csGRAY, fitz.IRect(0, 0, 500, 500))
        sheet.clear_with(n)
        page.insert_image(page.rect, pixmap=sheet)
    assert parse_document(doc.tobytes(), "bill.pdf")["skipped_reasons"] == {"unsafe_page_image": 1}


def test_a_wrong_second_language_setting_does_not_stop_a_good_reading(reader, monkeypatch):
    monkeypatch.setenv("OCR_FALLBACK_LANGUAGES", "xx")
    assert parse_document(_picture(), "photo.png")["extraction_ok"]


# --- The second look -----------------------------------------------------------------
def _page_png(height=1000, width=700):
    import cv2

    return cv2.imencode(".png", np.full((height, width, 3), 255, np.uint8))[1].tobytes()


def test_a_failure_in_the_second_look_keeps_the_first_reading(reader, monkeypatch):
    def readtext(self, image):
        Reader.reads.append(image.shape)
        if len(Reader.reads) > 1:
            raise RuntimeError("engine")
        return [(BOX, "ECG 300", 0.5)]

    monkeypatch.setattr(Reader, "readtext", readtext)
    result = parse_document(_page_png(), "photo.png")
    assert len(Reader.reads) == 2 and [i["charged"] for i in result["line_items"]] == [300.0]


def test_confident_figures_without_words_are_looked_at_the_other_way_up(reader, monkeypatch):
    looks = []
    monkeypatch.setattr(ocr_module, "_best_turn", lambda reader, img, turns, *rest: looks.append(turns) or 0)
    Reader.lines = [("8", 0.99), ("0 8 8", 0.97), ("IH", 0.9), ("88 0", 0.95), ("80", 0.99)]
    parse_document(_page_png(), "photo.png")
    assert looks and 2 in looks[0]
    looks.clear()
    Reader.lines = [("Room Rent", 0.9), ("4", 0.99), ("500.00", 0.95), ("2,000.00", 0.9), ("CBC", 0.8), ("300.00", 0.9)]
    parse_document(_page_png(), "photo.png")
    assert looks == []
    Reader.lines = [("उपचाराचा खर्च नाकारला", 0.5), ("Nursing Charges", 0.45)]  # faint, but the right way up
    parse_document(_page_png(), "photo.png")
    assert looks == []


class Clock:
    """Each reading of the engine takes ``step`` seconds."""

    def __init__(self, monkeypatch, step):
        self.now = 0.0
        monkeypatch.setattr(ocr_module, "_monotonic", lambda: self.now)
        real = Reader.readtext

        def readtext(reader, image):
            self.now += step
            return real(reader, image)

        monkeypatch.setattr(Reader, "readtext", readtext)


def test_the_devanagari_reader_gets_the_picture_without_smoothing(reader, monkeypatch):
    import cv2

    seen = {}

    def readtext(self, image):
        seen[self.languages] = image
        return [(BOX, "oEu", 0.2)] if "hi" not in self.languages else [(BOX, "खोली भाडे", 0.7)]

    monkeypatch.setattr(Reader, "__init__", lambda self, languages, **kwargs: setattr(self, "languages", tuple(languages)))
    monkeypatch.setattr(Reader, "readtext", readtext)
    monkeypatch.setenv("OCR_FALLBACK_LANGUAGES", "hi,mr,en")
    monkeypatch.setattr(ocr_module, "level_page", lambda image: image)  # there are no lines of print to go by
    grainy = np.clip(np.random.default_rng(4).normal(200, 9, (1000, 700, 1)), 0, 255).astype(np.uint8).repeat(3, axis=2)
    parse_document(cv2.imencode(".png", grainy)[1].tobytes(), "photo.png")
    assert (seen[("en", "hi", "mr")] == grainy).all() and not (seen[("en",)] == grainy).all()


def test_a_picture_is_read_a_limited_number_of_times(reader, monkeypatch):
    """The worst case: print that seems to stand in columns, poor readings, and each way up better than the last."""
    monkeypatch.setenv("OCR_FALLBACK_LANGUAGES", "hi,mr,en")
    monkeypatch.setattr(ocr_module, "may_lie_on_its_side", lambda image: True)

    def readtext(self, image):
        Reader.reads.append(image.shape)
        return [(BOX, "a" * (3 + 2 ** len(Reader.reads)), 0.2 + 0.001 * len(Reader.reads))] + [(BOX, "8", 0.2)] * 20

    monkeypatch.setattr(Reader, "readtext", readtext)
    parse_document(_page_png(), "photo.png")
    assert len(Reader.reads) == ocr_module.MOST_PASSES_PER_PICTURE


@pytest.mark.parametrize("name", ["photo.png", "scan.pdf"])
def test_the_time_limit_stops_second_looks(reader, monkeypatch, name):
    monkeypatch.setenv("OCR_DOCUMENT_BUDGET_SECONDS", "10")
    monkeypatch.setenv("OCR_FALLBACK_LANGUAGES", "hi,mr,en")
    Reader.lines = [("ECG 300", 0.3)]
    Clock(monkeypatch, step=11)
    result = parse_document(_page_png() if name == "photo.png" else _scan(1), name)
    assert len(Reader.reads) == 1 and [i["charged"] for i in result["line_items"]] == [300.0]


# --- Small files that ask for much work, and scans beside a few typed words ----------------
def test_a_photographed_receipt_on_part_of_the_page_is_read(reader):
    doc = fitz.open()
    page = doc.new_page()
    page.insert_image(fitz.Rect(100, 200, 480, 740), stream=_picture())
    page.insert_text((100, 180), "Receipt attached")
    assert [i["charged"] for i in parse_document(doc.tobytes(), "bill.pdf")["line_items"]] == [300.0]


def test_letters_drawn_as_shapes_beside_a_page_number_are_read(reader):
    doc = fitz.open()
    page = doc.new_page()
    for n in range(200):
        page.draw_line((50 + n * 2, 100), (51 + n * 2, 110))
    page.insert_text((280, 820), "Page 1 of 1")
    assert [i["charged"] for i in parse_document(doc.tobytes(), "bill.pdf")["line_items"]] == [300.0]


def test_a_picture_drawn_many_times_counts_every_time(reader, monkeypatch):
    monkeypatch.setattr(ocr_module, "MAX_PAGE_PICTURE_PIXELS", 500_000)  # the picture has 252,000
    doc = fitz.open()
    page = doc.new_page()
    for n in range(3):
        page.insert_image(fitz.Rect(0, 250 * n, 595, 250 * n + 240), stream=_picture())
    assert len({image[0] for image in page.get_images()}) == 1
    assert parse_document(doc.tobytes(), "bill.pdf")["skipped_reasons"] == {"unsafe_page_image": 1}


def _all_pages_list_all_pictures(pages):
    import cv2

    doc = fitz.open()
    for n in range(pages):
        image = np.full((600, 420, 3), 250 - n, np.uint8)
        cv2.putText(image, f"ECG {n}", (40, 100), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 2)
        page = doc.new_page()
        page.insert_image(page.rect, stream=cv2.imencode(".png", image)[1].tobytes())
    names = [(page.get_images()[0][7], page.get_images()[0][0]) for page in doc]
    listed = " ".join(f"/P{n} {xref} 0 R" for n, (_, xref) in enumerate(names))
    for n, page in enumerate(doc):
        doc.xref_set_key(page.xref, "Resources", f"<</XObject<<{listed}>>>>")
        content = page.get_contents()[0]
        doc.update_stream(content, f"q 595 0 0 842 0 0 cm /P{n} Do Q".encode())
        page.set_contents(content)
    return doc.tobytes()


def test_a_list_of_pictures_shared_by_all_pages_does_not_stop_a_scan(reader, monkeypatch):
    monkeypatch.setattr(ocr_module, "MAX_PAGE_PICTURE_PIXELS", 500_000)
    result = parse_document(_all_pages_list_all_pictures(4), "bill.pdf")
    assert result["pages_read"] == 4 and not result["partial"]


def test_the_search_for_damaged_pictures_decodes_no_more_than_a_page_may_hold(reader, monkeypatch):
    monkeypatch.setattr(ocr_module, "MAX_PAGE_PICTURE_PIXELS", 500_000)
    pdf, decoded = _all_pages_list_all_pictures(4), []

    class Counting(fitz.Pixmap):
        def __init__(self, *args, **kwargs):
            decoded.append(args)
            super().__init__(*args, **kwargs)

    monkeypatch.setattr(fitz, "Pixmap", Counting)
    assert parse_document(pdf, "bill.pdf")["pages_read"] == 4
    assert 4 <= len([args for args in decoded if len(args) == 2 and isinstance(args[1], int)]) <= 8


@pytest.mark.parametrize("place", ["name stored apart", "short key", "soft mask"])
def test_a_hidden_jpeg_2000_picture_is_refused_before_it_is_decoded(reader, monkeypatch, place):
    import io

    from PIL import Image

    out = io.BytesIO()
    Image.new("L", (3000, 3000), 255).save(out, "JPEG2000")
    monkeypatch.setattr(ocr_module, "MAX_EMBEDDED_IMAGE_PIXELS", 1_000_000)
    doc = fitz.open(stream=_scan(1, mark="Scanned with SampleScanner"))
    scan = doc[0].get_images()[0][0]
    xref = scan
    if place == "soft mask":
        xref = doc.get_new_xref()
        doc.update_object(xref, "<</Type/XObject/Subtype/Image/Width 420/Height 600/ColorSpace/DeviceGray/BitsPerComponent 8>>")
        doc.xref_set_key(scan, "SMask", f"{xref} 0 R")
    doc.update_stream(xref, out.getvalue(), compress=False, new=True)
    doc.xref_set_key(xref, "DecodeParms", "null")
    if place == "name stored apart":
        name = doc.get_new_xref()
        doc.update_object(name, "/JPXDecode")
        doc.xref_set_key(xref, "Filter", f"[{name} 0 R]")
    else:
        doc.xref_set_key(xref, "Filter", "null" if place == "short key" else "/JPXDecode")
        if place == "short key":
            doc.xref_set_key(xref, "F", "/JPXDecode")
    monkeypatch.setattr(fitz.Page, "get_image_info", lambda *a, **k: pytest.fail("decodes the picture"))
    assert parse_document(doc.tobytes(), "bill.pdf")["skipped_reasons"] == {"unsafe_page_image": 1}


def test_the_strokes_of_a_form_are_not_listed(reader, monkeypatch):
    """Forms that draw each other can hold millions of strokes in a few bytes."""
    drawn = fitz.open()
    drawn.new_page().draw_line((50, 100), (90, 110))
    doc = fitz.open()
    page = doc.new_page()
    page.show_pdf_page(page.rect, drawn, 0)
    monkeypatch.setattr(fitz.Page, "get_bboxlog", lambda *a, **k: pytest.fail("lists the strokes"))
    assert [i["charged"] for i in parse_document(doc.tobytes(), "bill.pdf")["line_items"]] == [300.0]


def test_looking_at_the_pages_has_a_time_limit(reader, monkeypatch):
    now = [0.0]
    real = ocr_module.assess_text_layer

    def slow(text):
        now[0] += 20.0
        return real(text)

    monkeypatch.setattr(ocr_module, "_monotonic", lambda: now[0])
    monkeypatch.setattr(ocr_module, "assess_text_layer", slow)
    result = parse_document(_scan(0, typed=5), "bill.pdf")
    assert result["pages_read"] == 2 and result["partial"]
    assert result["skipped_reasons"] == {"not_examined": 3}


def _forms_in_forms(levels, times=10, innermost="picture", wrap="", outer=0):
    """A page that draws one small thing ``times ** levels`` times, through forms that draw each other."""
    doc = fitz.open()
    page = doc.new_page()
    page.insert_text((60, 100), "Discharge summary of a sample patient")
    xref = doc.get_new_xref()
    if innermost == "picture":
        doc.update_object(xref, "<</Type/XObject/Subtype/Image/Width 1/Height 1/ColorSpace/DeviceGray/BitsPerComponent 8>>")
        doc.update_stream(xref, b"a")
    else:
        doc.update_object(xref, "<</Type/XObject/Subtype/Form/BBox[0 0 9 9]>>")
        doc.update_stream(xref, b"0 0 m 5 5 l S " * times)
    for times in [times] * levels + [1] * outer:
        form = doc.get_new_xref()
        doc.update_object(form, f"<</Type/XObject/Subtype/Form/BBox[0 0 9 9]/Resources<</XObject<</X {xref} 0 R>>>>>>")
        doc.update_stream(form, b"/X Do " * times)
        xref = form
    content = doc.get_new_xref()
    doc.update_object(content, "<<>>")
    if wrap == "pattern":
        tile = doc.get_new_xref()
        doc.update_object(tile, f"<</Type/Pattern/PatternType 1/PaintType 1/TilingType 1/BBox[0 0 9 9]/XStep 9/YStep 9/Resources<</XObject<</X {xref} 0 R>>>>>>")
        doc.update_stream(tile, b"/X Do")
        doc.xref_set_key(page.xref, "Resources", f"<</Pattern<</P {tile} 0 R>>>>")
        doc.update_stream(content, b"/Pattern cs /P scn 0 0 9 9 re f")
    elif wrap == "soft mask":
        state = doc.get_new_xref()
        doc.update_object(state, f"<</Type/ExtGState/SMask<</S/Luminosity/G {xref} 0 R>>>>")
        doc.xref_set_key(page.xref, "Resources", f"<</ExtGState<</G {state} 0 R>>>>")
        doc.update_stream(content, b"/G gs 0 0 9 9 re f")
    else:
        doc.xref_set_key(page.xref, "Resources", f"<</XObject<</X {xref} 0 R>>>>")
        doc.update_stream(content, b"/X Do")
    page.set_contents(content)
    return doc.tobytes()


@pytest.mark.parametrize(
    "keys",
    [{}, {"innermost": "strokes"}, {"wrap": "pattern"}, {"wrap": "soft mask"}, {"outer": 100}],
    ids=["picture", "strokes", "pattern", "soft mask", "deep"],
)
def test_forms_that_multiply_what_they_draw_are_refused_before_anything_is_listed(reader, monkeypatch, keys):
    pdf = _forms_in_forms(7, **keys)
    assert len(pdf) < 40_000
    for name in ("get_image_info", "get_bboxlog", "get_text"):
        monkeypatch.setattr(fitz.Page, name, lambda *a, **k: pytest.fail("lists ten million pictures"))
    assert parse_document(pdf, "bill.pdf")["skipped_reasons"] == {"unsafe_page_image": 1}


def test_a_few_forms_in_forms_are_an_ordinary_page(reader):
    doc = fitz.open(stream=_forms_in_forms(2))
    doc[0].insert_text((60, 300), "\n".join(f"Injection {n} 100" for n in range(20)))
    result = parse_document(doc.tobytes(), "bill.pdf")
    assert len(result["line_items"]) == 20 and not result["partial"]


def test_forms_that_draw_themselves_do_not_hang(reader):
    doc = fitz.open(stream=_forms_in_forms(1))
    form = doc[0].get_xobjects()[0][0]
    doc.xref_set_key(form, "Resources", f"<</XObject<</X {form} 0 R>>>>")
    assert parse_document(doc.tobytes(), "bill.pdf")["pages_total"] == 1


def test_drawings_that_cannot_be_followed_do_not_lose_a_typed_page(reader, monkeypatch):
    import kadi.ocr.pdf_pictures as pictures

    monkeypatch.setattr(pictures, "_refs", lambda text: 1 / 0)
    result = parse_document(_scan(0, typed=1), "bill.pdf")
    assert [i["charged"] for i in result["line_items"]] == [500.0] and not result["partial"]


@pytest.mark.parametrize("line", ["Verified by desk 1", "Token fee 1.00"])
def test_a_tiny_typed_amount_on_a_scan_does_not_pass_for_a_whole_bill(reader, line):
    doc = fitz.open(stream=_scan(1))
    doc[0].insert_text((60, 300), line)
    assert parse_document(doc.tobytes(), "bill.pdf")["skipped_reasons"] == {"picture_behind_text": 1}


def test_a_damaged_picture_late_in_a_shared_list_is_reported(reader, monkeypatch):
    monkeypatch.setattr(ocr_module, "MAX_PAGE_PICTURE_PIXELS", 500_000)
    doc = fitz.open(stream=_all_pages_list_all_pictures(5))
    content = doc[4].read_contents()
    name = content.split(b"/")[1].split()[0].decode()
    xref = next(image[0] for image in doc[4].get_images() if image[7] == name)
    doc.update_stream(xref, b"not a picture", compress=False, new=True)
    doc.xref_set_key(xref, "Filter", "/DCTDecode")
    doc.xref_set_key(xref, "DecodeParms", "null")
    doc[4].insert_text((200, 830), "ECG 300", fontsize=8)
    result = parse_document(doc.tobytes(), "bill.pdf")
    assert result["pages_read"] == 4 and result["partial"]


def test_an_upright_page_with_straight_columns_is_not_turned_both_ways(reader, monkeypatch):
    monkeypatch.setattr(ocr_module, "may_lie_on_its_side", lambda image: True)
    Reader.lines = [("Complete Blood Count", 0.9)] * 8
    parse_document(_page_png(), "bill.png")
    assert len(Reader.reads) == 2  # a strip and the page
