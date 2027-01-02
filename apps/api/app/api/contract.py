"""
Types and OpenAPI details shared by every route, so the published contract matches what the
API really returns.
"""

from datetime import datetime, timezone
from typing import Annotated, Any, Dict

from fastapi import FastAPI
from pydantic import BeforeValidator, Field, PlainSerializer

_METHODS = {"get", "post", "put", "patch", "delete"}


def _as_utc(value: datetime) -> str:
    # The database stores naive UTC; without a zone a client reads it as local time.
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    return value.isoformat().replace("+00:00", "Z")


UtcDatetime = Annotated[datetime, PlainSerializer(_as_utc, when_used="json")]


def _reject_bool(value: Any) -> Any:
    # Pydantic would otherwise read false as 0, e.g. an income of nothing.
    if isinstance(value, bool):
        raise ValueError("a number is required, not true or false")
    return value


# JSON readers take 1e999 as infinity, and NaN as it stands; no amount, count or income is either.
Number = Annotated[float, BeforeValidator(_reject_bool, json_schema_input_type=float), Field(allow_inf_nan=False)]
WholeNumber = Annotated[int, BeforeValidator(_reject_bool, json_schema_input_type=int)]


def file_response(media_type: str) -> Dict[int, Dict[str, Any]]:
    """``responses=`` for a route that returns a file or a stream instead of JSON."""
    return {200: {"content": {media_type: {}}}}


# The envelope produced by the exception handlers in app.main.
_ERROR_SCHEMA = {
    "title": "ErrorResponse",
    "type": "object",
    "required": ["detail"],
    "properties": {
        "detail": {
            "anyOf": [{"type": "string"}, {"type": "array", "items": {}}, {"type": "object"}],
            "title": "Detail",
        },
        "message": {"type": "string", "title": "Message"},
        "retry_after_seconds": {"type": "integer", "title": "Retry After Seconds"},
    },
}
_ERROR_CONTENT = {"application/json": {"schema": {"$ref": "#/components/schemas/ErrorResponse"}}}


def install_error_contract(app: FastAPI) -> None:
    """Declares the error envelope on every /api/v1 operation (as ``default`` and for 422)."""
    build = app.openapi

    def openapi() -> Dict[str, Any]:
        if app.openapi_schema:
            return app.openapi_schema
        schema = build()
        schema["components"]["schemas"]["ErrorResponse"] = _ERROR_SCHEMA
        for path, item in schema["paths"].items():
            if not path.startswith("/api/v1"):
                continue
            for method, operation in item.items():
                if method not in _METHODS:
                    continue
                responses = operation["responses"]
                responses["default"] = {"description": "Error", "content": _ERROR_CONTENT}
                if "422" in responses:
                    responses["422"] = {"description": "Validation Error", "content": _ERROR_CONTENT}
        return schema

    app.openapi = openapi
