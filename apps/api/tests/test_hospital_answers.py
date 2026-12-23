"""The person says which city, accreditation and ward apply, and every output uses and names the matching CGHS rates (ADR-044)."""

import io
import re
import zipfile
from pathlib import Path

import pytest

from billnyay import hospital
from kadi.claim_facts import HospitalAccreditation, WardType
from tests.clinical_helpers import K, client

BILL = b"Total Knee Replacement: 250000\nComplete Blood Count: 900\nMRI Hip: 9000\nTotal: 259900"
ROOT = Path(__file__).resolve().parents[3]


def _case(text=BILL):
    case_id = client.post(f"{K}/cases", json={"consent_opt_in": True}).json()["id"]
    client.post(f"{K}/cases/{case_id}/upload", files={"file": ("bill.txt", text)})
    return case_id


def _say(case_id, **answers):
    facts = [{"key": k, "value": v, "source": "typed"} for k, v in answers.items()]
    return client.put(f"{K}/cases/{case_id}/facts", json={"facts": facts})


def _run(case_id):
    return client.post(f"/api/v1/billnyay/cases/{case_id}/audit").json()


def _line(audit, name):
    return next(i for i in audit["audit_items"] if i["item_name"] == name)


def _letter(case_id, language="en"):
    return client.post(f"/api/v1/billnyay/cases/{case_id}/appeal?language={language}").json()["appeal_letter"]


def _pack(case_id):
    pack = client.get(f"/api/v1/kadi/cases/{case_id}/claim-pack")
    return zipfile.ZipFile(io.BytesIO(pack.content)).read("03_bill_audit.txt").decode()


def test_with_no_answers_the_rates_stay_as_they_were_and_are_marked_as_assumed():
    audit = _run(_case())
    assert audit["hospital"] == {"city": None, "tier": "I", "accreditation": None, "ward": None}
    assert _line(audit, "Total Knee Replacement")["cghs_benchmark"] == 152000


def test_the_answers_change_the_rates_and_can_be_taken_back():
    case_id = _case()
    assert _say(case_id, hospital_city="Nashik", hospital_accreditation="NOT_ACCREDITED", ward_type="PRIVATE").status_code == 200
    audit = _run(case_id)
    assert audit["hospital"] == {"city": "Nashik", "tier": "II", "accreditation": "NOT_ACCREDITED", "ward": "PRIVATE"}
    knee, blood = _line(audit, "Total Knee Replacement"), _line(audit, "Complete Blood Count")
    printed = hospital.other_cities()["II"]
    assert knee["cghs_benchmark"] == round(printed["OR089"].non_nabh * 1.05, 2) and "5% for a private ward" in knee["benchmark_basis"]
    assert blood["cghs_benchmark"] == printed["LB012"].non_nabh and "5%" not in blood["benchmark_basis"]
    for key in ("hospital_city", "hospital_accreditation", "ward_type"):
        assert client.delete(f"{K}/cases/{case_id}/facts/{key}").status_code == 204
    assert _line(_run(case_id), "Total Knee Replacement")["cghs_benchmark"] == 152000


def test_rows_to_choose_from_show_the_rate_for_this_hospital():
    case_id = _case()
    before = {r["code"]: r["rate"] for r in _line(_run(case_id), "MRI Hip")["candidates"]}
    _say(case_id, hospital_city="OTHER")
    after = {r["code"]: r["rate"] for r in _line(_run(case_id), "MRI Hip")["candidates"]}
    assert before.keys() == after.keys() and all(after[c] == hospital.other_cities()["III"][c].nabh < before[c] for c in before)


@pytest.mark.parametrize("key, value", [
    ("hospital_city", "Atlantis"), ("hospital_city", "nashik"), ("hospital_accreditation", "GOLD"), ("ward_type", "Private"),
])
def test_an_answer_that_is_not_offered_is_refused(key, value):
    case_id = _case()
    res = _say(case_id, **{key: value})
    assert res.status_code == 422 and value not in res.json()["detail"]
    assert client.get(f"{K}/cases/{case_id}/facts").json()["facts"] == []


def test_the_explanation_names_the_rates_and_who_said_so():
    case_id = _case()
    _say(case_id, hospital_city="Nashik")
    trail = _line(_run(case_id), "Total Knee Replacement")["explanation"]
    rule = trail["rules"][0]
    facts = {f["label"]: f["value"] for f in rule["facts"]}
    assert facts["This rate is for"] == "Tier II city, NABH-accredited hospital, semi-private ward"
    assert rule["source"].endswith("CGHS-2025-10-13-NABH-TIER2")
    given = next(e for e in trail["evidence"] if e["label"] == "Hospital details you gave")
    assert given["provenance"] == "USER_ENTERED" and "Nashik" in given["value"] and "assumed" in given["value"]


@pytest.mark.parametrize("language, city_words, assumed", [
    ("en", "Tier II city (Nashik)", "assumed"), ("hi", "टियर II शहर (Nashik)", "मान लिया गया"), ("mr", "टियर II शहर (Nashik)", "गृहीत धरले"),
])
def test_the_letter_tells_the_hospital_which_rates_were_used(language, city_words, assumed):
    case_id = _case()
    assert assumed in _letter(case_id, language)
    _say(case_id, hospital_city="Nashik", hospital_accreditation="NABH", ward_type="GENERAL")
    letter = _letter(case_id, language)
    assert city_words in letter and assumed not in letter and "NABH-TIER2" in letter


def test_the_claim_pack_says_what_was_used_and_what_was_assumed():
    case_id = _case()
    assert "Tier I city (assumed); NABH-accredited hospital (assumed); semi-private ward (assumed)" in _pack(case_id)
    _say(case_id, hospital_city="OTHER", ward_type="GENERAL")
    text = _pack(case_id)
    assert "Tier III city; NABH-accredited hospital (assumed); general ward" in text and "do not cap" in " ".join(text.split())
    assert "without the 5% reduction" in text


def test_kadi_and_the_rate_rules_know_the_same_answers():
    assert {a.value for a in HospitalAccreditation} == set(hospital.ACCREDITATIONS)
    assert {w.value for w in WardType} == set(hospital.WARDS)


def test_the_apps_offer_exactly_the_cities_the_document_names():
    source = (ROOT / "packages/api-client/src/hospital.ts").read_text(encoding="utf-8")
    for name, tier in (("BIG_CITIES", "I"), ("SECOND_TIER_CITIES", "II")):
        block = re.search(rf"{name}[^=]*= \[(.*?)\]", source, re.S).group(1)
        assert sorted(re.findall(r'"([^"]+)"', block)) == hospital.other_cities()["cities"][tier]
    assert f'"{hospital.OTHER_PLACE}"' in source and f'"{hospital.OTHER_PLACE_TIER_II}"' in source
