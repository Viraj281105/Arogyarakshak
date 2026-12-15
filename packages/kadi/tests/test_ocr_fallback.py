"""Second OCR pass for photographed Devanagari letters (OCR_FALLBACK_LANGUAGES).

Measured on generated letters: with ``hi,mr,en`` loaded for every image, English letters get worse (mean
confidence 0.79 to 0.55), and with English only a Devanagari letter comes back as garbage (0.2 to 0.3). So the
English reader runs first, and the Devanagari reader runs only when that reading is garbage. All readers are fakes.
"""

import numpy as np
import pytest

import kadi.ocr.ocr_parser as ocr_module
from kadi.ocr.ocr_parser import OCRModelsUnavailableError, get_ocr_fallback_languages, parse_document

BOX = [(0.0, 0.0), (10.0, 0.0), (10.0, 5.0), (0.0, 5.0)]
ENV = ("OCR_LANGUAGES", "OCR_FALLBACK_LANGUAGES", "OCR_FALLBACK_CONFIDENCE")


class ScriptedReader:
    """A reader whose reading depends on the language set it was built with."""

    readings = {}
    built = []
    fail_for = set()

    def __init__(self, languages, gpu=False, **kwargs):
        key = tuple(sorted(languages))
        if key in ScriptedReader.fail_for:
            raise RuntimeError("weights missing")
        self.key = key
        ScriptedReader.built.append(key)

    def readtext(self, image):
        return [(BOX, text, conf) for text, conf in ScriptedReader.readings[self.key]]


@pytest.fixture
def scripted(monkeypatch):
    import easyocr

    ScriptedReader.built = []
    ScriptedReader.fail_for = set()
    ScriptedReader.readings = {}
    monkeypatch.setattr(easyocr, "Reader", ScriptedReader)
    monkeypatch.setattr(ocr_module, "_easyocr_readers", {})
    for name in ENV:
        monkeypatch.delenv(name, raising=False)
    yield ScriptedReader
    ocr_module._easyocr_readers.clear()


def _png() -> bytes:
    import cv2

    ok, buf = cv2.imencode(".png", np.zeros((20, 40, 3), np.uint8))
    assert ok
    return buf.tobytes()


EN = ("en",)
DEVANAGARI = ("en", "hi", "mr")
GARBAGE = [("Taf ;t VRai 44#t", 0.22), ("ql Aof4 477", 0.21)]
CLEAR_ENGLISH = [("Claim Decision Notice", 0.93), ("Policy Number: HH-IND-2022-828947", 0.88)]
HINDI = [("दावा निर्णय सूचना", 0.71), ("पॉलिसी क्रमांक: HH-MED-2025-599226", 0.66)]


def test_the_fallback_is_off_unless_it_is_set(scripted, monkeypatch):
    assert get_ocr_fallback_languages() == ()
    scripted.readings = {EN: GARBAGE}
    result = parse_document(_png(), "letter.png")
    assert scripted.built == [EN]
    assert "Taf" in result["full_text_content"]


def test_a_clear_english_reading_never_loads_the_devanagari_reader(scripted, monkeypatch):
    monkeypatch.setenv("OCR_FALLBACK_LANGUAGES", "hi,mr,en")
    scripted.readings = {EN: CLEAR_ENGLISH, DEVANAGARI: HINDI}
    result = parse_document(_png(), "letter.png")
    assert scripted.built == [EN]
    assert "Claim Decision Notice" in result["full_text_content"]


def test_a_garbage_reading_is_read_again_with_the_devanagari_reader(scripted, monkeypatch):
    monkeypatch.setenv("OCR_FALLBACK_LANGUAGES", "hi,mr,en")
    scripted.readings = {EN: GARBAGE, DEVANAGARI: HINDI}
    result = parse_document(_png(), "letter.png")
    assert scripted.built == [EN, DEVANAGARI]
    assert "दावा निर्णय सूचना" in result["full_text_content"]
    assert [round(s["confidence"], 2) for s in result["ocr_segments"]] == [0.71, 0.66]


