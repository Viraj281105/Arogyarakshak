"""The shared claim record over HTTP (ADR-041)."""

import re
from datetime import datetime, timedelta
from pathlib import Path

from fastapi.testclient import TestClient
from sqlalchemy import func, select, update

from bimanyay.ombudsman_offices import STATES

from app.main import app
from app.models import BimaNyayCase, KadiCase, KadiCaseFact
from tests.account_helpers import other_account, run_db
from tests.auth_test_client import AuthAwareTestClient

client = AuthAwareTestClient(app)
K = "/api/v1/kadi"


def _case(consent=True) -> str:
    return client.post(f"{K}/cases", json={"consent_opt_in": consent}).json()["id"]


def _put(case_id, *facts, **kw):
    return client.put(f"{K}/cases/{case_id}/facts", json={"facts": list(facts)}, **kw)


def _fact(key, value, source="typed", **extra):
    return {"key": key, "value": value, "source": source, **extra}


def _get(case_id) -> dict:
    res = client.get(f"{K}/cases/{case_id}/facts")
    assert res.status_code == 200, res.text
    return {f["key"]: f for f in res.json()["facts"]}


def _count(case_id) -> int:
    async def q(db):
        return (await db.execute(select(func.count()).select_from(KadiCaseFact).where(KadiCaseFact.case_id == case_id))).scalar()

    return run_db(q)


def test_confirmed_facts_come_back():
    case_id = _case()
    assert _get(case_id) == {}
    res = _put(case_id, _fact("policy_number", "P-1"), _fact("clause_cited", "4.1", "insurer_letter", quote="As per clause 4.1"))
    assert res.status_code == 200, res.text
    facts = _get(case_id)
    assert facts["policy_number"]["value"] == "P-1" and facts["policy_number"]["source"] == "typed"
    assert facts["clause_cited"]["quote"] == "As per clause 4.1"
    assert facts["policy_number"]["confirmed_at"].endswith("Z") and facts["policy_number"]["earlier"] == []
    assert res.json()["facts"] == client.get(f"{K}/cases/{case_id}/facts").json()["facts"]


def test_a_correction_keeps_the_earlier_value_and_the_other_facts():
    case_id = _case()
    _put(case_id, _fact("denied_amount", "5000"), _fact("insurer_name", "Sample Insurer"))
    _put(case_id, _fact("denied_amount", "3000"))
    facts = _get(case_id)
    assert facts["denied_amount"]["value"] == "3000" and facts["insurer_name"]["value"] == "Sample Insurer"
    (old,) = facts["denied_amount"]["earlier"]
    assert old["value"] == "5000" and old["replaced_at"] == facts["denied_amount"]["confirmed_at"]


def test_saving_the_same_value_again_changes_nothing():
    case_id = _case()
    _put(case_id, _fact("stated_reason", "Bills were not submitted.", "insurer_letter"))
    before = _get(case_id)
    _put(case_id, _fact("stated_reason", "Bills were not submitted.", "typed"))
    assert _get(case_id) == before and _count(case_id) == 1


def test_one_bad_fact_saves_none_of_them():
    case_id = _case()
    res = _put(case_id, _fact("insurer_name", "Sample Insurer"), _fact("claimed_amount", "-5"))
    assert res.status_code == 422 and "claimed_amount" in res.text
    assert "-5" not in res.text
    assert _get(case_id) == {}


def test_unknown_or_repeated_facts_are_refused():
    case_id = _case()
    assert _put(case_id, _fact("patient_name", "Asha Rao")).status_code == 422
    assert _put(case_id, _fact("insurer_name", "A"), _fact("insurer_name", "B")).status_code == 422
    assert _put(case_id, _fact("insurer_name", "A", confirmed_at="2020-01-01")).status_code == 422
    assert _put(case_id, _fact("policy_number", "P-1", "insurer_letter", quote="Policy No: P-1")).status_code == 422
    assert _put(case_id).status_code == 422
    assert _count(case_id) == 0


def test_history_is_bounded(monkeypatch):
    from app.services import claim_facts

    monkeypatch.setattr(claim_facts, "MAX_EARLIER_VALUES", 2)
    case_id = _case()
    for n in range(1, 6):
        _put(case_id, _fact("denied_amount", str(n)))
    fact = _get(case_id)["denied_amount"]
    assert fact["value"] == "5" and [e["value"] for e in fact["earlier"]] == ["4", "3"]


