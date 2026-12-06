"""Privacy tests for the open defects in docs/evaluation/failure-register-2026-12-05.md.

Tests marked ``xfail(strict=True)`` describe behaviour the project promises but does not yet
deliver. They are expected to fail today; when the defect is fixed they start passing, strict mode
turns that into a failure, and the marker must be removed. They are evidence, not noise.
"""

import pytest

from kadi.privacy.redaction import redact_pii

OPEN_O3 = pytest.mark.xfail(strict=True, reason="O3: bill, claim and admission numbers survive redaction (failure register)")


@pytest.mark.parametrize(
    "label,line",
    [
        ("UHID", "UHID: MH-2026-00481923"),
        ("policy number", "Policy No: POL-8800123456"),
        pytest.param("bill number", "Bill No: BL-77120934", marks=OPEN_O3),
        pytest.param("claim number", "Claim No: CLM-2026-5589120", marks=OPEN_O3),
        pytest.param("admission number", "IP No: IP-2026-009981", marks=OPEN_O3),
    ],
)
def test_labelled_record_numbers_are_redacted(label, line):
    value = line.split(":", 1)[1].strip()
    document = "Hospital X" + chr(10) + line + chr(10) + "Diagnosis: Appendicitis"
    assert value not in redact_pii(document)


@pytest.mark.parametrize("line", ["Aadhaar: 2345 6789 0123", "PAN: ABCDE1234F", "Mobile: 9876543210", "Phone: +91 98765 43210"])
def test_government_and_phone_identifiers_are_redacted(line):
    value = line.split(":", 1)[1].strip()
    assert value not in redact_pii(line)


@pytest.mark.xfail(strict=True, reason="Document text goes to Groq unmasked so the model can read the patient name (failure register)")
def test_direct_identifiers_do_not_reach_the_language_model(monkeypatch):
    from kadi import extraction

    seen = {}

    class FakeClient:
        def __init__(self, *a, **k): ...
        def complete(self, request):
            seen["prompt"] = request.prompt
            raise RuntimeError("stop after capturing the prompt")

    monkeypatch.setattr(extraction, "ResilientLlmClient", FakeClient)
    extraction.extract_entities_from_text("Patient: Asha Rao\nAadhaar: 2345 6789 0123\nMobile: 9876543210\nTotal 2,500.00", api_key="test")
    assert "2345 6789 0123" not in seen["prompt"]
    assert "9876543210" not in seen["prompt"]
