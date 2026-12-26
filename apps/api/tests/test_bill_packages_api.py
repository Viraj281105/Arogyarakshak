"""An operation and what was billed beside it (ADR-050): from the upload to the audit, the letter and the claim pack."""

import io
import zipfile

import pytest

from app.services import billnyay_audit as bn
from tests.clinical_helpers import K, client

OVER = (
    "Final Inpatient Bill\nAdmission: 03/09/2026 Discharge: 06/09/2026\nAppendicectomy 40,000\nOT Charges 15,000\nAnaesthetist Fee 8,000\n"
    "Titanium Mesh 9,000\nCBC 300\nTotal: 72,300\n"
)
WITHIN = "Final Inpatient Bill\nAppendicectomy 15,000\nOT Charges 5,000\nTotal: 20,000\n"
MEDICAL = "Final Inpatient Bill\nICU charges 2 days 10,000\nNursing Charges 2,000\nCBC 300\nTotal: 12,300\n"
OWN_PACKAGE = "Final Inpatient Bill\nAppendicectomy Package 40,000\nOT Charges 15,000\nTotal: 55,000\n"


def _case(*texts):
    case_id = client.post(f"{K}/cases", json={"consent_opt_in": True}).json()["id"]
    for n, text in enumerate(texts):
        client.post(f"{K}/cases/{case_id}/upload", files={"file": (f"b{n}.txt", text.encode())})
    return case_id


def _audit(case_id):
    return client.post(f"/api/v1/billnyay/cases/{case_id}/audit").json()


def _letter(case_id, language="en"):
    return client.post(f"/api/v1/billnyay/cases/{case_id}/appeal", json={"language": language}).json()["appeal_letter"]


def test_the_operation_is_shown_with_its_lines():
    audit = _audit(_case(OVER))
    (view,) = audit["packages"]
    assert view["operations"][0]["code"] == "AG045"
    assert view["billed"] == 63000 and view["difference"] == view["billed"] - view["reference"] > 0
    assert [g["place"] for g in view["groups"]] == ["included", "may_be_included", "separate"]
    ids = {i["line_id"] for i in audit["audit_items"]}
    assert all(line["line_id"] in ids for g in view["groups"] for line in g["lines"])


def test_the_package_uses_the_rate_of_the_hospital_the_person_described():
    case_id = _case(OVER)
    before = _audit(case_id)["packages"][0]["reference"]
    client.put(f"{K}/cases/{case_id}/facts", json={"facts": [{"key": "hospital_city", "value": "OTHER", "source": "typed"}]})
    after = _audit(case_id)
    assert after["packages"][0]["reference"] < before
    assert after["packages"][0]["reference"] == next(i for i in after["audit_items"] if i["item_name"] == "Appendicectomy")["cghs_benchmark"]


def test_the_view_changes_no_total_and_no_line():
    audit = _audit(_case(OVER))
    assert audit["total_charged"] == 72300
    assert audit["total_benchmark"] == sum(i["cghs_benchmark"] for i in audit["audit_items"] if i["cghs_benchmark"] is not None)


@pytest.mark.parametrize("bill", [MEDICAL, "Bill\nCBC 300\n"])
def test_a_stay_without_an_operation_has_no_package(bill):
    assert _audit(_case(bill))["packages"] == []


def test_the_letter_asks_what_the_price_of_the_operation_includes():
    letter = _letter(_case(OVER))
    asked = next(line for line in letter.splitlines() if "Appendicectomy" in line and "OT Charges" in line)
    assert "₹63,000" in asked and "AG045" in asked and "not a cap" in asked and "Titanium Mesh" not in asked
    assert "CBC" not in asked


def test_the_letter_does_not_ask_when_the_sum_is_within_the_rate_or_the_hospital_called_it_a_package():
    assert "one price" not in _letter(_case(WITHIN))
    letter = _letter(_case(OWN_PACKAGE))
    assert letter.count("OT Charges") == 1 and "billed as a package" in letter


@pytest.mark.parametrize("language", ["hi", "mr"])
def test_the_question_is_there_in_hindi_and_marathi(language):
    letter = _letter(_case(OVER), language)
    assert any("Appendicectomy" in line and "OT Charges" in line and "₹63,000" in line for line in letter.splitlines())


def test_the_claim_pack_lists_the_package():
    case_id = _case(OVER)
    pack = client.get(f"{K}/cases/{case_id}/claim-pack")
    with zipfile.ZipFile(io.BytesIO(pack.content)) as z:
        text = z.read("03_bill_audit.txt").decode()
    part = text[text.index("THE OPERATION AND WHAT WAS BILLED WITH IT") :]
    for expected in ("Appendicectomy", "Anaesthesia charges (Annexure II)", "Titanium Mesh", "ask", "only if the stay was for this operation"):
        assert expected in part, expected


def test_an_audit_stored_before_this_view_still_loads():
    old = bn.audit_billing_lines("c", []).model_dump()
    del old["packages"]
    assert bn.AuditResponse(**old).packages == []
