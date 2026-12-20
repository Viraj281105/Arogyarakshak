"""Structured logging, request correlation and response hardening headers.

- Every request gets an id (a caller's well-formed ``X-Request-ID`` is reused, otherwise
  a new one), echoed in the response header and attached to every log record emitted
  while the request is handled (work a BackgroundTask runs after the response has been
  sent is not guaranteed to carry it).
- ``LOG_FORMAT=json`` writes one JSON object per line for a log collector.
- The access log names the *route template* (``/api/v1/kadi/cases/{case_id}``), never
  the concrete path or query string, so case ids and search terms stay out of logs.

Nothing here logs request or response bodies, headers other than the request id, or
uploaded document content.
"""

import contextvars
import json
import logging
import re
import time
import traceback
import uuid
from datetime import datetime, timezone
from typing import List, Optional, Tuple

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse, Response

from app.telemetry import metrics as telemetry_metrics
from app.telemetry.tracing import current_trace_id

REQUEST_ID_HEADER = "X-Request-ID"
METRICS_PATH = "/metrics"
_VALID_REQUEST_ID = re.compile(r"^[A-Za-z0-9._-]{8,64}$")

request_id_var: contextvars.ContextVar[Optional[str]] = contextvars.ContextVar("request_id", default=None)

access_logger = logging.getLogger("arogyarakshak.access")
error_logger = logging.getLogger("arogyarakshak.api")

INTERNAL_ERROR_DETAIL = "An unexpected server error occurred."

# Applied to every response. The API serves JSON, PDFs and ZIPs that can contain health
# information: nothing should be cached by a browser or an intermediary, sniffed into a
# different type, framed, or leak a referrer.
SECURITY_HEADERS = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "no-referrer",
    "Cache-Control": "no-store",
    "Cross-Origin-Resource-Policy": "same-site",
}


class RequestContextFilter(logging.Filter):
    """Adds ``request_id`` (or ``-``) to every record so formatters can use it."""

    def filter(self, record: logging.LogRecord) -> bool:
        record.request_id = request_id_var.get() or "-"
        return True


class JsonFormatter(logging.Formatter):
    def __init__(self, service: str, environment: str):
        super().__init__()
        self.service = service
        self.environment = environment

    def format(self, record: logging.LogRecord) -> str:
        payload = {
            "timestamp": datetime.fromtimestamp(record.created, tz=timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "service": self.service,
            "environment": self.environment,
            "request_id": getattr(record, "request_id", None) or request_id_var.get(),
            # Joins a log line to its trace in Grafana (null unless OTEL_ENABLED and a span is active).
            "trace_id": current_trace_id(),
        }
        for key in ("method", "route", "status_code", "duration_ms"):
            if hasattr(record, key):
                payload[key] = getattr(record, key)
        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)
        return json.dumps(payload, ensure_ascii=False)


def configure_logging(log_format: str, level: str, environment: str, service: str = "arogyarakshak-api") -> None:
    """Idempotent root-logger set-up (also used under uvicorn, whose own loggers keep
    their handlers)."""
    handler = logging.StreamHandler()
    handler.addFilter(RequestContextFilter())
    if log_format == "json":
        handler.setFormatter(JsonFormatter(service=service, environment=environment))
    else:
        handler.setFormatter(
            logging.Formatter("%(asctime)s %(levelname)s %(name)s [req=%(request_id)s] %(message)s")
        )
    root = logging.getLogger()
    for existing in list(root.handlers):
        if getattr(existing, "_arogyarakshak", False):
            root.removeHandler(existing)
    handler._arogyarakshak = True  # type: ignore[attr-defined]
    root.addHandler(handler)
    root.setLevel(level.upper())


def resolve_request_id(incoming: Optional[str]) -> str:
    if incoming and _VALID_REQUEST_ID.match(incoming):
        return incoming
    return uuid.uuid4().hex


_templates: Optional[List[Tuple[int, re.Pattern, str]]] = None


def _compile_templates(app) -> List[Tuple[int, re.Pattern, str]]:
    compiled = []
    for template in app.openapi().get("paths", {}):
        pattern = "^" + re.sub(r"\\{[^/]+?\\}", "[^/]+", re.escape(template)) + "$"
        literal_segments = sum(1 for seg in template.split("/") if seg and not seg.startswith("{"))
        compiled.append((literal_segments, re.compile(pattern), template))
    # Most literal segments first, so /cases/claim-pack wins over /cases/{case_id}.
    return sorted(compiled, key=lambda item: -item[0])


def warm_route_templates(app) -> None:
    global _templates
    _templates = _compile_templates(app)


def route_template(request: Request) -> str:
    """The route's path template, e.g. ``/api/v1/kadi/cases/{case_id}``, so concrete ids
    never reach the access log. Resolved from the app's public OpenAPI paths; how a
    middleware can see the matched route differs between FastAPI/Starlette versions."""
    global _templates
    if _templates is None:
        _templates = _compile_templates(request.app)
    path = request.url.path
    for _literals, pattern, template in _templates:
        if pattern.match(path):
            return template
    return "<unmatched>"


def error_location(exc: BaseException) -> str:
    """The innermost frame's ``file:line in function``: where it failed, without the message or any value."""
    frames = traceback.extract_tb(exc.__traceback__)
    if not frames:
        return "unknown"
    return f"{frames[-1].filename.replace(chr(92), '/').rsplit('/', 1)[-1]}:{frames[-1].lineno} in {frames[-1].name}"


def internal_error_response(request: Request, exc: BaseException) -> JSONResponse:
    """The 500 answer for an unhandled exception, with its server-side log line.

    Logged: the exception TYPE, the route template, the request id (via the log filter), a
    correlation id and the innermost frame's ``file:line in function``. Never the exception
    message or source text: an exception can quote document content (names, diagnoses,
    amounts), which must not reach a log (PHI rule). The body carries no exception text either.
    """
    error_id = uuid.uuid4().hex[:12]
    where = error_location(exc)
    error_logger.error(
        "Unhandled exception [%s] %s on %s at %s", error_id, type(exc).__name__, route_template(request), where
    )
    return JSONResponse(
        status_code=500,
        content={"detail": INTERNAL_ERROR_DETAIL, "message": INTERNAL_ERROR_DETAIL, "error_id": error_id},
    )


class RequestContextMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next) -> Response:
        request_id = resolve_request_id(request.headers.get(REQUEST_ID_HEADER))
        token = request_id_var.set(request_id)
        started = time.perf_counter()
        status_code = 500
        try:
            try:
                response = await call_next(request)
            except Exception as exc:  # noqa: BLE001 - last line of defence, answered below
                # Starlette's own 500 handler sits OUTSIDE this middleware, so an exception left to
                # it would reach the client without the request id and hardening headers (and log
                # req=-). Answer it here, inside the request context.
                response = internal_error_response(request, exc)
            status_code = response.status_code
        finally:
            template = route_template(request)
            if request.url.path != METRICS_PATH:
                duration = time.perf_counter() - started
                telemetry_metrics.record_http_request(request.method, template, status_code, duration)
                telemetry_metrics.record_upload_rejection_from_response(request.method, template, status_code)
            if template != "/health":
                access_logger.info(
                    "%s %s %s",
                    request.method,
                    template,
                    status_code,
                    extra={
                        "method": request.method,
                        "route": template,
                        "status_code": status_code,
                        "duration_ms": round((time.perf_counter() - started) * 1000, 1),
                    },
                )
            request_id_var.reset(token)
        response.headers[REQUEST_ID_HEADER] = request_id
        for name, value in SECURITY_HEADERS.items():
            response.headers.setdefault(name, value)
        return response
