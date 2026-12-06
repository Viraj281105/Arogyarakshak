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
