"""ADR-069: the sheet holds only what the person confirmed, every file is read back, and a refusal reaches BimaNyay."""

import asyncio
import io
import logging

import pytest
from pypdf import PdfReader
from reportlab.pdfgen import canvas
from sqlalchemy import select

from app.models import DaaviSetuClaim
from tests.clinical_helpers import K, client, make_case
from tests.conftest import TestingSessionLocal

D = "/api/v1/daavisetu"
ME = {"policy_number": "POL-1", "patient_name": "Asha Rao"}
SHEET = {**ME, "hospital_name": "City Care Hospital", "diagnosis": "K35.8 Acute appendicitis",
         "treatment_plan": "Laparoscopic Appendectomy", "estimated_cost": 45030}


def _progress(case_id):
    body = client.get(f"{D}/cases/{case_id}/claim/progress")
    assert body.status_code == 200, body.text
    return {f["field"]: f for f in body.json()["fields"]}


def _submit(case_id, **body):
    return client.post(f"{D}/cases/{case_id}/claim", json=body)


def _facts(case_id):
    return {f["key"]: f["value"] for f in client.get(f"{K}/cases/{case_id}/facts").json()["facts"]}


def _keep(case_id, **facts):
    res = client.put(f"{K}/cases/{case_id}/facts", json={"facts": [{"key": k, "value": v, "source": "typed"} for k, v in facts.items()]})
    assert res.status_code == 200, res.text


def _change_row(case_id, **values):
    async def change():
        async with TestingSessionLocal() as s:
            row = (await s.execute(select(DaaviSetuClaim).where(DaaviSetuClaim.case_id == case_id))).scalar_one()
            for name, value in values.items():
                setattr(row, name, value)
            await s.commit()

    asyncio.run(change())


def test_the_case_proposes_and_the_sheet_waits():
    case_id = make_case()
    _keep(case_id, policy_number="POL-1")
    fields = _progress(case_id)
    assert fields["policy_number"]["state"] == "waiting" and fields["policy_number"]["proposals"][0]["source"] == "case_fact"
    assert fields["diagnosis"]["state"] == "waiting" and fields["diagnosis"]["proposals"][0]["source"] == "document"
    assert fields["estimated_cost"]["proposals"][0]["source"] == "bill_total"
    assert fields["patient_name"]["state"] == "missing"
    assert all(f["value"] is None for f in fields.values())


def test_an_unconfirmed_value_never_makes_a_pdf():
    case_id = make_case()
    refused = _submit(case_id, **ME)
    assert refused.status_code == 422
    detail = refused.json()["detail"]
    assert set(detail["unconfirmed_fields"]) == {"hospital_name", "diagnosis", "treatment_plan", "estimated_cost"}
    assert detail["missing_fields"] == []
    assert client.get(f"{D}/cases/{case_id}/claim/pdf").status_code == 409
    # One yes short is still a no.
    assert _submit(case_id, **{k: v for k, v in SHEET.items() if k != "diagnosis"}).json()["detail"]["unconfirmed_fields"] == ["diagnosis"]
    assert _submit(case_id, **SHEET).status_code == 200
    assert client.get(f"{D}/cases/{case_id}/claim/pdf").status_code == 200
    assert {f["state"] for f in _progress(case_id).values()} == {"filled"}


def test_blank_text_is_no_confirmation():
    case_id = make_case()
    assert _submit(case_id, **{**SHEET, "hospital_name": "   "}).json()["detail"]["unconfirmed_fields"] == ["hospital_name"]
    assert _submit(case_id, **{**SHEET, "patient_name": "   "}).status_code == 422
    assert _submit(case_id, **{**SHEET, "estimated_cost": 0}).json()["detail"]["unconfirmed_fields"] == ["estimated_cost"]


