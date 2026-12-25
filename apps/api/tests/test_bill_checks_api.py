"""Bill checks that need no rate: from the upload to the audit, the letter and the claim pack."""

import io
import json
import zipfile

import pytest

from app.services import billnyay_audit as bn
from app.services.ingestion_mentions import build_mentions
from kadi.extraction import ExtractedEntities
from kadi.line_items import parse_line_items
from tests.clinical_helpers import K, client

BILL = (
    "Final Inpatient Bill\nBill No: X-1   Admission: 03/09/2026   Discharge: 06/09/2026\n"
    "Zzyzx Scan 500\nZzyzx Scan 500\nPrivate Cabin 6 days 6000\nZzyzx Package 9000\nAnaesthesia Charges 700\nTotal: 20000\n"
)
CLEAN = "Final Inpatient Bill\nAdmission: 03/09/2026 Discharge: 06/09/2026\nZzyzx Scan 500\nPrivate Cabin 3 days 6000\nTotal: 6500\n"


def _case(*texts):
    case_id = client.post(f"{K}/cases", json={"consent_opt_in": True}).json()["id"]
    for n, text in enumerate(texts):
        client.post(f"{K}/cases/{case_id}/upload", files={"file": (f"b{n}.txt", text.encode())})
    return case_id


def _audit(case_id):
    return client.post(f"/api/v1/billnyay/cases/{case_id}/audit").json()


def _mentions(text, **kwargs):
    return build_mentions(parse_line_items(text), ExtractedEntities(), text, "Document 1", **kwargs)[0]


def _facts(mentions):
    kept = [m.meta["bill"] for m in mentions if "bill" in m.meta]
    assert len(kept) <= 1
    return kept[0] if kept else None


# --- what is kept -------------------------------------------------------------
def test_the_totals_and_the_stay_are_kept_once_and_each_line_knows_its_place():
    mentions = _mentions(BILL)
    facts = _facts(mentions)
    assert facts["totals"] == [20000.0] and (facts["admission"], facts["discharge"]) == ("2026-09-03", "2026-09-06")
    assert facts["complete"] is True
    assert [m.meta["line_number"] for m in mentions if m.entity_type == "billing_item"] == [1, 2, 3, 4, 5]


def test_a_partly_read_or_cut_off_bill_is_marked():
    assert _facts(_mentions(BILL, complete=False))["complete"] is False
    assert _facts(_mentions("".join(f"Zzyzx {i}a: 5\n" for i in range(600))))["complete"] is False


def test_nothing_is_kept_for_an_insurers_letter_or_a_document_without_bill_lines():
    assert _facts(_mentions(BILL, insurer_letter=True)) is None
    assert _facts(_mentions("Discharge summary. The patient is well.")) is None


# --- the audit ----------------------------------------------------------------
def test_the_audit_lists_each_question_with_its_lines():
    audit = _audit(_case(BILL))
    checks = audit["bill_checks"]
    assert [f["kind"] for f in checks["findings"]] == ["total_differs", "repeated_line", "more_days_than_stay", "beside_package"]
    assert checks["findings"][0]["difference"] == 3300 and checks["not_checked"] == []
    ids = {i["line_id"] for i in audit["audit_items"]}
    assert all(line["line_id"] in ids for f in checks["findings"] for line in f["lines"])


def test_a_clean_bill_has_no_question_and_an_empty_case_has_no_checks():
    assert _audit(_case(CLEAN))["bill_checks"] == {"findings": [], "not_checked": []}
    assert _audit(_case())["bill_checks"] == {"findings": [], "not_checked": []}


def test_each_document_is_checked_on_its_own():
    checks = _audit(_case(CLEAN, BILL))["bill_checks"]
    assert {f["document"] for f in checks["findings"]} == {"Document 2 (.txt)"}


def test_the_rate_comparison_does_not_change():
    audit = _audit(_case(BILL))
    assert audit["total_charged"] == 16700 and audit["deviations_count"] == sum(i["is_deviation"] for i in audit["audit_items"])


def test_an_audit_stored_before_these_checks_still_loads():
    old = bn.audit_billing_lines("c", []).model_dump()
    del old["bill_checks"]
    assert bn.AuditResponse(**old).bill_checks.findings == []


# --- the letter and the claim pack --------------------------------------------
def _letter(case_id, language="en"):
    return client.post(f"/api/v1/billnyay/cases/{case_id}/appeal", json={"language": language}).json()


def test_the_letter_asks_the_questions_when_no_line_is_above_the_reference():
    body = _letter(_case(BILL))
    letter = body["appeal_letter"]
    assert body["letter_kind"] == "hospital_bill_query"
    assert "Zzyzx Scan" in letter and "₹16,700" in letter and "₹20,000" in letter and "03/09/2026" in letter
    assert "above CGHS" not in letter
    assert body["scorecard"]["issues"] == []


@pytest.mark.parametrize("language", ["en", "hi", "mr"])
def test_the_letter_has_both_parts_when_both_apply(language):
    body = _letter(_case(BILL.replace("Private Cabin 6 days 6000", "Private Cabin 6 days 6000\nLaparoscopic Appendectomy 900000")), language)
    assert "900,000" in body["appeal_letter"] and "Zzyzx Scan" in body["appeal_letter"]


def test_a_clean_bill_with_nothing_above_the_reference_keeps_the_letter_it_had():
    assert _letter(_case(CLEAN))["letter_kind"] == "insurer_denial_appeal"


def test_a_question_alone_does_not_replace_the_appeal_against_a_claim_rejection():
    denial = "Dear Policyholder,\nWe regret that your insurance claim is rejected.\nDenial Code: DEN-101\nReason: Not medically necessary.\n"
    assert _letter(_case(BILL, denial))["letter_kind"] == "insurer_denial_appeal"


def test_the_claim_pack_lists_the_questions():
    pack = client.get(f"{K}/cases/{_case(BILL)}/claim-pack")
    text = zipfile.ZipFile(io.BytesIO(pack.content)).read("03_bill_audit.txt").decode()
    assert "QUESTIONS TO ASK THE HOSPITAL" in text and "not proof" in text and "Zzyzx Scan" in text


def test_the_claim_pack_says_where_the_money_went():
    pack = client.get(f"{K}/cases/{_case('Room Rent 2 days 3000' + chr(10) + 'CBC 500' + chr(10) + 'Total 3500')}/claim-pack")
    text = zipfile.ZipFile(io.BytesIO(pack.content)).read("03_bill_audit.txt").decode()
    assert "WHERE THE MONEY WENT" in text and "Room, nursing and food" in text and "Tests and scans" in text


def test_the_claim_pack_says_what_was_not_checked():
    pack = client.get(f"{K}/cases/{_case('Bill No: 1' + chr(10) + 'Zzyzx Scan 500' + chr(10) + 'Private Cabin 6 days 6000')}/claim-pack")
    text = zipfile.ZipFile(io.BytesIO(pack.content)).read("03_bill_audit.txt").decode()
    assert "Total not checked" in text and "Days not checked" in text


def test_the_api_description_has_the_checks():
    schema = json.dumps(client.get("/openapi.json").json()["components"]["schemas"]["AuditResponse"])
    assert "bill_checks" in schema
