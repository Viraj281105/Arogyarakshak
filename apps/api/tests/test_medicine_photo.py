"""POST /api/v1/dawacheck/medicines/read (plan item M4, ADR-078). Every pack and prescription here is invented."""

import logging
import time

import pytest
from fastapi.testclient import TestClient

from app.config import settings
from app.main import app
from app.services import medicine_photo, policy_clause
from tests import test_denial_letter_retention as retention
from tests.auth_test_client import AuthAwareTestClient

URL = "/api/v1/dawacheck/medicines/read"
client = AuthAwareTestClient(app)
anonymous = TestClient(app)

STRIP = "Paracetamol Tablets IP 650 mg\nEach uncoated tablet contains:\nParacetamol IP 650 mg\nExcipients q.s.\nMRP Rs. 30.75 for 15 Tablets\n"
RX = "Dr. A. Rao\nRx\nTab Paracetamol 500 mg 1-0-1\nT@b C1op 7S mg\nStop Tab Aspirin 75 mg\n"


def _read(content=STRIP, kind="pack", name="strip.txt"):
    content = content.encode() if isinstance(content, str) else content
    return client.post(URL, data={"kind": kind}, files={"file": (name, content, "application/octet-stream")})


def test_a_signed_out_caller_is_refused():
    assert anonymous.post(URL, data={"kind": "pack"}, files={"file": ("s.txt", b"x", "text/plain")}).status_code == 401


def test_a_strip_gives_one_line_to_confirm_with_the_words_it_came_from():
    response = _read()
    assert response.status_code == 200, response.text
    assert response.headers["cache-control"] == "no-store"
    body = response.json()
    assert (body["status"], body["requires_confirmation"], body["several"], body["unread"]) == ("read", True, False, [])
    medicine = body["medicines"][0]
    line = {k: v for k, v in medicine["line"].items() if v is not None}
    assert line == {"name": "Paracetamol", "strength": "650 mg", "form": "tablet", "quantity": "1", "quantity_unit": "pack", "pack_size": "15", "pack_unit": "tablet",
                    "amount_paid": "30.75"}
    assert medicine["name_words"] in STRIP and "650 mg" in medicine["strength_words"] and "30.75" in medicine["price_words"]


def test_the_line_goes_into_the_bill_check_as_it_is():
    line = _read().json()["medicines"][0]["line"]
    checked = client.post("/api/v1/dawacheck/check-bill", json={"lines": [{**line, "release": "PLAIN"}]})
    assert checked.status_code == 200 and checked.json()["lines"][0]["status"] != "NOT_COMPARED"


def test_a_prescription_gives_each_medicine_and_the_lines_that_were_not_read():
    body = _read(RX, "prescription").json()
    assert [(m["line"]["name"], m["line"]["strength"], m["line"]["form"], m["line"]["amount_paid"]) for m in body["medicines"]] == [("Paracetamol", "500 mg", "tablet", None)]
    assert body["medicines"][0]["name_words"] == "Tab Paracetamol 500 mg 1-0-1" and body["medicines"][0]["price_words"] is None
    assert body["unread"] == ["T@b C1op 7S mg", "Stop Tab Aspirin 75 mg"]


def test_several_readings_are_given_to_choose_from():
    medicine = _read(STRIP.replace("IP 650 mg\nEach", "IP 500 mg\nEach") + "MRP Rs. 35.00").json()["medicines"][0]
    assert medicine["line"]["strength"] is None and medicine["strength_choices"] == ["650 mg", "500 mg"] and medicine["strength_words"] is None
    assert medicine["line"]["amount_paid"] is None and medicine["price_choices"] == ["30.75", "35.00"]


def test_two_medicines_and_a_broken_one_are_said():
    both = _read(STRIP + "Each capsule contains: Omeprazole IP 20 mg").json()
    assert both["several"] is True and both["medicines"] == []
    broken = _read("Each tablet contains:\nParacetamol IP 500 mg\nCaff3!ne IP 65 mg\nExcipients q.s.\nMRP Rs. 20.00").json()
    assert broken["unread"] == ["Caff3!ne IP 65 mg"]
    assert (broken["medicines"][0]["line"]["name"], broken["medicines"][0]["line"]["amount_paid"]) == ("", "20.00")


def test_a_photo_without_a_medicine_gives_none():
    body = _read("The meeting is on Monday.").json()
    assert (body["status"], body["medicines"], body["unread"], body["several"]) == ("read", [], [], False)


def test_what_may_not_be_sent(monkeypatch):
    assert _read(kind="x_ray").status_code == 422
    assert client.post(URL, data={"kind": "pack"}).status_code == 422
    assert _read(name="strip.exe").status_code == 415
    assert _read(b"").status_code == 400
    monkeypatch.setattr(settings, "max_upload_bytes", 64)
    assert _read(b"a" * 65).status_code == 413


def _parsed(monkeypatch, **fields):
    answer = {"extraction_ok": True, "full_text_content": STRIP, "page_texts": [], "pages_total": 1, "pages_read": 1, **fields}
    monkeypatch.setattr(policy_clause, "parse_document", lambda **_: answer)


def test_how_well_the_photo_was_read_is_said(monkeypatch):
    assert _read(b" \n ").json()["status"] == "unreadable"
    _parsed(monkeypatch, ocr_segments=[{"confidence": 0.3}])
    body = _read(b"x", name="s.png").json()
    assert (body["status"], body["note"]) == ("partly_read", "low_quality")
    _parsed(monkeypatch, page_texts=[STRIP, "", ""], pages_total=3, pages_read=1)
    body = _read(b"x", name="s.pdf").json()
    assert (body["status"], body["note"], body["pages_read"], body["pages_total"]) == ("partly_read", "partial", 1, 3)
    _parsed(monkeypatch, extraction_ok=False, extraction_error=policy_clause.OCR_BUSY_MESSAGE)
    response = _read(b"x", name="s.png")
    assert response.status_code == 503 and response.headers["retry-after"]


def test_a_very_long_text_is_read_in_part(monkeypatch):
    _parsed(monkeypatch, page_texts=[STRIP, "x" * medicine_photo.MAX_CHARS], pages_total=2, pages_read=2)
    body = _read(b"x", name="s.pdf").json()
    assert (body["status"], body["pages_read"], body["medicines"][0]["line"]["name"]) == ("partly_read", 1, "Paracetamol")


@pytest.mark.parametrize("kind", ["pack", "prescription"])
def test_nothing_of_the_photo_is_kept_or_logged(kind, caplog, monkeypatch):
    markers = ("ZQXmedicine", "ZQXpatient")
    monkeypatch.setattr(retention, "MARKERS", markers)
    client.auth_headers()
    started = time.time() - 2
    text = (STRIP if kind == "pack" else RX).replace("Paracetamol", "ZQXmedicine")
    with caplog.at_level(logging.DEBUG):
        assert _read(text, kind, "ZQXpatient.txt").json()["medicines"][0]["line"]["name"] == "ZQXmedicine"
    assert not [m for m in markers if m in caplog.text]
    assert not [m for m in markers if m in retention._dump_database()]
    assert not retention._files_containing_markers(retention._scan_dirs(), since=started)
