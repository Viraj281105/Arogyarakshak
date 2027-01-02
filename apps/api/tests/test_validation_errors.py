"""A request body that cannot be parsed as JSON must be a 422, never a 500.

Found by Schemathesis: a JSON payload sent as ``Content-Type: text/plain`` made Pydantic report
the raw body (bytes) as the offending input, and the validation-error handler then failed to
serialise it.
"""

import pytest
from fastapi.testclient import TestClient

from app.main import app
from tests.account_helpers import WEB_ORIGIN, fresh_email, login, register


@pytest.fixture()
def client():
    # raise_server_exceptions=False: an unhandled error must surface as the 500 a client would see.
    c = TestClient(app, base_url=WEB_ORIGIN, headers={"Origin": WEB_ORIGIN}, raise_server_exceptions=False)
    email = fresh_email()
    register(c, email)
    assert login(c, email).status_code == 200
    return c

# Open JSON-body routes that Schemathesis hit with a text/plain body.
JSON_BODY_ROUTES = [
    "/api/v1/billnyay/outcome-estimate",
    "/api/v1/dawacheck/translate-instructions",
]


@pytest.mark.parametrize("path", JSON_BODY_ROUTES)
def test_a_non_json_content_type_is_a_422_not_a_server_error(client, path):
    response = client.post(path, content=b'{"a": 1}', headers={"Content-Type": "text/plain"})
    assert response.status_code == 422
    body = response.json()
    assert body["message"] == "Request validation failed"
    assert isinstance(body["detail"], list)


def test_binary_input_in_a_validation_error_is_serialised(client):
    response = client.post(
        "/api/v1/dawacheck/translate-instructions", content=b"\xff\xfe\x00binary", headers={"Content-Type": "text/plain"}
    )
    assert response.status_code == 422


def test_an_error_that_names_the_medicine_does_not_put_it_in_the_log(client, caplog):
    """A medicine name is health information. The person sees it in the answer; the log keeps the status and the route."""
    caplog.set_level("DEBUG")
    response = client.post("/api/v1/dawacheck/benchmark", json={"brand_name": "Zqxmedicine 5 mg", "mrp": 10})
    assert response.status_code == 404 and "Zqxmedicine" in response.json()["detail"]["message"]
    assert "HTTP 404 error on /api/v1/dawacheck/benchmark" in caplog.text
    assert "Zqxmedicine" not in caplog.text


# --- Numbers that are not numbers ------------------------------------------------------------------------------------
# JSON readers accept 1e999 (infinity) and NaN. No amount, count or income is either, and the 422 answer repeats the
# input, which JSON cannot write.
@pytest.mark.parametrize("number", ["1e999", "-1e999", "NaN"])
@pytest.mark.parametrize("method,path,body", [
    ("POST", "/api/v1/dawacheck/benchmark", '{"brand_name": "Dolo 650", "mrp": %s}'),
    ("POST", "/api/v1/dawacheck/benchmark", '{"brand_name": "Dolo 650", "mrp": 30, "price_basis": "PER_STRIP", "units_per_pack": %s}'),
    ("POST", "/api/v1/dawacheck/benchmark", '{"brand_name": "Dolo 650", "mrp": 30, "price_basis": "LINE_TOTAL", "quantity": %s}'),
    ("POST", "/api/v1/dawacheck/check-bill",
     '{"lines": [{"name": "Dolo 650", "form": "tablet", "release": "PLAIN", "quantity": %s, "quantity_unit": "tablet", "amount_paid": "40"}]}'),
    ("POST", "/api/v1/schemesetu/eligibility", '{"income": %s, "location_state": "Maharashtra", "medical_need": "checkup"}'),
    ("PUT", "/api/v1/schemesetu/cases/{case}/income-profile", '{"annual_income_inr": %s, "state": "Maharashtra"}'),
])
def test_infinity_and_nan_are_refused_not_a_server_error(client, method, path, body, number):
    case_id = client.post("/api/v1/kadi/cases", json={"consent_opt_in": True}).json()["id"]
    res = client.request(method, path.replace("{case}", case_id), content=body % number, headers={"Content-Type": "application/json"})
    assert res.status_code == 422, res.text
    assert res.json()["message"] == "Request validation failed"
