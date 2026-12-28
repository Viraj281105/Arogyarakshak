"""POST /api/v1/bimanyay/policy-clause/find (plan item I5, ADR-066). Every policy here is invented."""

import logging
import time

import fitz
import pytest
from fastapi.testclient import TestClient

from app.config import settings
from app.main import app
from app.services import policy_clause as service
from tests import test_denial_letter_retention as retention
from tests.auth_test_client import AuthAwareTestClient

URL = "/api/v1/bimanyay/policy-clause/find"
client = AuthAwareTestClient(app)
anonymous = TestClient(app)

POLICY = (
    "INVENTED TEST DOCUMENT\n7. Conditions\n7.1 Disclosure of Information\nThe policy ends if ZQXsecret facts were left out.\n"
    "7.2 Notice\nTell us within two days.\n"
)
CLAUSE = "Clause 7.1 (Disclosure of Information)"


def _file(content=POLICY.encode(), name="policy.txt", reference=CLAUSE):
    return client.post(URL, files={"file": (name, content, "application/octet-stream")}, data={"clause_reference": reference})


def _text(text=POLICY, reference=CLAUSE):
    return client.post(URL, data={"clause_reference": reference, "policy_text": text})


def test_signed_out_caller_is_refused():
    assert anonymous.post(URL, data={"clause_reference": CLAUSE, "policy_text": POLICY}).status_code == 401


@pytest.mark.parametrize("send", [_file, _text])
def test_the_clause_comes_back_word_for_word(send):
    response = send()
    assert response.status_code == 200, response.text
    assert response.headers["cache-control"] == "no-store"
    body = response.json()
    assert body["status"] == "read" and body["requires_confirmation"] is True and body["result"]["status"] == "found"
    clause = body["result"]["clauses"][0]
    assert clause["heading"] == "7.1 Disclosure of Information" and clause["under"] == "7. Conditions"
    assert "".join(p["text"] for p in clause["passages"]) in POLICY


def test_a_pdf_gives_the_page():
    doc = fitz.open()
    for lines in (["1. Terms", "Words we use."], POLICY.splitlines()):
        page = doc.new_page()
        for row, line in enumerate(lines):
            page.insert_text((50, 60 + 16 * row), line)
    body = _file(doc.tobytes(), "policy.pdf").json()
    assert body["pages_total"] == body["pages_read"] == 2
    assert [p["page"] for p in body["result"]["clauses"][0]["passages"]] == [2]


def test_what_is_not_there_is_not_found():
    result = _text(reference="Clause 8.4").json()["result"]
    assert result["status"] == "not_found" and result["reason"] == "not_there" and result["clauses"] == []


def test_a_title_under_another_number_is_a_mismatch():
    result = _text(reference="Clause 7.2 (Disclosure of Information)").json()["result"]
    assert result["status"] == "mismatch" and [c["number"] for c in result["clauses"]] == ["7.2", "7.1"]


def test_the_upload_rules_are_those_of_the_letter(monkeypatch):
    assert _file(b"x", name="policy.exe").status_code == 415
    assert _file(b"").status_code == 400
    monkeypatch.setattr(settings, "max_upload_bytes", 64)
    assert _file(b"a" * 65).status_code == 413


def test_either_a_file_or_text():
    assert client.post(URL, data={"clause_reference": CLAUSE}).status_code == 400
    both = client.post(URL, files={"file": ("p.txt", b"7.1 x", "text/plain")}, data={"clause_reference": CLAUSE, "policy_text": POLICY})
    assert both.status_code == 400
    assert client.post(URL, data={"policy_text": POLICY}).status_code == 422
    assert _text(reference="7" * 301).status_code == 422
    assert _text(text="a" * (service.MAX_TYPED_POLICY_CHARS + 1)).status_code == 422


def test_an_unreadable_policy_is_said():
    body = _file(b"  \n ").json()
    assert body["status"] == "unreadable" and body["result"] is None


def _parsed(**fields):
    return {"extraction_ok": True, "full_text_content": POLICY, "page_texts": [], "pages_total": 1, "pages_read": 1, **fields}


def test_pages_that_were_not_read_are_said(monkeypatch):
    monkeypatch.setattr(service, "parse_document", lambda **_: _parsed(page_texts=[POLICY, "", ""], pages_total=3, pages_read=1))
    body = _file(name="p.pdf", reference="Clause 9.9").json()
    assert (body["status"], body["note"], body["pages_read"], body["pages_total"]) == ("partly_read", "partial", 1, 3)
    assert body["result"]["status"] == "not_found"


def test_a_photo_that_was_hard_to_read_is_said(monkeypatch):
    monkeypatch.setattr(service, "parse_document", lambda **_: _parsed(ocr_segments=[{"confidence": 0.3}]))
    body = _file(name="p.png").json()
    assert (body["status"], body["note"]) == ("partly_read", "low_quality")


def test_a_very_long_policy_is_read_in_part(monkeypatch):
    monkeypatch.setattr(service, "MAX_POLICY_CHARS", len(POLICY) + 10)
    monkeypatch.setattr(service, "parse_document", lambda **_: _parsed(page_texts=[POLICY, "x" * 100], pages_total=2, pages_read=2))
    body = _file(name="p.pdf").json()
    assert (body["status"], body["pages_read"], body["result"]["status"]) == ("partly_read", 1, "found")


def test_a_busy_reader_is_503(monkeypatch):
    monkeypatch.setattr(service, "parse_document", lambda **_: {"extraction_ok": False, "extraction_error": service.OCR_BUSY_MESSAGE})
    response = _file()
    assert response.status_code == 503 and response.headers["retry-after"]


def test_nothing_of_the_policy_is_kept_or_logged(caplog, monkeypatch):
    markers = ("ZQXsecret", "ZQXpatient", "ZQXref")
    monkeypatch.setattr(retention, "MARKERS", markers)
    client.auth_headers()
    started = time.time() - 2
    with caplog.at_level(logging.DEBUG):
        assert _file(name="ZQXpatient-policy.txt").json()["result"]["status"] == "found"
        assert _text(reference="ZQXref Clause 7.1").status_code == 200
        _text(text="ZQXsecret" * 40_000)  # refused as too long
    assert not [m for m in markers if m in caplog.text]
    assert not [m for m in markers if m in retention._dump_database()]
    assert not retention._files_containing_markers(retention._scan_dirs(), since=started)
