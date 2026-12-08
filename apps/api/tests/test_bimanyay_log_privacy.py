"""A failed denial analysis must not write the policy number to the log."""

import asyncio
import logging

import pytest

from app.api.v1.endpoints import bimanyay
from bimanyay.models import ClaimDenialInput


def test_failure_log_omits_the_policy_number(monkeypatch, caplog):
    def explode(*args, **kwargs):
        raise RuntimeError("boom for POL-SECRET-77")

    monkeypatch.setattr(bimanyay, "analyze_insurance_denial", explode)
    request = ClaimDenialInput(
        policy_number="POL-SECRET-77",
        insurer_name="Demo Insurer",
        policy_age_years=3,
        claimed_amount=100,
        denied_or_deducted_amount=100,
        denial_category="EXCLUSION_CLAUSE",
        denial_reason_raw="reason",
        diagnosis="diagnosis",
    )
    with caplog.at_level(logging.ERROR), pytest.raises(RuntimeError):
        asyncio.run(bimanyay.analyze_denial(request, case_id=None, db=None, principal=None))

    assert "RuntimeError" in caplog.text
    assert "POL-SECRET-77" not in caplog.text
