"""A rate per visit, day or eye needs a count. When the bill line states none, the person can give it, and every output says so."""

import io
import zipfile
from pathlib import Path
from types import SimpleNamespace

import pytest

from app.services import billnyay_audit as bn
from billnyay import full_list
from tests.clinical_helpers import K, client

VISITS = {"cghs_choice": "CN001"}


def _audit(name, value=5000, meta=None):
    return bn.audit_billing_lines("case", [SimpleNamespace(id="e1", name=name, value=value, meta=meta)]).audit_items[0]


def _case(text=b"ICU Charges: 90000\nMRI Brain: 9000\nTotal: 99000", consent=True):
    case_id = client.post(f"{K}/cases", json={"consent_opt_in": consent}).json()["id"]
    if consent:
        client.post(f"{K}/cases/{case_id}/upload", files={"file": ("bill.txt", text)})
    return case_id


def _run(case_id):
    return client.post(f"/api/v1/billnyay/cases/{case_id}/audit").json()


def _line(audit, name):
    return next(i for i in audit["audit_items"] if i["item_name"] == name)


def _give(case_id, line_id, count):
    return client.put(f"/api/v1/billnyay/cases/{case_id}/lines/{line_id}/count", json={"count": count})


# --- the audit rule -----------------------------------------------------------
def test_a_line_that_needs_a_count_asks_for_it_in_the_unit_of_its_rate():
    item = _audit("Doctor Consultation", 1500, VISITS)
    assert item.status == "not_benchmarked"
    assert (item.count.unit, item.count.answer, item.count.most) == ("visit", None, 999)


def test_the_count_the_person_gave_is_used_and_marked_as_theirs():
    item = _audit("Doctor Consultation", 1500, {**VISITS, "line_count": {"count": 3, "unit": "per_visit"}})
    assert item.benchmarked and item.cghs_benchmark == 1050 and item.count.answer == 3
    given = [e for e in item.explanation.evidence if e.label == "Count you gave"]
    assert given[0].value == "3 visits" and given[0].provenance.value == "USER_ENTERED"


def test_a_count_for_another_unit_is_ignored():
    item = _audit("Doctor Consultation", 1500, {**VISITS, "line_count": {"count": 3, "unit": "per_day"}})
    assert item.status == "not_benchmarked" and item.count.answer is None


@pytest.mark.parametrize("saved", ["3", 3, [], {}, {"count": "3", "unit": "per_visit"}, {"count": 0, "unit": "per_visit"}, {"count": True, "unit": "per_visit"}])
def test_a_damaged_saved_count_is_ignored(saved):
    item = _audit("Doctor Consultation", 1500, {**VISITS, "line_count": saved})
    assert item.status == "not_benchmarked" and item.count.answer is None


def test_a_count_printed_on_the_bill_wins_and_nothing_is_asked():
    item = _audit("ICU Charges 2 days", 20000, {"line_count": {"count": 9, "unit": "per_day"}})
    assert item.benchmarked and "2 days" in item.benchmark_basis and item.count is None


def test_a_rate_for_one_service_or_a_line_with_no_row_asks_nothing():
    assert _audit("Laparoscopic Cholecystectomy", 90000).count is None
    assert _audit("Doctor Consultation").count is None, "the row comes first"
    assert _audit("Zzyzx Gadget Fee").count is None


# --- the route ----------------------------------------------------------------
def test_a_count_is_saved_used_by_the_next_audit_and_can_be_removed():
    case_id = _case()
    line = _line(_run(case_id), "ICU Charges")
    assert line["count"] == {"unit": "day", "most": 999, "answer": None}
    res = _give(case_id, line["line_id"], 4)
    assert res.status_code == 200, res.text
    assert _line(res.json(), "ICU Charges")["benchmarked"]
    again = _run(case_id)
    assert _line(again, "ICU Charges")["count"]["answer"] == 4 and again["benchmarked_count"] == 1
    removed = _give(case_id, line["line_id"], None).json()
    assert _line(removed, "ICU Charges")["count"]["answer"] is None and removed["benchmarked_count"] == 0


@pytest.mark.parametrize("count", [0, -2, 1000, 1.5, "3", True])
def test_an_impossible_count_is_refused(count):
    case_id = _case()
    line_id = _line(_run(case_id), "ICU Charges")["line_id"]
    assert _give(case_id, line_id, count).status_code == 422
    assert _line(_run(case_id), "ICU Charges")["count"]["answer"] is None


def test_a_line_that_needs_no_count_cannot_be_given_one():
    case_id = _case()
    assert _give(case_id, _line(_run(case_id), "MRI Brain")["line_id"], 2).status_code == 422


def test_the_row_and_the_count_are_kept_together():
    case_id = _case(b"Doctor Consultation: 9000\nTotal: 9000")
    line_id = _line(_run(case_id), "Doctor Consultation")["line_id"]
    row = f"/api/v1/billnyay/cases/{case_id}/lines/{line_id}/cghs-row"
    assert client.put(row, json={"code": "CN001"}).status_code == 200
    line = _line(_give(case_id, line_id, 3).json(), "Doctor Consultation")
    assert line["choice"] == "CN001" and line["count"]["answer"] == 3 and line["cghs_benchmark"] == 1050


def test_a_line_of_another_case_is_not_found():
    mine, other = _case(), _case()
    assert _give(mine, _line(_run(other), "ICU Charges")["line_id"], 2).status_code == 404
    assert _line(_run(other), "ICU Charges")["count"]["answer"] is None


def test_a_case_without_consent_is_refused():
    assert _give(_case(consent=False), "x", None).status_code == 403


@pytest.mark.parametrize("language,said", [("en", "count given by the patient"), ("hi", "संख्या रोगी ने बताई"), ("mr", "संख्या रुग्णाने सांगितली")])
def test_the_letter_and_the_claim_pack_say_the_count_came_from_the_person(language, said):
    case_id = _case()
    _give(case_id, _line(_run(case_id), "ICU Charges")["line_id"], 4)
    letter = client.post(f"/api/v1/billnyay/cases/{case_id}/appeal?language={language}").json()["appeal_letter"]
    assert "4 days" in letter and said in letter
    pack = client.get(f"/api/v1/kadi/cases/{case_id}/claim-pack")
    text = zipfile.ZipFile(io.BytesIO(pack.content)).read("03_bill_audit.txt").decode()
    assert "count given by the person" in text


def test_the_letter_does_not_say_so_for_a_count_printed_on_the_bill():
    case_id = _case(b"ICU Charges 4 days: 90000\nTotal: 90000")
    letter = client.post(f"/api/v1/billnyay/cases/{case_id}/appeal").json()["appeal_letter"]
    assert "4 days" in letter and "given by the patient" not in letter


@pytest.mark.parametrize("app", ["apps/web/app/components/modules/billnyay", "apps/mobile/src/screens/billnyay"])
def test_both_apps_have_a_question_for_every_unit_the_rates_use(app):
    source = (Path(__file__).resolve().parents[3] / app / "LineCount.tsx").read_text(encoding="utf-8")
    rates = [full_list.entry_for(r.code) for r in full_list.load_rows()] + list(bn.CGHS_RATES.values())
    units = {bn.unit_name(r["billing_unit"]) for r in rates if r.get("billing_unit") not in (None, "per_service")}
    assert units and [u for u in sorted(units) if f"  {u}: msg(" not in source] == []
