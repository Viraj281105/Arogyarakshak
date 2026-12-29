"""ADR-074: the full standard form is made from the confirmed sheet and the answers in the request, and nothing is stored."""

import io
import logging

import pytest
from pypdf import PdfReader

from tests.clinical_helpers import K, client, make_case

D = "/api/v1/daavisetu"
SHEET = {"policy_number": "POL-1", "patient_name": "Asha Rao", "hospital_name": "City Care Hospital", "diagnosis": "K35.8 Acute appendicitis",
         "treatment_plan": "Laparoscopic Appendectomy", "estimated_cost": 45030}


def _case(sheet=True):
    case_id = make_case()
    if sheet:
        assert client.post(f"{D}/cases/{case_id}/claim", json=SHEET).status_code == 200
    return case_id


def _url(case_id):
    return f"{D}/cases/{case_id}/claim/standard-form"


def _make(case_id, **answers):
    return client.post(_url(case_id), json={"answers": answers})


def _text(res):
    assert res.status_code == 200, res.text
    return " ".join(" ".join(page.extract_text() for page in PdfReader(io.BytesIO(res.content)).pages).split())


def test_the_form_lists_every_field_and_waits_for_a_confirmed_sheet():
    case_id = _case(sheet=False)
    form = client.get(_url(case_id)).json()
    assert len(form["fields"]) == 92 and form["source"]["circular"] == "IRDA/HLT/REG/CIR/86/05/2019"
    assert form["from_sheet"] is None and form["proposals"] == {}
    assert _make(case_id).status_code == 409


def test_a_clinical_value_or_cost_on_the_sheet_is_not_put_in_the_doctors_boxes():
    case_id = _case()
    assert client.get(_url(case_id)).json()["from_sheet"] == {k: SHEET[k] for k in ("hospital_name", "patient_name", "policy_number")}
    text = _text(_make(case_id, gender="Female", occupation="Teacher"))
    assert "Asha Rao" in text and "[X] Female" in text and "Teacher" in text
    assert "appendicitis" not in text.lower() and "K35" not in text and "45,030" not in text and "45030" not in text
    assert "[X] Yes" not in text and "[X] No" not in text


def test_a_proposed_insurer_is_not_on_the_form_without_a_yes():
    case_id = _case()
    client.put(f"{K}/cases/{case_id}/facts", json={"facts": [{"key": "insurer_name", "value": "Synthetic Insurer", "source": "typed"}]})
    assert client.get(_url(case_id)).json()["proposals"]["tpa_or_insurer"][0]["value"] == "Synthetic Insurer"
    assert "Synthetic Insurer" not in _text(_make(case_id))
    assert "Synthetic Insurer" in _text(_make(case_id, tpa_or_insurer="Synthetic Insurer"))


@pytest.mark.parametrize("answers, field", [
    ({"provisional_diagnosis": "Fever"}, "provisional_diagnosis"), ({"diagnosis_icd_10": "K35.8"}, "diagnosis_icd_10"),
    ({"total_cost": "45030"}, "total_cost"), ({"history_diabetes": "01/2020"}, "history_diabetes"),
    ({"patient_signature": "Asha Rao"}, "patient_signature"), ({"patient_name": "Someone Else"}, "patient_name"), ({"age": "SECRET"}, "age")])
def test_a_refused_answer_is_named_and_not_repeated(answers, field, caplog):
    case_id = _case()
    with caplog.at_level(logging.DEBUG):
        refused = _make(case_id, **answers)
    assert refused.status_code == 422
    assert [f["field"] for f in refused.json()["detail"]["failed_fields"]] == [field]
    assert next(iter(answers.values())) not in refused.text and "SECRET" not in caplog.text


def test_the_answers_are_neither_stored_nor_logged(caplog):
    case_id = _case()
    with caplog.at_level(logging.DEBUG):
        assert "UNUSUAL-WORD" in _text(_make(case_id, occupation="UNUSUAL-WORD"))
    assert "UNUSUAL-WORD" not in caplog.text
    assert "UNUSUAL-WORD" not in _text(_make(case_id))
    assert "UNUSUAL-WORD" not in client.get(_url(case_id)).text + client.get(f"{K}/cases/{case_id}/facts").text


@pytest.mark.parametrize("body", [{"answers": {"occupation": 5}}, {"answers": {f"x{n}": "y" for n in range(21)}}, {"other": 1}, []])
def test_a_body_of_another_shape_is_refused(body):
    assert client.post(_url(_case()), json=body).status_code == 422


def test_both_routes_need_the_cases_consent():
    case_id = make_case(consent=False)
    assert client.get(_url(case_id)).status_code == 403 and _make(case_id).status_code == 403