def test_boxes_left_for_the_hospital_on_purpose():
    case_id = make_case()
    left = ["diagnosis", "treatment_plan", "estimated_cost"]
    made = _submit(case_id, **ME, hospital_name="City Care Hospital", left_for_hospital=left)
    assert made.status_code == 200, made.text
    assert made.json()["form_data"]["diagnosis"] == "" and made.json()["form_data"]["estimated_cost"] is None
    pdf = client.get(f"{D}/cases/{case_id}/claim/pdf")
    assert pdf.status_code == 200
    words = " ".join(" ".join(page.extract_text() for page in PdfReader(io.BytesIO(pdf.content)).pages).split())
    assert words.count("To be filled in by the hospital") == 3 and "INR 0.00" not in words
    assert {_progress(case_id)[f]["state"] for f in left} == {"left_for_hospital"}
    assert _submit(case_id, **ME, left_for_hospital=["hospital_name"]).status_code == 422


def test_a_sheet_from_before_this_rule_has_to_be_checked_again():
    case_id = make_case()
    assert _submit(case_id, **SHEET).status_code == 200
    _change_row(case_id, status="ready_for_review")
    for path in ("pdf", "package"):
        refused = client.get(f"{D}/cases/{case_id}/claim/{path}")
        assert refused.status_code == 409 and "check each value" in refused.json()["detail"]
    assert _progress(case_id)["diagnosis"]["value"] is None
    pack = client.get(f"{K}/cases/{case_id}/claim-pack")
    assert pack.status_code == 200 and b"checked again in DaaviSetu" in _unzipped(pack)
    assert _submit(case_id, **SHEET).status_code == 200
    assert client.get(f"{D}/cases/{case_id}/claim/pdf").status_code == 200


def _unzipped(res):
    import zipfile

    with zipfile.ZipFile(io.BytesIO(res.content)) as z:
        assert "preauth_form.pdf" not in z.namelist()
        return z.read("manifest.txt")


def test_a_value_that_cannot_be_printed_is_refused_before_it_is_stored():
    case_id = make_case()
    refused = _submit(case_id, **{**SHEET, "patient_name": "தமிழ்"})
    assert refused.status_code == 422
    detail = refused.json()["detail"]
    assert detail["failed_fields"] == [{"field": "patient_name", "reason": "cannot_be_printed"}]
    assert "patient name" in detail["message"] and "தமிழ்" not in detail["message"]
    assert client.get(f"{D}/cases/{case_id}/claim/pdf").status_code == 409


def test_a_stored_value_that_stops_reading_back_gives_no_file():
    case_id = make_case()
    assert _submit(case_id, **SHEET).status_code == 200
    _change_row(case_id, diagnosis="தமிழ்")
    for path in ("pdf", "package"):
        refused = client.get(f"{D}/cases/{case_id}/claim/{path}")
        assert refused.status_code == 422 and refused.json()["detail"]["failed_fields"][0]["field"] == "diagnosis"


def test_hindi_and_marathi_values_reach_the_file():
    case_id = make_case()
    marathi = {**SHEET, "patient_name": "सुनीता विष्णु देशमुख", "diagnosis": "तीव्र अपेंडिसाइटिस"}
    assert _submit(case_id, **marathi).status_code == 200
    assert client.get(f"{D}/cases/{case_id}/claim/pdf").content.startswith(b"%PDF")


def _form(**widths):
    buffer = io.BytesIO()
    page = canvas.Canvas(buffer)
    for at, (name, width) in enumerate(widths.items()):
        page.acroForm.textfield(name=name, x=50, y=700 - 40 * at, width=width, height=20, fontSize=12, forceBorder=True)
    page.save()
    return {"template": ("form.pdf", buffer.getvalue(), "application/pdf")}


def test_a_filled_form_with_a_value_cut_off_is_not_handed_over():
    case_id = make_case()
    assert _submit(case_id, **SHEET).status_code == 200
    fill = f"{D}/cases/{case_id}/claim/fill-template"
    good = client.post(fill, files=_form(patient_name=250))
    assert good.status_code == 200 and "missing_field=policy_number" in good.headers["X-Fill-Check"]
    cut = client.post(fill, files=_form(patient_name=250, diagnosis=30))
    assert cut.status_code == 422 and cut.json()["detail"]["failed_fields"] == [{"field": "diagnosis", "reason": "overflows_box"}]
    assert client.post(fill, files=_form(something_else=250)).status_code == 422


