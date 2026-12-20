"""The BillNyay appeal end to end: what is stored and returned never carries an invented detail."""

import json

import pytest

from app.config import settings
from app.services import billnyay_appeal, billnyay_llm
from billnyay.agents.letter_gate import find_unsupported_claims
from billnyay.agents.regulatory import run_regulatory_agent
from app.main import app
from tests.auth_test_client import AuthAwareTestClient

client = AuthAwareTestClient(app)

DOC = (b"Rejection letter. Denial code: DEN-4471. Treatment: Laparoscopic Appendectomy.\n"
       b"Reason: hospitalisation deemed for investigation only.\n")
FACTS = json.dumps({
    "denial_code": "DEN-4471", "insurer_reason_snippet": "hospitalisation deemed for investigation only",
    "policy_clause_text": "", "procedure_denied": "Laparoscopic Appendectomy", "confidence_score": 0.9,
    "raw_evidence_chunks": []})
LETTER = """To: The Grievance Redressal Officer
Dear Sir / Madam,
I ask for a review of decision DEN-4471 on Laparoscopic Appendectomy: hospitalisation deemed for investigation only.
SECTION I: CLINICAL JUSTIFICATION AND MEDICAL NECESSITY. Please state the clinical basis of the decision.
SECTION II: STATUTORY AND IRDAI GROUNDS. Please name the policy term relied on.
SECTION III: DEMAND AND TIMELINE. Please reply in writing within 30 days.
Yours faithfully,
The Insured
"""


class _Model:
    """Stands in for the live model. ``fail_on`` names the agent whose call falls back."""

    def __init__(self, letter, fail_on=None):
        self.letter, self.fail_on, self.used_fallback = letter, fail_on, False

    def generate(self, prompt, system="", **kwargs):
        agent = next(a for a in ("auditor", "clinician", "barrister") if f"{a} agent" in system.lower())
        if agent == self.fail_on:
            self.used_fallback = True
            return billnyay_llm.GroqClientFallback().generate(prompt, system=system, **kwargs)
        return {"auditor": FACTS, "clinician": '{"root": []}', "barrister": self.letter}[agent]


def _case_with_document(payload):
    case_id = client.post("/api/v1/kadi/cases", json={"consent_opt_in": True}).json()["id"]
    assert client.post(f"/api/v1/kadi/cases/{case_id}/upload", files={"file": ("denial.txt", payload)}).status_code == 202
    return case_id


def _draft(monkeypatch, model, language="en"):
    case_id = _case_with_document(DOC)  # read by the rules: the key is set only afterwards
    monkeypatch.setattr(settings, "groq_api_key", "test-key")
    monkeypatch.setattr(billnyay_appeal, "llm_client", lambda: model)
    res = client.post(f"/api/v1/billnyay/cases/{case_id}/appeal?language={language}")
    assert res.status_code == 200, res.text
    return case_id, res.json()


def test_a_supported_ai_draft_is_used(monkeypatch):
    _, data = _draft(monkeypatch, _Model(LETTER))
    assert data["appeal_letter"] == LETTER.strip()
    assert data["llm_backed"] is True
    assert data["ai_draft_blocked"] is False


@pytest.mark.parametrize("language", ["en", "hi", "mr"])
def test_a_fabricated_ai_draft_is_replaced_by_the_standard_letter(monkeypatch, language):
    _, data = _draft(monkeypatch, _Model(LETTER + "Policy No. ZZ-FAKE-99911, Rs 9,99,999, Dr. A. Sharma certified it."), language)
    assert "9,99,999" not in data["appeal_letter"]
    assert data["appeal_letter"].strip() == billnyay_llm.standard_appeal_letter(language).strip()
    assert data["ai_draft_blocked"] is True
    assert data["llm_backed"] is False


def test_a_failed_reading_never_becomes_the_insurers_reason(monkeypatch):
    case_id, data = _draft(monkeypatch, _Model(LETTER, fail_on="auditor"))
    assert data["denial_facts_extracted"] is False
    assert "DEN-999" not in json.dumps(data)
    # The model's letter names facts that were never read, so it must not be used either.
    assert data["ai_draft_blocked"] is True


def test_the_complaint_draft_never_carries_an_invented_denial():
    case_id = _case_with_document(DOC)
    body = client.post(f"/api/v1/billnyay/cases/{case_id}/grievance").json()
    for invented in ("DEN-999", "Audit deviation", "General ward treatment"):
        assert invented not in body["complaint_text"]


@pytest.mark.parametrize("language", ["en", "hi", "mr"])
def test_the_standard_letter_states_nothing_unsupported(language):
    letter = billnyay_llm.standard_appeal_letter(language)
    law = run_regulatory_agent(denial_data={})
    assert find_unsupported_claims(letter, billnyay_appeal.unspecified_denial(), law) == []


@pytest.mark.parametrize("phrase", ["active line of treatment", "medically necessary", "Consumer Protection",
                                    "unfair trade practice", "statutory turnaround"])
def test_the_standard_letter_asserts_no_unread_fact_or_unverified_law(phrase):
    assert phrase.lower() not in billnyay_llm.standard_appeal_letter("en").lower()
