"""The PDF is this project's own sheet. It used to be titled as an IRDAI standard form (audit 2026-12-19, D11)."""

import fitz

from daavisetu.generator import ClaimData, generate_preauth_pdf


def _text():
    data = ClaimData(policy_number="P-1", patient_name="Asha Rao", hospital_name="City Care", diagnosis="Fever",
                     treatment_plan="Observation", estimated_cost=1000)
    pdf = generate_preauth_pdf("CLAIM-1", data)
    return " ".join(fitz.open(stream=pdf, filetype="pdf")[0].get_text().split())


def test_the_sheet_does_not_claim_to_be_a_standard_form():
    text = _text().lower()
    assert "annexure" not in text
    assert "standard cashless" not in text
    assert "guidelines on standardization" not in text


def test_the_sheet_says_what_it_is():
    assert "This is not an IRDAI or insurer form" in _text()