def test_a_question_from_the_insurer_is_answered_from_the_sheet_only(caplog):
    case_id = make_case()
    ask = f"{D}/cases/{case_id}/claim/question"
    asked = {"question": "SECRET-WORD please justify the admission and send the USG report"}
    # Nothing confirmed yet: the diagnosis the documents show is not quoted.
    assert "appendicitis" not in client.post(ask, json=asked).json()["draft"]
    assert _submit(case_id, **SHEET).status_code == 200
    with caplog.at_level(logging.DEBUG):
        body = client.post(ask, json=asked).json()
    assert body["topics"] == ["why_treatment", "reports"]
    assert "K35.8 Acute appendicitis" in body["draft"] and "treating doctor" in body["draft"]
    assert body["answers"][1]["documents"][0]["found"] is True
    assert "SECRET-WORD" not in caplog.text
    assert client.post(ask, json={}).status_code == 422
    assert client.post(ask, json={"question": "x" * 2001}).status_code == 422


def test_one_case_flows_from_the_request_through_a_question_to_bimanyay():
    case_id = make_case()
    assert _submit(case_id, **SHEET).status_code == 200
    assert client.post(f"{D}/cases/{case_id}/claim/question", json={"topics": ["cost"]}).status_code == 200
    over = client.post(f"{D}/cases/{case_id}/claim/refused", json={
        "insurer_name": "Synthetic Insurer", "reason": "Admission not justified", "letter_date": "2026-06-01", "whole_amount_refused": True})
    assert over.status_code == 200, over.text
    assert over.json()["next_module"] == "bimanyay" and over.json()["still_needed"] == ["policy_age_years"]
    facts = _facts(case_id)
    assert facts["denial_category"] == "CASHLESS_REFUSED"
    assert (facts["claimed_amount"], facts["denied_amount"]) == ("45030", "45030")
    # What the BimaNyay form sends once the person has given the one missing detail.
    checked = client.post(f"/api/v1/bimanyay/analyze?case_id={case_id}", json={
        "policy_number": facts["policy_number"], "insurer_name": facts["insurer_name"], "policy_age_years": 3,
        "claimed_amount": float(facts["claimed_amount"]), "denied_or_deducted_amount": float(facts["denied_amount"]),
        "denial_category": facts["denial_category"], "denial_reason_raw": facts["stated_reason"], "diagnosis": facts["diagnosis"],
        "insurer_letter_date": facts["letter_date"]})
    assert checked.status_code == 200, checked.text
    assert "cashless" in checked.text.lower() and "POL-1" in checked.text


def test_a_refusal_carries_nothing_that_was_not_confirmed():
    case_id = make_case()
    over = client.post(f"{D}/cases/{case_id}/claim/refused", json={}).json()
    assert over["carried"] == ["denial_category"] and _facts(case_id) == {"denial_category": "CASHLESS_REFUSED"}
    assert _submit(case_id, **SHEET).status_code == 200
    # Not sure how much was refused: the amount asked for is carried, the refused amount is left to be asked.
    over = client.post(f"{D}/cases/{case_id}/claim/refused", json={}).json()
    assert "claimed_amount" in over["carried"] and "denied_amount" in over["still_needed"]


def test_a_refusal_never_overwrites_another_dispute():
    case_id = make_case()
    _keep(case_id, denial_category="WAITING_PERIOD", stated_reason="Waiting period not over", policy_number="OLD")
    assert _submit(case_id, **SHEET).status_code == 200
    before = _facts(case_id)
    refused = client.post(f"{D}/cases/{case_id}/claim/refused", json={"reason": "New reason"})
    assert refused.status_code == 409 and _facts(case_id) == before


@pytest.mark.parametrize("body", [{"letter_date": "2999-01-01"}, {"letter_date": "yesterday"}, {"surprise": 1}])
def test_a_wrong_refusal_changes_nothing(body):
    case_id = make_case()
    assert client.post(f"{D}/cases/{case_id}/claim/refused", json=body).status_code == 422
    assert _facts(case_id) == {}


@pytest.mark.parametrize("method, path, body", [
    ("get", "progress", None), ("post", "question", {"topics": ["cost"]}), ("post", "refused", {})])
def test_the_new_routes_need_the_cases_consent(method, path, body):
    case_id = make_case(consent=False)
    url = f"{D}/cases/{case_id}/claim/{path}"
    assert (client.get(url) if method == "get" else client.post(url, json=body)).status_code == 403
