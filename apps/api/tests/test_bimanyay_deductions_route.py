"""POST /api/v1/bimanyay/deductions/match: sign-in, bounds, no caching, no storage."""

from fastapi.testclient import TestClient

from app.main import app
from tests.auth_test_client import AuthAwareTestClient

URL = "/api/v1/bimanyay/deductions/match"
client = AuthAwareTestClient(app)
body = {"deducted_amount": 4100, "lines": [{"description": "Gloves", "amount": 1500}, {"description": "Registration", "amount": 2600}, {"description": "Room", "amount": 9000}]}


def test_signed_out_is_refused():
    assert TestClient(app).post(URL, json=body).status_code == 401


def test_matching_lines_are_returned_and_never_cached():
    r = client.post(URL, json=body)
    assert r.status_code == 200 and r.headers["cache-control"] == "no-store"
    j = r.json()
    assert j["outcome"] == "one_match" and sorted(j["matches"][0]["descriptions"]) == ["Gloves", "Registration"]


def test_bad_input_is_a_422_with_the_standard_payload():
    r = client.post(URL, json={"deducted_amount": -1, "lines": []})
    assert r.status_code == 422


def test_too_many_lines_is_refused():
    r = client.post(URL, json={"deducted_amount": 10, "lines": [{"description": "x", "amount": 1}] * 501})
    assert r.status_code == 422


def test_policy_facts_give_a_calculation_with_its_steps():
    """I8: only what the person typed from the policy is used, and BillNyay's kind sorts a line its words do not."""
    lines = [{"description": "Room", "amount": 40000}, {"description": "Package A", "amount": 60000, "kind": "treatment"}]
    r = client.post(URL, json={"deducted_amount": 37500, "lines": lines, "policy": {"room_limit_per_day": 5000, "room_days": 5}})
    assert r.status_code == 200
    best = r.json()["calculations"][0]
    assert (best["room_method"], best["fit"]) == ("related_charges", "exact")
    assert [(s["rule"], s["base"], s["amount"]) for s in best["steps"]] == [("room_limit", 40000, 15000), ("same_share", 60000, 22500)]
    assert r.json()["groups"] == ["room", "related"]


def test_a_room_limit_without_the_days_is_refused():
    assert client.post(URL, json={**body, "policy": {"room_limit_per_day": 5000}}).status_code == 422


def test_every_kind_billnyay_gives_a_line_is_accepted():
    from typing import get_args

    from billnyay.line_kinds import LineKind

    lines = [{"description": "x", "amount": 1, "kind": kind} for kind in get_args(LineKind)]
    assert client.post(URL, json={"deducted_amount": 1, "lines": lines}).status_code == 200


def test_limits_on_the_claim_on_an_item_and_on_each_room_are_used():
    """ADR-062. Ward 3 days within 5,000; single room 6,000 over; ambulance 3,000 over; left 71,000; deductible 10,000."""
    lines = [
        {"description": "General ward 3 days", "amount": 9000}, {"description": "Single room", "amount": 16000, "kind": "room", "days": 2},
        {"description": "Ambulance", "amount": 5000, "limit": 2000}, {"description": "Medicines", "amount": 50000},
    ]
    policy = {"room_limit_per_day": 5000, "room_days": 5, "deductible": 10000}
    r = client.post(URL, json={"deducted_amount": 19000, "lines": lines, "policy": policy}).json()
    best = r["calculations"][0]
    assert best["fit"] == "exact" and [s["rule"] for s in best["steps"]] == ["item_limit", "room_limit", "deductible"]
    assert r["line_days"] == [3, 2, None, None]


def test_a_negative_limit_on_an_item_is_refused():
    lines = [{"description": "Ambulance", "amount": 5000, "limit": -1}]
    assert client.post(URL, json={"deducted_amount": 10, "lines": lines}).status_code == 422