def test_removing_a_fact_removes_its_earlier_values_too():
    case_id = _case()
    _put(case_id, _fact("diagnosis", "Dengue"), _fact("insurer_name", "Sample Insurer"))
    _put(case_id, _fact("diagnosis", "Typhoid"))
    assert client.delete(f"{K}/cases/{case_id}/facts/diagnosis").status_code == 204
    assert set(_get(case_id)) == {"insurer_name"} and _count(case_id) == 1
    assert client.delete(f"{K}/cases/{case_id}/facts/diagnosis").status_code == 404
    assert client.delete(f"{K}/cases/{case_id}/facts/nonsense").status_code == 422


def test_another_account_and_a_signed_out_caller_are_refused():
    case_id = _case()
    _put(case_id, _fact("policy_number", "P-1"))
    url = f"{K}/cases/{case_id}/facts"
    body = {"facts": [_fact("policy_number", "P-2")]}
    intruder = other_account()
    for headers, code in ((intruder, 403), (None, 401)):
        caller = client if headers else TestClient(app)
        kw = {"headers": headers} if headers else {}
        assert caller.get(url, **kw).status_code == code
        assert caller.put(url, json=body, **kw).status_code == code
        assert caller.delete(f"{url}/policy_number", **kw).status_code == code
    assert _get(case_id)["policy_number"]["value"] == "P-1"


def test_nothing_is_kept_without_consent():
    case_id = _case(consent=False)
    assert _put(case_id, _fact("policy_number", "P-1")).status_code == 403
    assert client.get(f"{K}/cases/{case_id}/facts").status_code == 403
    assert _count(case_id) == 0


def test_deleting_the_case_erases_every_version():
    case_id = _case()
    _put(case_id, _fact("diagnosis", "Dengue"))
    _put(case_id, _fact("diagnosis", "Typhoid"))
    assert _count(case_id) == 2
    assert client.delete(f"{K}/cases/{case_id}").status_code == 204
    assert _count(case_id) == 0


def test_an_expired_case_takes_its_facts_with_it():
    from app.case_retention import sweep_expired_cases

    case_id = _case()
    _put(case_id, _fact("diagnosis", "Dengue"))

    async def expire(db):
        await db.execute(update(KadiCase).where(KadiCase.id == case_id).values(expires_at=datetime.utcnow() - timedelta(days=1)))
        await db.commit()
        await sweep_expired_cases(db)

    run_db(expire)
    assert _count(case_id) == 0


DENIAL = {
    "policy_number": "P-9", "insurer_name": "Sample Insurer", "policy_age_years": 2, "claimed_amount": 1000,
    "denied_or_deducted_amount": 500, "denial_category": "OTHER", "denial_reason_raw": "The bills were not submitted.",
    "diagnosis": "Fever",
}


def _dispute_rows(case_id):
    async def q(db):
        rows = (await db.execute(select(BimaNyayCase).where(BimaNyayCase.case_id == case_id))).scalars().all()
        return [(r.diagnosis, r.gro_letter) for r in rows]

    return run_db(q)


def test_checking_a_denial_again_keeps_one_row_for_the_case():
    case_id, other = _case(), _case()
    url = "/api/v1/bimanyay/analyze?case_id="
    assert client.post(url + other, json=DENIAL).status_code == 200
    for diagnosis in ("Fever", "Dengue", "Typhoid"):
        assert client.post(url + case_id, json={**DENIAL, "diagnosis": diagnosis}).status_code == 200
    rows = _dispute_rows(case_id)
    assert [d for d, _ in rows] == ["Typhoid"] and rows[0][1]
    assert len(_dispute_rows(other)) == 1


def test_the_state_is_kept_once_for_the_schemes_and_the_ombudsman():
    case_id = _case()
    assert _put(case_id, _fact("home_state", "Goa"), _fact("complaint_sent_on", "2026-12-01")).status_code == 200
    facts = _get(case_id)
    assert facts["home_state"]["value"] == "Goa" and facts["complaint_sent_on"]["value"] == "2026-12-01"


def test_a_state_that_is_not_in_the_list_is_refused_without_repeating_it():
    case_id = _case()
    res = _put(case_id, _fact("home_state", "Atlantis"))
    assert res.status_code == 422 and "home_state" in res.text and "Atlantis" not in res.text
    assert _count(case_id) == 0


def test_the_apps_offer_exactly_the_states_the_case_can_keep():
    root = Path(__file__).resolve().parents[3]
    for path in ("apps/web/app/components/modules/schemesetu/states.ts", "apps/mobile/src/services/schemeWords.ts"):
        text = (root / path).read_text(encoding="utf-8")
        listed = re.search(r"STATES[^=]*= \[(.*?)\];", text, re.S)
        assert listed and sorted(re.findall(r"msg\([\"'](.+?)[\"']\)", listed[1])) == sorted(STATES), path
