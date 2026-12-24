"""The new rejection types through the API: analysed, counted by name, and kept with the case (ADR-045, ADR-046)."""

import pytest
from bimanyay.categorise import CATEGORY_FOR_KIND
from bimanyay.evidence import CATEGORIES as WITH_EVIDENCE
from kadi.claim_facts import DenialCategory

from app.telemetry.claim_flow_metrics import CATEGORIES as COUNTED
from tests.clinical_helpers import client

BASE = {
    "policy_number": "SYN-RT-1", "insurer_name": "Synthetic Insurer", "policy_age_years": 4, "claimed_amount": 100000,
    "denied_or_deducted_amount": 60000, "denial_reason_raw": "Synthetic reason.", "diagnosis": "synthetic condition",
    "policy_clause_cited": True, "insurer_letter_date": "2026-11-04",
}
ANALYZE = "/api/v1/bimanyay/analyze"


def test_every_list_of_rejection_types_has_the_same_types():
    offered = {c.value for c in DenialCategory} - {"OTHER"}
    assert offered == set(CATEGORY_FOR_KIND.values()) == set(WITH_EVIDENCE) == set(COUNTED)


@pytest.mark.parametrize("extra, clause", [
    ({"denial_category": "WAITING_PERIOD", "waiting_period_kind": "SPECIFIC_DISEASE"}, "clause 1.7"),
    ({"denial_category": "MISSING_DOCUMENTS", "missing_papers_from_hospital": True}, "17(c)"),
    ({"denial_category": "SUB_LIMIT_OR_COPAY", "policy_limit_kind": "CO_PAYMENT", "policy_limit_value": 10, "limit_is_only_reason": True}, "17(b)"),
])
def test_a_ground_reaches_the_letter(extra, clause):
    body = client.post(ANALYZE, json={**BASE, **extra}).json()
    assert body["outcome"] == "GROUNDS_FOUND"
    assert clause in body["regulatory_violations"][0]["clause_reference"] and clause in body["level_1_gro_appeal"]


@pytest.mark.parametrize("category", ["NON_PAYABLE_ITEMS", "REASONABLE_CHARGES", "CASHLESS_REFUSED"])
def test_types_without_a_rule_ask_and_claim_nothing(category):
    body = client.post(ANALYZE, json={**BASE, "denial_category": category}).json()
    assert body["outcome"] == "NEEDS_MORE_INFORMATION" and body["regulatory_violations"] == []


def test_a_waiting_period_the_rules_do_not_know_is_refused():
    assert client.post(ANALYZE, json={**BASE, "denial_category": "WAITING_PERIOD", "waiting_period_kind": "two years"}).status_code == 422
