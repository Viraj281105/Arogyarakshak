"""The person picks which points go in the letter to the hospital (ADR-054)."""

import pytest

from app.services import billnyay_appeal
from tests.clinical_helpers import K, client
from tests.test_bill_checks_api import BILL, CLEAN, _audit, _case

MIXED = BILL.replace("Private Cabin 6 days 6000", "Private Cabin 6 days 6000\nLaparoscopic Appendectomy 900000\nNursing Care 800")


def _write(case_id, include, language="en"):
    return client.post(f"/api/v1/billnyay/cases/{case_id}/appeal?language={language}", json={"include": include})


def _by_name(audit):
    """Each question under the name of the line, or the kind of finding, it is about."""
    named = {}
    for q in audit["questions"]:
        if q["about"] == "line":
            named[audit["audit_items"][q["index"]]["item_name"]] = q
        elif q["about"] == "finding":
            named[audit["bill_checks"]["findings"][q["index"]]["kind"]] = q
    return named


def test_the_audit_lists_the_points_the_biggest_suggested_one_first():
    questions = _audit(_case(MIXED))["questions"]
    suggested = [q["amount"] for q in questions if q["suggested"]]
    assert len(suggested) >= 5 and suggested == sorted(suggested, reverse=True)
    assert [q["suggested"] for q in questions] == sorted((q["suggested"] for q in questions), reverse=True)


def test_the_letter_has_only_the_points_picked():
    case_id = _case(MIXED)
    named = _by_name(_audit(case_id))
    body = _write(case_id, [named["repeated_line"]["id"]]).json()
    letter = body["appeal_letter"]
    assert body["letter_kind"] == "hospital_bill_query" and body["llm_backed"] is False
    assert "Zzyzx Scan" in letter
    for left_out in ("900,000", "Nursing", "₹20,000", "Cabin", "Zzyzx Package"):
        assert left_out not in letter
    assert body["scorecard"]["issues"] == []


@pytest.mark.parametrize("language", ["en", "hi", "mr"])
def test_every_point_can_be_in_the_letter(language):
    case_id = _case(MIXED)
    audit = _audit(case_id)
    letter = _write(case_id, [q["id"] for q in audit["questions"]], language).json()["appeal_letter"]
    for asked in ("900,000", "Nursing Care", "₹20,000", "Private Cabin", "Zzyzx Package", "Zzyzx Scan"):
        assert asked in letter
    assert ("SUBJECT" in letter) == (language == "en")


def test_a_line_that_was_not_compared_is_asked_about_without_a_rate():
    case_id = _case(CLEAN)
    named = _by_name(_audit(case_id))
    letter = _write(case_id, [named["Zzyzx Scan"]["id"]]).json()["appeal_letter"]
    assert "Zzyzx Scan" in letter and "₹500" in letter and "CGHS" not in letter and "Cabin" not in letter


def test_the_picked_letter_is_the_one_in_the_pdf():
    case_id = _case(MIXED)
    body = _write(case_id, [_by_name(_audit(case_id))["repeated_line"]["id"]]).json()
    pdf = client.get(body["pdf_download_url"])
    assert pdf.status_code == 200 and pdf.content.startswith(b"%PDF")
    check = client.get(f"/api/v1/billnyay/cases/{case_id}/appeal/verify").json()
    assert check["sha256_hash"] == body["document_sha256"]


def test_a_point_that_is_no_longer_there_is_never_left_out_in_silence():
    case_id = _case(MIXED)
    first = _audit(case_id)["questions"][0]["id"]
    refused = _write(case_id, [first, "line:not-in-this-case"])
    assert refused.status_code == 409 and "audit again" in refused.json()["detail"]
    assert client.get(f"/api/v1/billnyay/cases/{case_id}/appeal/pdf").status_code == 409, "nothing was stored"


@pytest.mark.parametrize("include", [[], ["x"] * 501, ["x" * 301], "all"])
def test_an_empty_or_oversized_choice_is_refused(include):
    assert _write(_case(CLEAN), include).status_code == 422


def test_another_cases_line_is_refused():
    mine, other = _case(MIXED), _case(MIXED)
    line = next(q["id"] for q in _audit(other)["questions"] if q["about"] == "line")
    assert _write(mine, [line]).status_code == 409


def test_the_picked_letter_uses_no_language_model(monkeypatch):
    def refuse(*_args, **_kwargs):
        raise AssertionError("a letter with picked points must not use a language model")

    case_id = _case(MIXED)
    first = _audit(case_id)["questions"][0]["id"]
    monkeypatch.setattr(billnyay_appeal, "llm_client", refuse)
    assert _write(case_id, [first]).status_code == 200


def test_without_a_choice_the_letter_is_what_it_was():
    case_id = _case(BILL)
    plain = client.post(f"/api/v1/billnyay/cases/{case_id}/appeal").json()["appeal_letter"]
    assert client.post(f"/api/v1/billnyay/cases/{case_id}/appeal", json={"include": None}).json()["appeal_letter"] == plain
    suggested = [q["id"] for q in _audit(case_id)["questions"] if q["suggested"]]
    assert _write(case_id, suggested).json()["appeal_letter"] == plain, "the points ticked at first are the letter it had"


def test_consent_and_access_still_apply():
    case_id = client.post(f"{K}/cases", json={"consent_opt_in": False}).json()["id"]
    assert _write(case_id, ["line:x"]).status_code in (401, 403)
