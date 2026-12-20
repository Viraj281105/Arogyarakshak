"""Consent, retention, logs and case totals (audit 2026-12-19: D5, D9, D16, D17)."""

import asyncio
import json
import logging
from datetime import datetime, timedelta

import pytest

from app.config import settings
from app.main import app
from app.models import BimaNyayCase, BimaNyayGrievance, BimaNyayTimelineEvent
from app.services import case_ingestion
from tests.account_helpers import run_db
from tests.auth_test_client import AuthAwareTestClient

client = AuthAwareTestClient(app)
BILL = b"City Care Hospital\nTax Invoice\nRoom rent 5000\nConsultation 500\nPharmacy charges 7300\nTotal: 12800\n"
LETTER = (b"Synthetic Insurer Ltd\nSubject: Repudiation of claim\nDear Policyholder,\nWe regret that your claim is rejected.\n"
          b"Reason: admission for investigation only\nAmount claimed: 12800\nAmount denied: 12800\n")


def _case(consent=True):
    return client.post("/api/v1/kadi/cases", json={"consent_opt_in": consent}).json()["id"]


def _upload(case_id, data, name="Ramesh_Kulkarni_bill.txt"):
    res = client.post(f"/api/v1/kadi/cases/{case_id}/upload", files={"file": (name, data)})
    assert res.status_code in (200, 202), res.text


def _detail(case_id):
    return client.get(f"/api/v1/kadi/cases/{case_id}").json()


# --- consent -------------------------------------------------------------------------------------

@pytest.mark.parametrize("consent,expected", [(False, 0), (True, 1)])
def test_the_model_reads_a_document_only_with_consent(monkeypatch, consent, expected):
    calls = []

    class _Client:
        def __init__(self, **kwargs):
            pass

        def complete(self, request):
            calls.append(request)
            raise RuntimeError("offline")

    monkeypatch.setattr("kadi.extraction.ResilientLlmClient", _Client)
    monkeypatch.setattr(settings, "groq_api_key", "test-key")
    monkeypatch.setenv("GROQ_API_KEY", "test-key")  # the extractor falls back to it
    _upload(_case(consent), BILL)
    assert len(calls) == expected


# --- totals --------------------------------------------------------------------------------------

def test_a_rejection_letter_does_not_add_to_the_bill():
    case_id = _case()
    _upload(case_id, BILL, "a.txt")
    assert _detail(case_id)["case"]["total_charged"] == 12800
    _upload(case_id, LETTER, "b.txt")
    detail = _detail(case_id)
    assert detail["case"]["total_charged"] == 12800
    names = [e["name"].lower() for e in detail["entities"] if e["type"] in ("billing_item", "procedure")]
    assert not [n for n in names if "amount" in n]


def test_the_complaint_does_not_call_the_bill_total_the_disputed_amount():
    case_id = _case()
    _upload(case_id, BILL, "a.txt")
    body = client.post(f"/api/v1/billnyay/cases/{case_id}/grievance").json()
    assert "12800" not in json.dumps(body)


# --- what is stored ------------------------------------------------------------------------------

def test_the_file_name_is_not_stored():
    case_id = _case()
    _upload(case_id, BILL)
    _upload(case_id, b"City Care Hospital\nTab Paracetamol 650mg 25\n", "Ramesh_Kulkarni_rx.txt")
    stored = json.dumps(_detail(case_id))
    assert "Kulkarni" not in stored
    assert "Document 1 (.txt)" in stored and "Document 2 (.txt)" in stored


def _dispute(days_old):
    when = datetime.utcnow() - timedelta(days=days_old)
    return [
        BimaNyayCase(id=f"b{days_old}", policy_number="P", insurer_name="I", denial_category="X", denial_reason_raw="r",
                     diagnosis="d", created_at=when),
        BimaNyayGrievance(id=f"g{days_old}", insurer_name="I", current_tier="LEVEL_1_GRO", date_initiated="2026-01-01",
                          created_at=when),
        BimaNyayTimelineEvent(id=f"e{days_old}", grievance_id=f"g{days_old}", tier="LEVEL_1_GRO", title="t",
                              deadline_date="2026-01-15", status="ACTIVE", instructions="i"),
    ]


def test_a_stand_alone_dispute_expires_like_a_case():
    from sqlalchemy import select

    from app.case_retention import sweep_expired_disputes

    async def go(db):
        for days in (settings.case_ttl_days + 1, 1):
            for row in _dispute(days):
                db.add(row)
                await db.flush()
        await db.commit()
        removed = await sweep_expired_disputes(db)
        left = [(await db.execute(select(m.id))).scalars().all() for m in (BimaNyayCase, BimaNyayGrievance, BimaNyayTimelineEvent)]
        return removed, left

    removed, (cases, grievances, events) = run_db(go)
    assert removed == 2
    assert "b1" in cases and f"b{settings.case_ttl_days + 1}" not in cases
    assert "g1" in grievances and f"g{settings.case_ttl_days + 1}" not in grievances
    assert "e1" in events and f"e{settings.case_ttl_days + 1}" not in events


# --- logs ----------------------------------------------------------------------------------------

def test_a_failed_document_logs_the_type_of_error_only(monkeypatch, caplog):
    def boom(**kwargs):
        raise ValueError("SECRET-DIAGNOSIS")

    monkeypatch.setattr(case_ingestion, "parse_document", boom)
    with caplog.at_level(logging.DEBUG):
        _upload(_case(), BILL)
    assert "ValueError" in caplog.text
    assert "SECRET-DIAGNOSIS" not in caplog.text


def test_database_errors_do_not_print_stored_values():
    from app.database import engine

    assert engine.sync_engine.hide_parameters is True


def test_a_price_check_does_not_log_the_medicine(caplog):
    with caplog.at_level(logging.INFO):
        client.post("/api/v1/dawacheck/benchmark", json={"brand_name": "Dolo 650", "mrp": 33.0})
    assert "Dolo" not in caplog.text


# --- overlapping uploads ----------------------------------------------------------------------------

def test_an_upload_finishes_on_its_own_record_when_another_one_starts(monkeypatch):
    case_id = _case()
    states = []

    async def record(job_id, state, error_id=None):
        states.append((job_id, state))

    async def pipeline(case_id, file_bytes, filename, **kwargs):
        case_ingestion.processing_status[case_id] = [{"status": "upload_received"}]  # a second upload arrives
        kwargs["events"].append({"status": "completed"})

    monkeypatch.setattr(case_ingestion.document_jobs, "set_state", record)
    monkeypatch.setattr(case_ingestion, "_run_pipeline", pipeline)
    asyncio.run(case_ingestion.process_document_background(case_id, BILL, "a.txt", job_id="J1"))
    assert states[-1] == ("J1", case_ingestion.document_jobs.COMPLETED)
    assert case_ingestion.processing_status[case_id] == [{"status": "upload_received"}]
