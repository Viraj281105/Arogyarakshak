"""Direct identifiers are masked before document text is sent to the language model."""

import json

import pytest

from kadi import extraction

DOCUMENT = (
    "City Hospital\n"
    "Patient Name: Asha Rao\n"
    "UHID: 889900\n"
    "Aadhaar: 2345 6789 0123\n"
    "Mobile: 9876543210\n"
    "Diagnosis: Appendicitis\n"
    "Total: 2500"
)
SECRETS = ("Asha Rao", "889900", "2345 6789 0123", "9876543210")


def _fake_model(monkeypatch, patient_name):
    seen = {}

    class FakeClient:
        def __init__(self, *args, **kwargs):
            pass

        def complete(self, request):
            seen["prompt"] = request.prompt

            class Response:
                text = json.dumps({"patient_name": patient_name, "diagnosis": "Appendicitis"})

            return Response()

    monkeypatch.setattr(extraction, "ResilientLlmClient", FakeClient)
    return seen


def test_identifiers_are_not_in_the_prompt(monkeypatch):
    seen = _fake_model(monkeypatch, "[REDACTED]")
    extraction.extract_entities_from_text(DOCUMENT, api_key="test")
    for secret in SECRETS:
        assert secret not in seen["prompt"]
    assert "Diagnosis: Appendicitis" in seen["prompt"]


@pytest.mark.parametrize(
    "document,name",
    [
        (DOCUMENT, "Asha Rao"),
        ("रोगी का नाम: आशा राव\nTotal: 2500", "आशा राव"),
        ("Patient Name        Asha Rao\nTotal: 2500", "Asha Rao"),
    ],
)
def test_patient_name_is_read_locally(monkeypatch, document, name):
    _fake_model(monkeypatch, "[REDACTED]")
    assert extraction.extract_entities_from_text(document, api_key="test").patient_name == name


def test_a_masked_value_is_never_reported_as_a_name(monkeypatch):
    _fake_model(monkeypatch, "[REDACTED]")
    assert extraction.extract_entities_from_text("Total: 2500", api_key="test").patient_name is None
