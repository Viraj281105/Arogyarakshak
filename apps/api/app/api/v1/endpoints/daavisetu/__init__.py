"""
DaaviSetu API Endpoints.

Claim and pre-authorisation document generation (``claims``) and institution playbooks with
pre-authorisation readiness (``readiness``, ADR-011), and what follows the request (``after_request``, ADR-069).
"""

from fastapi import APIRouter

from app.api.v1.endpoints.daavisetu import after_request, claims, readiness
from app.services.daavisetu_claims import (  # noqa: F401 — re-exported for existing importers
    _claim_data_from_record,
    claim_data_from_record,
)

router = APIRouter()
for _group in (claims, after_request, readiness):
    router.include_router(_group.router)
