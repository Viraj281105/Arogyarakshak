"""POST /api/v1/kadi/cases/{case_id}/papers/read (plan item K4, ADR-077). Every paper here is invented."""

import logging
import time

import fitz
import pytest
from fastapi.testclient import TestClient

from app.config import settings
from app.main import app
from app.services import case_papers, policy_clause
from tests import test_denial_letter_retention as retention
from tests.account_helpers import other_account
from tests.auth_test_client import AuthAwareTestClient

client = AuthAwareTestClient(app)
anonymous = TestClient(app)
K = "/api/v1/kadi/cases"

POLICY = "Sahyog General Insurance Company Limited\nPolicy No. : SGI/1234/26\nPolicy Period : 01/04/2026 to 31/03/2027\nSum Insured : Rs. 5,00,000\n"
STAY = "Asha Hospital\nDate of Admission : 20/03/2026\nDate of Discharge : 25/03/2026\nDiagnosis : Dengue fever\n"
RX = "Dr. A. Rao\nDate : 25/03/2026\nRx\nTab Paracetamol 500 mg 1-0-1\nT@b C1op 7S mg\n"


def _case(consent=True) -> str:
    return client.post(K, json={"consent_opt_in": consent}).json()["id"]


def _text(case_id, kind, text):
    return client.post(f"{K}/{case_id}/papers/read", data={"document_type": kind, "paper_text": text})


def _file(case_id, kind, content, name="paper.txt"):
    return client.post(f"{K}/{case_id}/papers/read", data={"document_type": kind}, files={"file": (name, content, "application/octet-stream")})


def _values(body):
    return {f["name"]: f["fact"]["value"] for f in body["reading"]["fields"] if f["fact"]["state"] == "found"}


def _save(case_id, *facts):
    res = client.put(f"{K}/{case_id}/facts", json={"facts": [{"key": k, "value": v, "source": s} for k, v, s in facts]})
    assert res.status_code == 200, res.text


def test_only_the_owner_of_the_case_may_read_into_it():
    case_id = _case()
    data = {"document_type": "policy_schedule", "paper_text": POLICY}
    assert anonymous.post(f"{K}/{case_id}/papers/read", data=data).status_code in (401, 404)
    assert anonymous.post(f"{K}/{case_id}/papers/read", data=data, headers=other_account()).status_code in (403, 404)


@pytest.mark.parametrize("send", [_text, lambda c, k, t: _file(c, k, t.encode())])
def test_each_paper_gives_its_values_with_their_words(send):
    case_id = _case()
    response = send(case_id, "policy_schedule", POLICY)
    assert response.status_code == 200, response.text
    assert response.headers["cache-control"] == "no-store"
    body = response.json()
    assert body["status"] == "read" and body["requires_confirmation"] is True and body["disagreements"] == []
    assert _values(body)["policy_number"] == "SGI/1234/26" and _values(body)["period_end"] == "2027-03-31"
    assert all(f["fact"]["quote"] in POLICY for f in body["reading"]["fields"] if f["fact"]["state"] == "found")
    assert {f["name"]: f["fact_key"] for f in body["reading"]["fields"]}["period_end"] == "policy_end"
    assert _values(send(case_id, "discharge_summary", STAY).json())["diagnosis"] == "Dengue fever"
    lines = send(case_id, "prescription", RX).json()["reading"]["lines"]
    assert [(line["kind"], line["name"]) for line in lines] == [("medicine", "Paracetamol"), ("unread", None)]


def test_reading_keeps_nothing_and_a_confirmed_value_is_kept_with_its_paper():
    case_id = _case()
    _text(case_id, "discharge_summary", STAY)
    assert client.get(f"{K}/{case_id}/facts").json()["facts"] == []
    _save(case_id, ("admission_date", "2026-03-20", "discharge_summary"), ("policy_end", "2027-03-31", "policy_schedule"))
    kept = {f["key"]: (f["value"], f["source"]) for f in client.get(f"{K}/{case_id}/facts").json()["facts"]}
    assert kept == {"admission_date": ("2026-03-20", "discharge_summary"), "policy_end": ("2027-03-31", "policy_schedule")}


def test_a_paper_that_does_not_match_the_case_is_told():
    case_id = _case()
    _save(case_id, ("admission_date", "2026-03-20", "discharge_summary"), ("sum_insured", "300000", "typed"))
    told = _text(case_id, "policy_schedule", POLICY).json()["disagreements"]
    assert [(d["kind"], d["field"], d["other_value"]) for d in told] == [
        ("differs_from_case", "sum_insured", "300000"), ("stay_outside_policy_period", "period_start", "2026-03-20")]


