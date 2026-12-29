"""
SEC-04 regression: BimaNyay dispute/grievance records must respect the same case-scoped
authorization and lifecycle as every other module when explicitly linked to a case, and
must be deleted/purged along with that case.

BimaNyay's own screen has no case-creation flow, so stand-alone use (no case_id
supplied) must keep working exactly as before — this is opt-in hardening for records a
caller chooses to link to a case, not a breaking change to the existing feature.
"""

import asyncio
import logging
import re

import pytest

from sqlalchemy import select

from app.background import get_background_session
from app.main import app
from app.models import BimaNyayCase, BimaNyayGrievance
from fastapi.testclient import TestClient

from tests.account_helpers import other_account
from tests.auth_test_client import AuthAwareTestClient

client = AuthAwareTestClient(app)

DENIAL_PAYLOAD = {
    "policy_number": "POL-BN-1",
    "insurer_name": "Star Health",
    "policy_age_years": 2.0,
    "claimed_amount": 50000.0,
    "denied_or_deducted_amount": 20000.0,
    "denial_category": "PED_NON_DISCLOSURE",
    "denial_reason_raw": "Pre-existing disease not disclosed at proposal stage.",
    "diagnosis": "Type 2 diabetes mellitus",
}

TIMELINE_PAYLOAD = {
    "insurer_name": "Star Health",
    "date_initiated": "2026-01-15",
    "claim_number": "CLM-1",
    "current_tier": "LEVEL_1_GRO",
}


def _with_session(fn):
    async def runner():
        async with get_background_session() as session:
            return await fn(session)

    return asyncio.run(runner())


def _case(consent: bool = True) -> str:
    res = client.post("/api/v1/kadi/cases", json={"consent_opt_in": consent})
    return res.json()["id"]


# ---------------------------------------------------------------------------
# Stand-alone use (no case_id) keeps working unchanged — preserve existing behavior.
# ---------------------------------------------------------------------------


def test_analyze_without_case_id_still_works_standalone():
    res = client.post("/api/v1/bimanyay/analyze", json=DENIAL_PAYLOAD)
    assert res.status_code == 200


def test_timeline_without_case_id_still_works_standalone():
    res = client.post("/api/v1/bimanyay/timeline", json=TIMELINE_PAYLOAD)
    assert res.status_code == 200


@pytest.mark.parametrize("language", ["hi", "mr"])
def test_timeline_is_returned_in_the_asked_language_but_stored_in_english(language):
    """Task 5.4: the person reads Hindi/Marathi; the stored record keeps one canonical English wording."""
    from app.models import BimaNyayTimelineEvent

    payload = {**TIMELINE_PAYLOAD, "insurer_name": "Lang Test Insurer", "language": language}
    res = client.post("/api/v1/bimanyay/timeline", json=payload)
    assert res.status_code == 200
    titles = [e["title"] for e in res.json()["timeline_events"]]
    assert all(re.search(r"[\u0900-\u097F]", t) for t in titles)
    stored = _with_session(lambda s: s.execute(select(BimaNyayTimelineEvent.title)))
    stored_titles = stored.scalars().all()
    assert "Tier 2: IRDAI Bima Bharosa Portal Escalation" in stored_titles
    assert not any(re.search(r"[\u0900-\u097F]", t) for t in stored_titles)
    assert client.post("/api/v1/bimanyay/timeline", json={**TIMELINE_PAYLOAD, "language": "fr"}).status_code == 422


# ---------------------------------------------------------------------------
# A case_id requires the account that owns that case.
# ---------------------------------------------------------------------------


def test_analyze_with_case_id_requires_a_session():
    case_id = _case()
    res = TestClient(app).post(f"/api/v1/bimanyay/analyze?case_id={case_id}", json=DENIAL_PAYLOAD)
    assert res.status_code == 401


def test_analyze_with_case_id_rejects_another_account():
    case_a = _case()
    res = client.post(f"/api/v1/bimanyay/analyze?case_id={case_a}", json=DENIAL_PAYLOAD, headers=other_account())
    assert res.status_code == 403


def test_analyze_with_case_id_by_its_owner_succeeds():
    case_id = _case()
    res = client.post(f"/api/v1/bimanyay/analyze?case_id={case_id}", json=DENIAL_PAYLOAD)
    assert res.status_code == 200


def test_analyze_with_case_id_requires_consent():
    case_id = _case(consent=False)
    res = client.post(f"/api/v1/bimanyay/analyze?case_id={case_id}", json=DENIAL_PAYLOAD)
    assert res.status_code == 403
    assert "consent" in res.json()["detail"].lower()


def test_analyze_with_a_nonexistent_case_id_returns_404():
    res = client.post(
        "/api/v1/bimanyay/analyze?case_id=CASE-doesnotexist12",
        json=DENIAL_PAYLOAD,
    )
    assert res.status_code == 404


