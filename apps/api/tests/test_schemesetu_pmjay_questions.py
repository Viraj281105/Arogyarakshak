"""The eligibility routes accept the two PM-JAY questions and pass them to the rules (plan item S1)."""

import pytest

from app.main import app
from tests.auth_test_client import AuthAwareTestClient

client = AuthAwareTestClient(app)

BASE = {"income": 900000, "location_state": "Karnataka", "medical_need": "Knee replacement"}


@pytest.mark.parametrize("fact", ["has_member_aged_70_or_above", "is_asha_or_anganwadi_family"])
def test_each_answer_reaches_the_rules(fact):
    response = client.post("/api/v1/schemesetu/eligibility", json={**BASE, fact: True})
    assert response.status_code == 200
    assert response.json()[0]["estimated_eligibility"] == "eligible"


def test_the_reasoning_route_uses_the_same_answers():
    response = client.post("/api/v1/schemesetu/eligibility/reasoning", json={**BASE, "has_member_aged_70_or_above": True})
    assert response.json()["scheme_results"][0]["estimated_eligibility"] == "eligible"
