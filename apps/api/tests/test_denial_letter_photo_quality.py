"""A poor photo of a letter is flagged or refused instead of being shown as a confident reading."""

import asyncio

from app.services import denial_letter as service

LETTER = "Sample Insurer Ltd\nPolicy No: SYN-POL-4455\nClaim No: SYN-CLM-9021\nAmount claimed: Rs. 85,000\n"


def _parsed(text, confidences):
    return {"extraction_ok": True, "full_text_content": text, "partial": False,
            "ocr_segments": [{"text": "x", "confidence": c} for c in confidences]}


def _run(monkeypatch, parsed):
    monkeypatch.setattr(service, "parse_document", lambda **_: parsed)
    return asyncio.run(service.read_denial_letter(b"x", "photo.jpg"))


def test_a_clear_photo_is_read_normally(monkeypatch):
    r = _run(monkeypatch, _parsed(LETTER, [0.9, 0.85, 0.95]))
    assert r.status == "read" and r.message is None


def test_a_dim_photo_is_flagged_partly_read_with_a_retake_message(monkeypatch):
    r = _run(monkeypatch, _parsed(LETTER, [0.5, 0.45, 0.4]))
    assert r.status == "partly_read" and r.message == service.LOW_QUALITY_MESSAGE
    assert r.facts.policy_number.value == "SYN-POL-4455"  # still shown, but to be checked


def test_garbage_from_a_very_poor_photo_is_refused_not_shown_empty(monkeypatch):
    r = _run(monkeypatch, _parsed("l1 ~~ o0 ;; ..", [0.2, 0.25, 0.1]))
    assert r.status == "unreadable" and r.message == service.UNREADABLE_MESSAGE
    assert r.facts.policy_number.state.value == "not_found"


def test_plain_text_has_no_confidence_and_is_never_flagged(monkeypatch):
    r = _run(monkeypatch, {"extraction_ok": True, "full_text_content": LETTER, "partial": False, "ocr_segments": []})
    assert r.status == "read"


# The retake wording names the real cause. `note` is what the apps use; the web and mobile screens do not show
# `message`, and before this their own text said "only part of this document" for a blurry photo.

def _with(second_pass, confidences, text=LETTER, **extra):
    return {**_parsed(text, confidences), "ocr_second_pass": second_pass, **extra}


def test_a_clear_photo_has_no_note(monkeypatch):
    r = _run(monkeypatch, _with(None, [0.9, 0.9]))
    assert r.note is None


def test_a_dim_english_photo_is_hard_to_read(monkeypatch):
    r = _run(monkeypatch, _with(None, [0.5, 0.45]))
    assert r.status == "partly_read" and r.note == "low_quality" and r.message == service.LOW_QUALITY_MESSAGE


def test_a_partial_document_says_partial_even_when_the_photo_is_dim(monkeypatch):
    r = _run(monkeypatch, _with(None, [0.5, 0.45], partial=True))
    assert r.note == "partial" and r.message == service.PARTIAL_MESSAGE


def test_garbage_after_the_second_pass_says_hindi_and_marathi_were_tried(monkeypatch):
    r = _run(monkeypatch, _with("ran", [0.2, 0.25], text="l1 ~~ o0 ;; .."))
    assert r.status == "unreadable" and r.note == "script_tried" and r.message == service.SCRIPT_TRIED_MESSAGE
    assert "Hindi" in r.message and "Marathi" in r.message


def test_garbage_with_no_second_pass_says_the_script_may_not_be_enabled(monkeypatch):
    for state in ("off", "unavailable"):
        r = _run(monkeypatch, _with(state, [0.2, 0.25], text="l1 ~~ o0 ;; .."))
        assert r.status == "unreadable" and r.note == "script_not_enabled" and r.message == service.SCRIPT_NOT_ENABLED_MESSAGE


def test_the_second_pass_that_read_it_well_leaves_no_note(monkeypatch):
    r = _run(monkeypatch, _with("ran", [0.7, 0.66]))
    assert r.status == "read" and r.note is None


def test_a_dim_reading_after_the_second_pass_is_flagged_for_checking(monkeypatch):
    r = _run(monkeypatch, _with("ran", [0.5, 0.45]))
    assert r.status == "partly_read" and r.note == "script_tried"


def test_a_failed_extraction_with_the_second_pass_names_it(monkeypatch):
    parsed = {"extraction_ok": False, "extraction_error": "No text could be recognised in the image.", "ocr_second_pass": "ran"}
    r = _run(monkeypatch, parsed)
    assert r.status == "unreadable" and r.note == "script_tried"


def test_a_failed_extraction_that_is_not_a_photo_keeps_the_plain_message(monkeypatch):
    r = _run(monkeypatch, {"extraction_ok": False, "extraction_error": "x"})
    assert r.status == "unreadable" and r.note is None and r.message == service.UNREADABLE_MESSAGE