def test_a_case_that_does_not_share_is_read_without_a_comparison():
    body = _text(_case(consent=False), "policy_schedule", POLICY).json()
    assert _values(body)["sum_insured"] == "500000" and body["disagreements"] == []


def test_a_pdf_gives_the_page():
    doc = fitz.open()
    for lines in (["Welcome", "Thank you."], POLICY.splitlines()):
        page = doc.new_page()
        for row, line in enumerate(lines):
            page.insert_text((50, 60 + 16 * row), line)
    body = _file(_case(), "policy_schedule", doc.tobytes(), "policy.pdf").json()
    assert (body["pages_total"], body["pages_read"]) == (2, 2)
    assert {f["page"] for f in body["reading"]["fields"] if f["fact"]["state"] == "found"} == {2}


def test_what_may_not_be_sent():
    case_id = _case()
    url = f"{K}/{case_id}/papers/read"
    assert client.post(url, data={"document_type": "policy_schedule"}).status_code == 400
    assert client.post(url, data={"document_type": "x_ray", "paper_text": "a"}).status_code == 422
    assert client.post(url, data={"paper_text": POLICY}).status_code == 422
    assert _text(case_id, "prescription", "a" * (case_papers.MAX_TYPED_PAPER_CHARS + 1)).status_code == 422
    assert _file(case_id, "prescription", b"x", "paper.exe").status_code == 415
    assert _file(case_id, "prescription", b"").status_code == 400


def test_the_size_limit(monkeypatch):
    monkeypatch.setattr(settings, "max_upload_bytes", 64)
    assert _file(_case(), "prescription", b"a" * 65).status_code == 413


def _parsed(monkeypatch, **fields):
    answer = {"extraction_ok": True, "full_text_content": STAY, "page_texts": [], "pages_total": 1, "pages_read": 1, **fields}
    monkeypatch.setattr(policy_clause, "parse_document", lambda **_: answer)


def test_how_well_the_paper_was_read_is_said(monkeypatch):
    case_id = _case()
    assert _file(case_id, "discharge_summary", b" \n ").json()["status"] == "unreadable"
    _parsed(monkeypatch, page_texts=[STAY, "", ""], pages_total=3, pages_read=1)
    body = _file(case_id, "discharge_summary", b"x", "p.pdf").json()
    assert (body["status"], body["note"], body["pages_read"], body["pages_total"]) == ("partly_read", "partial", 1, 3)
    _parsed(monkeypatch, ocr_segments=[{"confidence": 0.3}])
    body = _file(case_id, "discharge_summary", b"x", "p.png").json()
    assert (body["status"], body["note"]) == ("partly_read", "low_quality")
    _parsed(monkeypatch, extraction_ok=False, extraction_error=policy_clause.OCR_BUSY_MESSAGE)
    response = _file(case_id, "discharge_summary", b"x", "p.png")
    assert response.status_code == 503 and response.headers["retry-after"]


def test_a_very_long_paper_is_read_in_part(monkeypatch):
    long = "x" * (case_papers.MAX_CHARS[case_papers.DocumentType.DISCHARGE_SUMMARY])
    _parsed(monkeypatch, page_texts=[STAY, long], pages_total=2, pages_read=2)
    body = _file(_case(), "discharge_summary", b"x", "p.pdf").json()
    assert (body["status"], body["pages_read"]) == ("partly_read", 1) and _values(body)["diagnosis"] == "Dengue fever"


def test_nothing_of_the_paper_is_kept_or_logged(caplog, monkeypatch):
    markers = ("ZQXdisease", "ZQXpatient")
    monkeypatch.setattr(retention, "MARKERS", markers)
    case_id = _case()
    started = time.time() - 2
    with caplog.at_level(logging.DEBUG):
        body = _file(case_id, "discharge_summary", STAY.replace("Dengue fever", "ZQXdisease").encode(), "ZQXpatient.txt").json()
        assert _values(body)["diagnosis"] == "ZQXdisease"
        _text(case_id, "prescription", "ZQXdisease" * 6_000)  # refused as too long
    assert not [m for m in markers if m in caplog.text]
    assert not [m for m in markers if m in retention._dump_database()]
    assert not retention._files_containing_markers(retention._scan_dirs(), since=started)
