"""A bill in Hindi or Marathi is checked like the same bill in English, and says how each line was read (ADR-049)."""

import io
import zipfile
from types import SimpleNamespace

import pytest

from app.services.billnyay_audit import AuditResponse, audit_billing_lines
from tests.clinical_helpers import K, client

BILL = """सिटी हॉस्पिटल, पुणे 411001
रुग्णाचे नाव: चाचणी व्यक्ती
दाखल दिनांक: ०३/०९/२०२६
सुट्टी दिनांक: ०६/०९/२०२६
खोली भाडे ६ दिवस ९०००
छातीचा एक्स-रे २ नग ७००
सीबीसी ३००
झकमक तपासणी ४००
एकूण रक्कम: १०,४००
"""


def _items(*names, meta=None):
    return audit_billing_lines("c", [SimpleNamespace(id=str(n), name=name, value="700", meta=meta or {}) for n, name in enumerate(names)]).audit_items


@pytest.mark.parametrize(
    "written, english",
    [
        ("छाती का एक्स-रे", "chest x-ray"), ("छातीचा एक्स-रे", "chest x-ray"), ("सीबीसी", "cbc"), ("ईसीजी", "ecg"), ("पोटाची सोनोग्राफी", "abdomen sonography"),
        ("रक्त शर्करा", "blood sugar"), ("डॉक्टर परामर्श", "doctor consultation"), ("डायलिसिस २ सत्र", "dialysis 2 sessions"), ("खोली भाडे ३ दिवस", "room rent 3 days"),
        ("रक्त जाँच", "blood test"), ("छाती का एक्स-रे 2 नग", "chest x-ray 2 nos"),
    ],
)
def test_a_line_gets_what_its_english_wording_gets(written, english):
    ours, theirs = _items(written, english)
    same = ("cghs_row", "candidates", "cghs_benchmark", "status", "benchmark_basis", "kind", "count", "not_benchmarked_reason")
    assert {k: getattr(ours, k) for k in same} == {k: getattr(theirs, k) for k in same}
    assert (ours.item_name, ours.read_as, theirs.read_as) == (written, english, None)


def test_a_line_with_an_unknown_word_is_never_compared_and_says_why():
    line = _items("झकमक छाती एक्स-रे")[0]
    assert (line.status, line.cghs_row, line.candidates, line.read_as) == ("not_benchmarked", None, [], None)
    assert "Hindi or Marathi" in line.not_benchmarked_reason


def test_two_films_are_not_an_overcharge_for_one():
    line = _items("Chest X-Ray PA view 2 nos")[0]
    assert line.benchmark_basis.endswith("× 2")


def test_the_trail_and_the_claim_pack_say_how_the_line_was_read():
    case_id, audit = _uploaded()
    assert "chest x-ray 2 nos" in str(_line(audit, "छातीचा एक्स-रे २ नग")["explanation"])
    pack = zipfile.ZipFile(io.BytesIO(client.get(f"{K}/cases/{case_id}/claim-pack").content))
    assert any("read in English as: chest x-ray 2 nos" in pack.read(n).decode("utf-8", "ignore") for n in pack.namelist())


def test_an_older_stored_result_still_loads():
    old = audit_billing_lines("c", [SimpleNamespace(id="1", name="CBC", value="500", meta={})]).model_dump()
    old["audit_items"][0].pop("read_as")
    assert AuditResponse(**old).audit_items[0].read_as is None


def _line(audit, name):
    return next(i for i in audit["audit_items"] if i["item_name"] == name)


def _uploaded():
    case_id = client.post(f"{K}/cases", json={"consent_opt_in": True}).json()["id"]
    assert client.post(f"{K}/cases/{case_id}/upload", files={"file": ("bill.txt", BILL.encode())}).status_code == 202
    return case_id, client.post(f"/api/v1/billnyay/cases/{case_id}/audit").json()


def test_a_marathi_bill_from_upload_to_audit():
    _, audit = _uploaded()
    assert {i["item_name"]: i["charged"] for i in audit["audit_items"]} == {
        "खोली भाडे ६ दिवस": 9000.0, "छातीचा एक्स-रे २ नग": 700.0, "सीबीसी": 300.0, "झकमक तपासणी": 400.0,
    }
    assert audit["total_charged"] == 10400.0
    checks = audit["bill_checks"]
    assert [f["kind"] for f in checks["findings"]] == ["more_days_than_stay"]
    assert checks["not_checked"] == []


def test_the_person_can_answer_a_question_about_a_hindi_line():
    case_id = client.post(f"{K}/cases", json={"consent_opt_in": True}).json()["id"]
    client.post(f"{K}/cases/{case_id}/upload", files={"file": ("bill.txt", "डॉक्टर परामर्श 900\nसीबीसी 300".encode())})
    line = _line(client.post(f"/api/v1/billnyay/cases/{case_id}/audit").json(), "डॉक्टर परामर्श")
    code = line["candidates"][0]["code"]
    url = f"/api/v1/billnyay/cases/{case_id}/lines/{line['line_id']}"
    assert client.put(f"{url}/cghs-row", json={"code": code}).status_code == 200
    answered = _line(client.put(f"{url}/count", json={"count": 2}).json(), "डॉक्टर परामर्श")
    assert (answered["choice"], answered["count"]["answer"]) == (code, 2)
