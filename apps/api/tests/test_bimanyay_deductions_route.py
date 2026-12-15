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