def test_timeline_with_case_id_rejects_another_account():
    case_id = _case()
    res = client.post(f"/api/v1/bimanyay/timeline?case_id={case_id}", json=TIMELINE_PAYLOAD, headers=other_account())
    assert res.status_code == 403


def test_timeline_with_case_id_by_its_owner_succeeds():
    case_id = _case()
    res = client.post(f"/api/v1/bimanyay/timeline?case_id={case_id}", json=TIMELINE_PAYLOAD)
    assert res.status_code == 200


# ---------------------------------------------------------------------------
# Records are actually linked to the case, and deleted with it.
# ---------------------------------------------------------------------------


def test_linked_record_carries_the_case_id_in_the_database():
    case_id = _case()
    client.post(
        f"/api/v1/bimanyay/analyze?case_id={case_id}",
        json=DENIAL_PAYLOAD,
    )
    row = _with_session(
        lambda s: s.execute(select(BimaNyayCase).where(BimaNyayCase.case_id == case_id))
    )
    assert row.scalar_one_or_none() is not None


def test_standalone_record_has_no_case_id():
    client.post("/api/v1/bimanyay/analyze", json=DENIAL_PAYLOAD)
    row = _with_session(
        lambda s: s.execute(
            select(BimaNyayCase).where(BimaNyayCase.policy_number == DENIAL_PAYLOAD["policy_number"])
        )
    )
    records = row.scalars().all()
    assert any(r.case_id is None for r in records)


def test_deleting_the_case_purges_its_linked_bimanyay_record():
    case_id = _case()
    client.post(
        f"/api/v1/bimanyay/analyze?case_id={case_id}",
        json=DENIAL_PAYLOAD,
    )
    client.post(
        f"/api/v1/bimanyay/timeline?case_id={case_id}",
        json=TIMELINE_PAYLOAD,
    )

    res = client.delete(f"/api/v1/kadi/cases/{case_id}")
    assert res.status_code == 204

    remaining_case_records = _with_session(
        lambda s: s.execute(select(BimaNyayCase).where(BimaNyayCase.case_id == case_id))
    )
    assert remaining_case_records.scalars().all() == []

    remaining_grievances = _with_session(
        lambda s: s.execute(select(BimaNyayGrievance).where(BimaNyayGrievance.case_id == case_id))
    )
    assert remaining_grievances.scalars().all() == []


def test_deleting_a_case_does_not_touch_an_unrelated_standalone_bimanyay_record():
    """Deleting a case must never reach into stand-alone (case_id=None) records."""
    client.post("/api/v1/bimanyay/analyze", json=DENIAL_PAYLOAD)
    standalone_before = _with_session(
        lambda s: s.execute(select(BimaNyayCase).where(BimaNyayCase.case_id.is_(None)))
    )
    count_before = len(standalone_before.scalars().all())

    case_id = _case()
    client.post(
        f"/api/v1/bimanyay/analyze?case_id={case_id}",
        json=DENIAL_PAYLOAD,
    )
    client.delete(f"/api/v1/kadi/cases/{case_id}")

    standalone_after = _with_session(
        lambda s: s.execute(select(BimaNyayCase).where(BimaNyayCase.case_id.is_(None)))
    )
    assert len(standalone_after.scalars().all()) == count_before


# ---------------------------------------------------------------------------
# Audit 2026-12-11 (RT-05): a date or stage that cannot be read is refused, never
# silently replaced with today, which moved every deadline later.
# ---------------------------------------------------------------------------

import pytest


@pytest.mark.parametrize(
    "override",
    [
        {"date_initiated": "11/12/2026"},
        {"date_initiated": "2026-02-30"},
        {"insurer_reply_date": "10/01/2026"},
        {"insurer_reply_date": "2999-01-01"},
        {"current_tier": "LEVEL_9_BOGUS"},
    ],
)
def test_timeline_refuses_unreadable_dates_and_unknown_stages(override):
    res = client.post("/api/v1/bimanyay/timeline", json={**TIMELINE_PAYLOAD, **override})
    assert res.status_code == 422
    body = res.json()
    assert "detail" in body and "message" in body


def test_timeline_accepts_a_reply_date():
    res = client.post("/api/v1/bimanyay/timeline", json={**TIMELINE_PAYLOAD, "insurer_reply_date": "2026-01-10"})
    assert res.status_code == 200
    assert res.json()["timeline_events"][2]["deadline_date"] == "2027-01-10"


def test_denied_more_than_claimed_is_refused():
    res = client.post("/api/v1/bimanyay/analyze", json={**DENIAL_PAYLOAD, "denied_or_deducted_amount": 10**9})
    assert res.status_code == 422


