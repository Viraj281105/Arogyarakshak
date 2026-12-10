"""Privacy tests: record numbers and direct identifiers (failure register O3)."""

import pytest

from kadi.privacy.redaction import redact_pii


@pytest.mark.parametrize(
    "label,line",
    [
        ("UHID", "UHID: MH-2026-00481923"),
        ("policy number", "Policy No: POL-8800123456"),
        ("bill number", "Bill No: BL-77120934"),
        ("claim number", "Claim No: CLM-2026-5589120"),
        ("admission number", "IP No: IP-2026-009981"),
    ],
)
def test_labelled_record_numbers_are_redacted(label, line):
    value = line.split(":", 1)[1].strip()
    document = "Hospital X" + chr(10) + line + chr(10) + "Diagnosis: Appendicitis"
    assert value not in redact_pii(document)


@pytest.mark.parametrize(
    "line",
    [
        "Patient ID: P-2026-77881",
        "Hospital No: H/2026/5521",
        "IPD No: IPD-26-00912",
        "OPD No. OP/26/1182",
        "Reg. No.: R-88231",
        "CCN: 2026-CL-88213",
        "Pre-auth No: PA-77120",
        "Preauthorization ID: 88120931",
        "TPA ID: TPA-4412",
        "Health Card No: HC12345",
        "Ration Card No: RC2345678",
        "Employee ID: E1209",
        "PMJAY ID: PMJ123456789",
        "Beneficiary ID: BEN-88123",
        "URN: 2026-88-1123",
        "Lab No: L-9921",
        "Sample ID: S-11221",
        "Voter ID: ABC1234567",
        "Passport No: K1234567",
        "Driving Licence: MH12 20110012345",
    ],
)
def test_more_labelled_record_and_card_numbers_are_redacted(line):
    value = line.split(":", 1)[1].strip() if ":" in line else line.split(". ", 1)[1]
    document = "Hospital X" + chr(10) + line + chr(10) + "Diagnosis: Appendicitis"
    redacted = redact_pii(document)
    assert value not in redacted
    assert "Diagnosis: Appendicitis" in redacted


@pytest.mark.parametrize(
    "line",
    [
        # A circular reference the denial audit must keep (BimaNyay cites these).
        "Ref No. IRDAI/HLT/REG/CIR/177/09/2019",
        "Bed No: 12",
        "Total amount: 45,000",
        "Policy clause 4.1 excludes pre-existing diseases",
        "Patient no longer requires oxygen",
        "Hospital Name: City Care Hospital",
    ],
)
def test_billing_and_regulatory_content_is_kept(line):
    assert redact_pii(line) == line


@pytest.mark.parametrize("line", ["Aadhaar: 2345 6789 0123", "PAN: ABCDE1234F", "Mobile: 9876543210", "Phone: +91 98765 43210"])
def test_government_and_phone_identifiers_are_redacted(line):
    value = line.split(":", 1)[1].strip()
    assert value not in redact_pii(line)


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
