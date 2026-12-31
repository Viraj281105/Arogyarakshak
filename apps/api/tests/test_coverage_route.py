"""POST /api/v1/daavisetu/coverage/check (plan item P5, ADR-083). The policy is invented."""

import logging

from fastapi.testclient import TestClient

from app.main import app
from tests.auth_test_client import AuthAwareTestClient

client = AuthAwareTestClient(app)
URL = "/api/v1/daavisetu/coverage/check"
SCHEDULE = """Sahyog General Insurance Company Limited
Policy No. : SGI/1234/26
Policy Period : 01/04/2026 to 31/03/2027
Date of First Inception : 01/04/2025
Sum Insured : Rs. 5,00,000
Room Rent Limit : 1% of Sum Insured per day
Co-payment : 10%
Pre-existing Disease Waiting Period : 36 months
Sub-limits
Cataract : Rs. 40,000 per eye
"""


def _confirmed():
    case_id = client.post("/api/v1/kadi/cases", json={"consent_opt_in": True}).json()["id"]
    reading = client.post(f"/api/v1/kadi/cases/{case_id}/papers/read", data={"document_type": "policy_schedule", "paper_text": SCHEDULE}).json()["reading"]
    allowed = ("period_start", "period_end", "first_inception_date", "sum_insured", "room_rent_limit", "co_payment", "waiting_pre_existing")
    words = [{"field": f["name"], "value": f["fact"]["value"], "quote": f["fact"]["quote"], "page": f["page"]} for f in reading["fields"] if f["name"] in allowed]
    assert len(words) == len(allowed)
    return words + [{"field": "sub_limit", "value": x["limit"], "quote": x["text"], "page": x["page"]} for x in reading["lines"]]


def test_what_the_schedule_reader_gives_becomes_warnings_that_quote_the_policy():
    plan = {"admission_date": "2026-09-01", "estimated_cost": 60000, "already_claimed": 0, "room_charge_per_day": 8000, "days": 2, "had_before": True}
    response = client.post(URL, json={"policy": _confirmed(), "plan": plan})
    assert response.status_code == 200, response.text
    assert response.headers["cache-control"] == "no-store"
    body = response.json()
    warnings = {f["because"]: f for f in body["findings"] if f["outcome"] == "warning"}
    assert set(warnings) == {"ABOVE_ROOM_LIMIT", "YOU_PAY_A_SHARE", "ABOVE_TREATMENT_LIMIT", "WAIT_RUNS"}
    assert all(w["quote"].strip() in SCHEDULE for f in body["findings"] for w in f["words"])
    assert warnings["ABOVE_ROOM_LIMIT"]["figures"]["total"] == 6000
    assert warnings["WAIT_RUNS"]["figures"]["until"] == "2028-04-01"
    assert body["not_checked"] == ["waiting_initial", "waiting_specific"]


def test_signed_in_people_only():
    assert TestClient(app).post(URL, json={"policy": [{"field": "co_payment", "value": "10%", "quote": "10%"}]}).status_code == 401


def test_words_that_do_not_carry_the_value_and_doubles_are_refused_and_not_logged(caplog):
    share = {"field": "co_payment", "value": "10%", "quote": "Co-payment : 10%"}
    for policy in ([], [share, share], [{**share, "value": "SECRET 50%"}], [{"field": "diagnosis", "value": "SECRET", "quote": "SECRET"}]):
        response = client.post(URL, json={"policy": policy})
        assert response.status_code == 422
    assert "Validation error" in caplog.text and "SECRET" not in caplog.text


def test_the_log_has_counts_only(caplog):
    with caplog.at_level(logging.INFO):
        client.post(URL, json={"policy": [{"field": "co_payment", "value": "17%", "quote": "Secret plan 17%"}], "plan": {"estimated_cost": 81234}})
    text = caplog.text
    assert "coverage check: warnings=1" in text
    assert "17%" not in text and "81234" not in text and "Secret" not in text