def test_the_better_reading_wins_even_when_the_fallback_is_worse(scripted, monkeypatch):
    monkeypatch.setenv("OCR_FALLBACK_LANGUAGES", "hi,mr,en")
    scripted.readings = {EN: GARBAGE, DEVANAGARI: [("???", 0.10)]}
    result = parse_document(_png(), "letter.png")
    assert "Taf" in result["full_text_content"]


def test_missing_devanagari_weights_keep_the_first_reading(scripted, monkeypatch):
    monkeypatch.setenv("OCR_FALLBACK_LANGUAGES", "hi,mr,en")
    scripted.fail_for = {DEVANAGARI}
    scripted.readings = {EN: GARBAGE}
    result = parse_document(_png(), "letter.png")
    assert result["extraction_ok"] and "Taf" in result["full_text_content"]


def test_the_threshold_can_be_set(scripted, monkeypatch):
    monkeypatch.setenv("OCR_FALLBACK_LANGUAGES", "hi,mr,en")
    monkeypatch.setenv("OCR_FALLBACK_CONFIDENCE", "0.95")
    scripted.readings = {EN: CLEAR_ENGLISH, DEVANAGARI: [("दावा", 0.99)]}
    result = parse_document(_png(), "letter.png")
    assert scripted.built == [EN, DEVANAGARI]
    assert "दावा" in result["full_text_content"]


def test_fallback_codes_are_checked_like_the_main_setting(monkeypatch):
    monkeypatch.setenv("OCR_FALLBACK_LANGUAGES", " hi , MR,en,hi ")
    assert get_ocr_fallback_languages() == ("hi", "mr", "en")
    monkeypatch.setenv("OCR_FALLBACK_LANGUAGES", "hi,xx")
    with pytest.raises(ocr_module.UnsupportedOCRLanguageError):
        get_ocr_fallback_languages()


def test_the_same_language_set_is_not_run_twice(scripted, monkeypatch):
    monkeypatch.setenv("OCR_FALLBACK_LANGUAGES", "en")
    scripted.readings = {EN: GARBAGE}
    parse_document(_png(), "letter.png")
    assert scripted.built == [EN]


def test_unavailable_error_type_is_exported():
    assert issubclass(OCRModelsUnavailableError, RuntimeError)


# The result says whether the second pass was involved, so the person is told the real cause of a poor reading.

def test_a_clear_english_reading_reports_no_second_pass(scripted, monkeypatch):
    monkeypatch.setenv("OCR_FALLBACK_LANGUAGES", "hi,mr,en")
    scripted.readings = {EN: CLEAR_ENGLISH}
    assert parse_document(_png(), "letter.png")["ocr_second_pass"] is None


def test_garbage_with_the_fallback_off_says_the_script_is_not_enabled(scripted):
    scripted.readings = {EN: GARBAGE}
    assert parse_document(_png(), "letter.png")["ocr_second_pass"] == "off"


def test_garbage_that_was_read_again_says_the_second_pass_ran(scripted, monkeypatch):
    monkeypatch.setenv("OCR_FALLBACK_LANGUAGES", "hi,mr,en")
    scripted.readings = {EN: GARBAGE, DEVANAGARI: [("ql Aof4", 0.2)]}
    assert parse_document(_png(), "letter.png")["ocr_second_pass"] == "ran"


def test_missing_devanagari_weights_say_unavailable(scripted, monkeypatch):
    monkeypatch.setenv("OCR_FALLBACK_LANGUAGES", "hi,mr,en")
    scripted.readings = {EN: GARBAGE}
    scripted.fail_for = {DEVANAGARI}
    assert parse_document(_png(), "letter.png")["ocr_second_pass"] == "unavailable"


def test_a_text_file_has_no_second_pass():
    assert parse_document(b"Policy No: X-1234\n", "letter.txt")["ocr_second_pass"] is None
