"""The OpenAPI document describes what the API really returns (Schemathesis findings)."""

from datetime import datetime

import pytest
from pydantic import ValidationError

from app.api.v1.endpoints.accounts import OwnedCaseSummary
from app.api.v1.endpoints.dawacheck import BenchRequest
from app.api.v1.endpoints.kadi.actions import ActionCreate
from app.api.v1.endpoints.kadi.schemas import CaseCreate
from app.api.v1.endpoints.schemesetu import IncomeProfileRequest, IntakeEligibilityRequest, TrendEligibilityRequest
from app.main import app
from schemesetu.trend_estimator import IncomeDataPoint

ERROR_REF = {"$ref": "#/components/schemas/ErrorResponse"}


def _operations():
    for path, item in app.openapi()["paths"].items():
        if path.startswith("/api/v1"):
            for method, operation in item.items():
                yield f"{method.upper()} {path}", operation


def _schema(response):
    return response["content"]["application/json"]["schema"]


def test_every_operation_declares_the_error_envelope():
    missing = [name for name, op in _operations() if _schema(op["responses"].get("default", {"content": {"application/json": {"schema": None}}})) != ERROR_REF]
    assert not missing


def test_validation_errors_use_the_error_envelope():
    wrong = [name for name, op in _operations() if "422" in op["responses"] and _schema(op["responses"]["422"]) != ERROR_REF]
    assert not wrong


def test_error_envelope_allows_a_text_or_structured_detail():
    detail = app.openapi()["components"]["schemas"]["ErrorResponse"]["properties"]["detail"]
    assert {option["type"] for option in detail["anyOf"]} == {"string", "array", "object"}


@pytest.mark.parametrize(
    "path,method,media_type",
    [
        ("/api/v1/kadi/cases/{case_id}/stream", "get", "text/event-stream"),
        ("/api/v1/billnyay/cases/{case_id}/appeal/pdf", "get", "application/pdf"),
        ("/api/v1/daavisetu/cases/{case_id}/claim/pdf", "get", "application/pdf"),
        ("/api/v1/daavisetu/cases/{case_id}/claim/package", "get", "application/zip"),
        ("/api/v1/daavisetu/cases/{case_id}/claim/fill-template", "post", "application/pdf"),
        ("/api/v1/kadi/cases/{case_id}/claim-pack", "get", "application/zip"),
    ],
)
def test_non_json_responses_declare_their_media_type(path, method, media_type):
    paths = app.openapi()["paths"]
    matches = [p for p in paths if p == path] or [p for p in paths if p.endswith(path.rsplit("{case_id}", 1)[1])]
    content = paths[matches[0]][method]["responses"]["200"]["content"]
    assert list(content) == [media_type]


def test_timestamps_carry_a_timezone():
    row = OwnedCaseSummary(id="c", status="s", consent_opt_in=True, total_charged=0, created_at=datetime(2026, 12, 6, 10, 21, 59))
    assert row.model_dump(mode="json")["created_at"] == "2026-12-06T10:21:59Z"


@pytest.mark.parametrize("value", [0, 1, "yes", "true"])
def test_consent_must_be_a_real_boolean(value):
    with pytest.raises(ValidationError):
        CaseCreate(consent_opt_in=value)


@pytest.mark.parametrize(
    "model,field,payload",
    [
        (IntakeEligibilityRequest, "income", {"income": False, "location_state": "Maharashtra", "medical_need": "x"}),
        (
            TrendEligibilityRequest,
            "target_year",
            {"income_history": [{"year": 2024, "annual_income": 1}, {"year": 2025, "annual_income": 2}], "target_year": False, "location_state": "Maharashtra"},
        ),
        (BenchRequest, "units_per_pack", {"brand_name": "x", "mrp": 1, "units_per_pack": True}),
    ],
)
def test_a_boolean_is_not_a_number(model, field, payload):
    with pytest.raises(ValidationError) as error:
        model(**payload)
    assert [e["loc"] for e in error.value.errors()] == [(field,)]


@pytest.mark.parametrize(
    "point",
    [
        {"year": 277169478440225962817748992, "annual_income": 1},
        {"year": -4431877102751, "annual_income": 1},
        {"year": 2025, "annual_income": 1.7976931348623157e308},
        {"year": False, "annual_income": 1},
        {"year": 2025, "annual_income": True},
    ],
)
def test_impossible_income_history_is_rejected_not_calculated(point):
    with pytest.raises(ValidationError):
        IncomeDataPoint(**point)


@pytest.mark.parametrize("year", [1, 10**30])
def test_impossible_target_year_is_rejected(year):
    history = [{"year": 2024, "annual_income": 1}, {"year": 2025, "annual_income": 2}]
    with pytest.raises(ValidationError):
        TrendEligibilityRequest(income_history=history, target_year=year, location_state="Maharashtra")


@pytest.mark.parametrize(
    "model,payload",
    [
        (IncomeProfileRequest, {"annual_income_inr": False}),
        (ActionCreate, {"module": "kadi", "kind": "other", "title": "t", "amount_disputed": False}),
    ],
)
def test_a_boolean_is_not_an_amount(model, payload):
    with pytest.raises(ValidationError):
        model(**payload)
