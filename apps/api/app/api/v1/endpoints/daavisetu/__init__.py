"""
DaaviSetu API Endpoints.

Claim and pre-authorisation document generation (``claims``) and institution playbooks with
pre-authorisation readiness (``readiness``, ADR-011), what follows the request (``after_request``, ADR-069) and the
full standard form (``standard_form``, ADR-074). ``coverage`` compares the policy with the plan (ADR-083).
"""

from fastapi import APIRouter

from app.api.v1.endpoints.daavisetu import after_request, claims, coverage, readiness, standard_form
from app.services.daavisetu_claims import (  # noqa: F401 — re-exported for existing importers
    _claim_data_from_record,
    claim_data_from_record,
)

router = APIRouter()
for _group in (claims, standard_form, coverage, after_request, readiness):
    router.include_router(_group.router)
