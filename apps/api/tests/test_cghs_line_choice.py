"""A bill line that could mean several CGHS rows is a question for the person, and their answer is kept with the case."""

import io
import zipfile
from pathlib import Path
from types import SimpleNamespace

import pytest

from app.services import billnyay_audit as bn
from tests.clinical_helpers import K, client


def _audit(name, value=5000, meta=None, **kwargs):
    return bn.audit_billing_lines("case", [SimpleNamespace(id="e1", name=name, value=value, meta=meta)], **kwargs).audit_items[0]


def _case(text=b"MRI Brain: 9000\nZzyzx Gadget Fee: 900\nTotal: 9900", consent=True):
    case_id = client.post(f"{K}/cases", json={"consent_opt_in": consent}).json()["id"]
    if consent:
        client.post(f"{K}/cases/{case_id}/upload", files={"file": ("bill.txt", text)})
    return case_id


def _lines(audit):
    return {i["item_name"]: i for i in audit["audit_items"]}


def _run(case_id):
    return client.post(f"/api/v1/billnyay/cases/{case_id}/audit").json()


def _choose(case_id, line_id, code):
    return client.put(f"/api/v1/billnyay/cases/{case_id}/lines/{line_id}/cghs-row", json={"code": code})


# --- the audit rule -----------------------------------------------------------
def test_a_line_that_names_one_row_of_the_full_list_is_compared_and_says_which_row():
    item = _audit("Laparoscopic Cholecystectomy", 90000)
    assert item.benchmarked and item.cghs_row.code == "AG094"
    assert item.cghs_benchmark == item.cghs_row.rate
    assert item.candidates == [] and item.choice is None
    facts = {f.label: f.value for r in item.explanation.rules for f in r.facts}
    assert facts["How the line was matched"] == "every word that matters in the line fits this one row"


def test_a_line_that_could_be_several_rows_is_not_compared_and_offers_them():
    item = _audit("MRI Brain", 9000)
    assert item.status == "not_benchmarked" and item.cghs_benchmark is None and item.cghs_row is None
    assert {"RI089", "RI090"} <= {c.code for c in item.candidates}
    assert all(c.name and c.rate > 0 and c.unit for c in item.candidates)
    assert "Choose" in item.not_benchmarked_reason
    assert item.explanation.undetermined[0].code == "NEEDS_YOUR_CHOICE"


def test_the_row_the_person_chose_is_used_and_marked_as_their_choice():
    item = _audit("MRI Brain", 9000, {"cghs_choice": "RI089"})
    assert item.benchmarked and item.cghs_row.code == "RI089" and item.choice == "RI089"
    assert item.candidates, "the person can still change their answer"
    chosen = [e for e in item.explanation.evidence if e.label == "CGHS row you chose"]
    assert chosen and chosen[0].provenance.value == "USER_ENTERED"


def test_none_of_these_keeps_the_line_out_of_the_comparison():
    item = _audit("MRI Brain", 9000, {"cghs_choice": "NONE"})
    assert item.status == "not_benchmarked" and item.choice == "NONE" and item.candidates
    assert item.explanation.undetermined[0].code == "YOU_SAID_NONE_FITS"


def test_a_saved_choice_the_line_no_longer_offers_is_ignored():
    item = _audit("MRI Brain", 9000, {"cghs_choice": "AG094"})
    assert item.status == "not_benchmarked" and item.choice is None


def test_a_chosen_row_priced_per_visit_still_needs_the_number_of_visits():
    item = _audit("Doctor Consultation", 1500, {"cghs_choice": "CN001"})
    assert item.status == "not_benchmarked" and item.choice == "CN001" and "how many visits" in item.not_benchmarked_reason


def test_the_hand_picked_names_still_come_first():
    item = _audit("Total Knee Replacement", 300000)
    assert item.cghs_benchmark == 152000.0 and item.cghs_row.code == "OR089" and item.candidates == []


def test_a_rate_table_passed_in_is_used_alone():
    item = _audit("Laparoscopic Cholecystectomy", 90000, rates_source={"x": 1.0})
    assert not item.benchmarked and item.candidates == []


# --- the route ----------------------------------------------------------------
def test_a_choice_is_saved_and_used_by_the_next_audit_and_can_be_undone():
    case_id = _case()
    line = _lines(_run(case_id))["MRI Brain"]
    assert line["line_id"] and not line["benchmarked"]
    res = _choose(case_id, line["line_id"], "RI089")
    assert res.status_code == 200, res.text
    assert _lines(res.json())["MRI Brain"]["benchmarked"]
    again = _run(case_id)
    assert _lines(again)["MRI Brain"]["choice"] == "RI089" and again["benchmarked_count"] == 1
    undone = _choose(case_id, line["line_id"], None).json()
    assert _lines(undone)["MRI Brain"]["choice"] is None and undone["benchmarked_count"] == 0


@pytest.mark.parametrize("code", ["AG094", "nonsense", "", "none"])
def test_only_a_row_that_was_offered_for_the_line_can_be_chosen(code):
    case_id = _case()
    line = _lines(_run(case_id))["MRI Brain"]
    assert _choose(case_id, line["line_id"], code).status_code == 422
    assert _lines(_run(case_id))["MRI Brain"]["choice"] is None


def test_a_line_with_nothing_to_choose_cannot_be_given_a_row():
    case_id = _case()
    line = _lines(_run(case_id))["Zzyzx Gadget Fee"]
    assert _choose(case_id, line["line_id"], "NONE").status_code == 422


def test_a_line_of_another_case_is_not_found():
    mine, other = _case(), _case()
    theirs = _lines(_run(other))["MRI Brain"]["line_id"]
    assert _choose(mine, theirs, "RI089").status_code == 404
    assert _lines(_run(other))["MRI Brain"]["choice"] is None


def test_a_case_without_consent_is_refused():
    assert _choose(_case(consent=False), "x", None).status_code == 403


def test_the_letter_and_the_claim_pack_name_the_row():
    case_id = _case(b"MRI Brain: 90000\nTotal: 90000")
    line = _lines(_run(case_id))["MRI Brain"]
    _choose(case_id, line["line_id"], "RI089")
    letter = client.post(f"/api/v1/billnyay/cases/{case_id}/appeal").json()["appeal_letter"]
    assert "MRI Brain: billed ₹90,000" in letter and "CGHS row RI089" in letter
    pack = client.get(f"/api/v1/kadi/cases/{case_id}/claim-pack")
    text = zipfile.ZipFile(io.BytesIO(pack.content)).read("03_bill_audit.txt").decode()
    assert "CGHS row RI089" in text and "row chosen by the person" in text


@pytest.mark.parametrize("app", ["apps/web/app/components/modules/billnyay", "apps/mobile/src/screens/billnyay"])
def test_both_apps_translate_the_exact_sentences_the_server_sends(app):
    picker = (Path(__file__).resolve().parents[3] / app / "CghsRowPicker.tsx").read_text(encoding="utf-8")
    assert bn._CHOOSE in picker and bn._NONE_FITS in picker
