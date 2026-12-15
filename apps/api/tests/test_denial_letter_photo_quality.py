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
