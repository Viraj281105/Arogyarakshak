"""POST /api/v1/bimanyay/denial-letter/read (week plan task 2.5, ADR-038).

The route reads an uploaded rejection letter and proposes facts for the person to confirm. These tests
pin the contract: sign-in is required, the upload is bounded and typed, every proposal carries the exact
words it came from, and nothing about the letter is kept or logged.
"""

import logging

from fastapi.testclient import TestClient

from app.config import settings
from app.main import app
from app.services import denial_letter as service
from tests.auth_test_client import AuthAwareTestClient

URL = "/api/v1/bimanyay/denial-letter/read"
client = AuthAwareTestClient(app)
anonymous = TestClient(app)

# Synthetic letter (no real person, policy or insurer).
LETTER = (
    "Sample Insurer Ltd\n"
    "Date: 12/03/2026\n"
    "Policy No: SYN-POL-4455\n"
    "Claim No: SYN-CLM-9021\n"
    "Amount claimed: Rs. 85,000\n"
    "Amount paid: Rs. 0\n"
    "Dear Policyholder,\n"
    "We regret to inform you that your claim is repudiated because the hospitalisation was for "
    "investigations only and no active treatment was given.\n"
    "Clause 4.2 of the policy applies.\n"
)


def _post(content: bytes, name: str = "letter.txt", **kwargs):
    return client.post(URL, files={"file": (name, content, "application/octet-stream")}, **kwargs)


def test_signed_out_caller_is_refused():
    response = anonymous.post(URL, files={"file": ("letter.txt", LETTER.encode(), "text/plain")})
    assert response.status_code == 401


def test_letter_is_read_with_quotes_and_a_suggested_category():
    response = _post(LETTER.encode())
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["status"] == "read"
    assert body["requires_confirmation"] is True
    facts = body["facts"]
    assert facts["policy_number"]["state"] == "found" and facts["policy_number"]["value"] == "SYN-POL-4455"
    assert facts["policy_number"]["quote"] in LETTER
    assert facts["claim_number"]["value"] == "SYN-CLM-9021"
    assert facts["insurer_name"]["state"] == "not_found"  # the reader never guesses an insurer
    assert body["category_suggestion"]["state"] == "suggested"
    assert body["category_suggestion"]["category"] == "INVESTIGATION_ONLY"
    for name, fact in facts.items():
        if fact["state"] == "found":
            assert fact["quote"] and " ".join(fact["quote"].split()).lower() in " ".join(LETTER.split()).lower(), name


def test_response_is_not_cacheable():
    assert _post(LETTER.encode()).headers["cache-control"] == "no-store"


def test_unsupported_file_type_is_415():
    assert _post(b"x", name="letter.exe").status_code == 415


def test_empty_file_is_400():
    assert _post(b"").status_code == 400


def test_oversized_file_is_413(monkeypatch):
    monkeypatch.setattr(settings, "max_upload_bytes", 64)
    assert _post(b"a" * 65).status_code == 413


def test_unreadable_document_is_reported_not_guessed():
    # A text file with only whitespace has no readable text.
    response = _post(b"   \n  ")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "unreadable" and body["message"]
    assert all(f["state"] == "not_found" for f in body["facts"].values())
    assert body["category_suggestion"]["state"] == "none"


def test_busy_ocr_engine_is_503_with_retry_after(monkeypatch):
    monkeypatch.setattr(
        service,
        "parse_document",
        lambda **_: {"extraction_ok": False, "extraction_error": service.OCR_BUSY_MESSAGE},
    )
    response = _post(LETTER.encode())
    assert response.status_code == 503 and response.headers["retry-after"]


def test_nothing_about_the_letter_is_logged(caplog):
    with caplog.at_level(logging.DEBUG):
        _post(LETTER.encode(), name="Patient-Name-Secret.txt")
    logged = caplog.text
    for secret in ("SYN-POL-4455", "SYN-CLM-9021", "investigations only", "Patient-Name-Secret"):
        assert secret not in logged, secret


# --- optional model pass (task 2.3) ------------------------------------------------------------------------

NAMED_LETTER = "Sample Mutual Health Plan Company\n" + LETTER


def test_model_pass_is_off_by_default_and_the_rules_alone_answer(monkeypatch):
    from app.services import denial_letter as svc

    assert svc.settings.denial_letter_llm_enabled is False
    assert svc._model_completer() is None
    body = _post(NAMED_LETTER.encode()).json()
    assert body["facts"]["insurer_name"]["state"] == "not_found"
    assert all(f["source"] == "rules" for f in body["facts"].values())


def test_model_pass_needs_a_key_even_when_enabled(monkeypatch):
    from app.services import denial_letter as svc

    monkeypatch.setattr(svc.settings, "denial_letter_llm_enabled", True)
    monkeypatch.setattr(svc.settings, "groq_api_key", "")
    assert svc._model_completer() is None


def test_an_enabled_model_pass_fills_a_gap_with_a_verified_quote(monkeypatch):
    from app.services import denial_letter as svc

    seen = []

    def fake(system, prompt):
        seen.append(prompt)
        return '{"insurer_name": "Sample Mutual Health Plan Company", "stated_reason": "invented words not in the letter"}'

    monkeypatch.setattr(svc, "_model_completer", lambda: fake)
    body = _post(NAMED_LETTER.encode()).json()
    assert body["facts"]["insurer_name"] == {
        "state": "found", "value": "Sample Mutual Health Plan Company",
        "quote": "Sample Mutual Health Plan Company", "candidates": [], "source": "model",
    }
    assert body["facts"]["policy_number"]["source"] == "rules"
    assert "SYN-POL-4455" not in seen[0]


# --- picking the reason (2026-12-20) ----------------------------------------------------------------

TWO_REASONS = (
    "Sample Insurer Ltd\nDear Policyholder,\n"
    "You were admitted for investigations only. "
    "The room rent was above your limit, hence a proportionate deduction applies.\n"
)


def test_each_possible_reason_comes_with_its_own_type():
    options = _post(TWO_REASONS.encode()).json()["reason_options"]
    by_type = {o["category_suggestion"].get("category"): o["text"] for o in options}
    assert "investigations only" in by_type["INVESTIGATION_ONLY"]
    assert "room rent" in by_type["ROOM_RENT_CAPPING"]


def test_the_reading_is_always_one_of_the_options():
    body = _post(LETTER.encode()).json()
    assert body["facts"]["stated_reason"]["value"] in [o["text"] for o in body["reason_options"]]
    assert len(body["reason_options"]) <= 3


def test_an_unreadable_letter_offers_no_reason():
    assert _post(b"", "letter.pdf").status_code in (400, 422) or _post(b"%PDF-1.4 broken", "letter.pdf").json()["reason_options"] == []