def test_follow_up_letter_is_drafted_and_nothing_is_stored():
    from app.models import BimaNyayCase

    base = {
        "policy_number": "SYN-FU-1", "insurer_name": "Synthetic Insurer", "policy_age_years": 6, "claimed_amount": 100000,
        "denied_or_deducted_amount": 60000, "denial_category": "PED_NON_DISCLOSURE",
        "denial_reason_raw": "Pre-existing disease not disclosed.", "diagnosis": "synthetic condition",
        "fraud_alleged": False, "policy_clause_cited": True, "insurer_letter_date": "2026-11-04",
    }
    before = _with_session(lambda s: s.execute(select(BimaNyayCase.id))).scalars().all()
    res = client.post(
        "/api/v1/bimanyay/follow-up?language=hi",
        json={"earlier": base, "now": {**base, "fraud_alleged": True}, "reply_kind": "REJECTED_AGAIN", "reply_date": "2026-12-10"},
    )
    assert res.status_code == 200, res.text
    body = res.json()
    assert body["outcome"] != "GROUNDS_FOUND" and body["no_longer_relied_on"] and body["letter"]
    assert res.headers["cache-control"] == "no-store"
    after = _with_session(lambda s: s.execute(select(BimaNyayCase.id))).scalars().all()
    assert after == before
    other = {**base, "policy_number": "SOMETHING-ELSE"}
    assert client.post("/api/v1/bimanyay/follow-up", json={"earlier": base, "now": other, "reply_kind": "NO_REPLY"}).status_code == 422


def test_checking_again_without_a_case_keeps_one_record_for_the_policy():
    """ADR-060: each answered question checks again. The older rows would only be extra copies of health details."""
    def kept(policy):
        return _with_session(
            lambda s: s.execute(select(BimaNyayCase).where(BimaNyayCase.policy_number == policy, BimaNyayCase.case_id.is_(None)))
        ).scalars().all()

    case_id = _case()
    mine = {**DENIAL_PAYLOAD, "policy_number": "POL-AGAIN-1"}
    client.post("/api/v1/bimanyay/analyze", json={**mine, "policy_number": "POL-AGAIN-2"})
    client.post(f"/api/v1/bimanyay/analyze?case_id={case_id}", json=mine)
    for diagnosis in ("Fever", "Dengue"):
        assert client.post("/api/v1/bimanyay/analyze", json={**mine, "diagnosis": diagnosis}).status_code == 200
    assert [row.diagnosis for row in kept("POL-AGAIN-1")] == ["Dengue"]
    assert len(kept("POL-AGAIN-2")) == 1
    linked = _with_session(lambda s: s.execute(select(BimaNyayCase).where(BimaNyayCase.case_id == case_id))).scalars().all()
    assert len(linked) == 1


def test_a_dispute_is_planned_and_nothing_of_it_is_stored_or_logged(caplog):
    """ADR-076: the state, the dates and the papers exist only for the call."""
    from app.models import BimaNyayGrievance

    facts = {
        "policy_number": "SYN-DP-1", "insurer_name": "Synthetic Insurer", "policy_age_years": 6, "claimed_amount": 100000,
        "denied_or_deducted_amount": 60000, "denial_category": "PED_NON_DISCLOSURE",
        "denial_reason_raw": "Pre-existing disease not disclosed.", "diagnosis": "synthetic condition",
        "fraud_alleged": False, "policy_clause_cited": True, "insurer_letter_date": "2026-10-04",
    }
    body = {
        "earlier": facts, "now": facts, "complaint_sent_on": "2026-10-10", "answer": "REFUSED", "answer_on": "2026-11-20",
        "court_case": False, "state": "Maharashtra", "papers_held": ["my_complaint"],
    }

    def rows():
        return [len(_with_session(lambda s: s.execute(select(t.id))).scalars().all()) for t in (BimaNyayCase, BimaNyayGrievance)]

    before = rows()
    with caplog.at_level(logging.DEBUG):
        res = client.post("/api/v1/bimanyay/dispute?language=mr", json=body)
    assert res.status_code == 200, res.text
    plan = res.json()
    assert plan["office"]["status"] == "SPLIT" and len(plan["office"]["offices"]) == 3
    assert [one["kind"] for one in plan["letters"]] == ["OMBUDSMAN_STATEMENT", "INSURER_REPLY"] and plan["hearing"]["sections"]
    assert res.headers["cache-control"] == "no-store"
    assert rows() == before
    for private in ("SYN-DP-1", "Maharashtra", "2026-11-20", "synthetic condition"):
        assert private not in caplog.text


def test_a_dispute_that_does_not_fit_together_is_refused_with_the_reason():
    facts = {
        "policy_number": "SYN-DP-2", "insurer_name": "Synthetic Insurer", "policy_age_years": 1, "claimed_amount": 10, "denied_or_deducted_amount": 10,
        "denial_category": "EXCLUSION_CLAUSE", "denial_reason_raw": "Excluded.", "diagnosis": "synthetic condition",
    }
    res = client.post("/api/v1/bimanyay/dispute", json={"earlier": facts, "now": facts, "answer": "REFUSED"})
    assert res.status_code == 422 and "date you sent your complaint" in res.text
