"""A case keeps its letter to the hospital and its appeal to the insurer side by side (ADR-055)."""

import hashlib
import io
import json
import zipfile

import pytest

from tests.clinical_helpers import K, client, full_statement
from tests.test_bill_checks_api import CLEAN, _audit, _case

B = "/api/v1/billnyay/cases"
APPEAL, HOSPITAL = "insurer_denial_appeal", "hospital_bill_query"


def _appeal(case_id):
    body = client.post(f"{B}/{case_id}/appeal").json()
    assert body["letter_kind"] == APPEAL
    return body


def _hospital(case_id):
    points = [q["id"] for q in _audit(case_id)["questions"]]
    body = client.post(f"{B}/{case_id}/appeal", json={"include": points}).json()
    assert body["letter_kind"] == HOSPITAL
    return body


def _sha(res):
    assert res.status_code == 200, res.text
    return hashlib.sha256(res.content).hexdigest()


def _pack(case_id):
    z = zipfile.ZipFile(io.BytesIO(client.get(f"{K}/cases/{case_id}/claim-pack").content))
    return z, {f["section"]: f for f in json.loads(z.read("manifest.json"))["files"]}


@pytest.mark.parametrize("order", [(_appeal, _hospital), (_hospital, _appeal)])
def test_writing_one_letter_leaves_the_other(order):
    case_id = _case(CLEAN)
    written = [write(case_id) for write in order]
    for body in written:
        assert _sha(client.get(body["pdf_download_url"])) == body["document_sha256"]
        check = client.get(f"{B}/{case_id}/appeal/verify", params={"letter_kind": body["letter_kind"]}).json()
        assert check["letter_kind"] == body["letter_kind"]
        assert check["sha256_hash"] == body["document_sha256"]
        assert check["signature_valid"] and check["hash_matches_stored_bytes"]


def test_without_a_kind_the_letter_written_last_is_served():
    case_id = _case(CLEAN)
    for write in (_appeal, _hospital, _appeal, _hospital):
        body = write(case_id)
        assert _sha(client.get(f"{B}/{case_id}/appeal/pdf")) == body["document_sha256"]
        assert client.get(f"{B}/{case_id}/appeal/verify").json()["letter_kind"] == body["letter_kind"]


def test_a_letter_that_was_not_written_is_409_also_when_the_other_one_exists():
    case_id = _case(CLEAN)
    _hospital(case_id)
    for path in ("pdf", "verify"):
        assert client.get(f"{B}/{case_id}/appeal/{path}", params={"letter_kind": APPEAL}).status_code == 409
        assert client.get(f"{B}/{case_id}/appeal/{path}", params={"letter_kind": "something"}).status_code == 422


def test_the_two_files_have_different_names():
    case_id = _case(CLEAN)
    names = [client.get(write(case_id)["pdf_download_url"]).headers["content-disposition"] for write in (_appeal, _hospital)]
    assert f"appeal_{case_id}.pdf" in names[0] and f"hospital_letter_{case_id}.pdf" in names[1]


def test_a_doctors_statement_reaches_both_stored_letters():
    case_id = _case(CLEAN)
    urls = [write(case_id)["pdf_download_url"] for write in (_appeal, _hospital)]
    before = [_sha(client.get(url)) for url in urls]
    full_statement(case_id)
    after = [_sha(client.get(url)) for url in urls]
    assert before[0] != after[0] and before[1] != after[1]


def test_the_claim_pack_has_each_letter_under_its_own_name():
    case_id = _case(CLEAN)
    appeal, hospital = _appeal(case_id), _hospital(case_id)
    z, files = _pack(case_id)
    assert files["appeal_draft"]["included"] and files["hospital_letter"]["included"]
    in_appeal, in_hospital = (z.read(files[s]["file"]).decode() for s in ("appeal_draft", "hospital_letter"))
    assert appeal["appeal_letter"].strip() in in_appeal and hospital["appeal_letter"].strip() in in_hospital
    assert "Zzyzx Scan" not in in_appeal and "APPEAL" not in in_hospital
    assert "AI_DRAFTED" not in files["hospital_letter"]["provenance"]


def test_a_letter_to_the_hospital_alone_is_not_called_an_appeal():
    case_id = _case(CLEAN)
    _hospital(case_id)
    z, files = _pack(case_id)
    assert files["appeal_draft"]["included"] is False and files["hospital_letter"]["included"] is True
    assert "Not available for this case" in z.read(files["appeal_draft"]["file"]).decode()


def test_the_case_timeline_names_both_letters():
    case_id = _case(CLEAN)
    _hospital(case_id)
    kinds = lambda: [e["kind"] for e in client.get(f"{K}/cases/{case_id}/timeline").json()["events"]]  # noqa: E731
    assert "hospital_letter" in kinds() and "appeal" not in kinds()
    _appeal(case_id)
    assert "hospital_letter" in kinds() and "appeal" in kinds()
