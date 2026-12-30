"""POST /dawacheck/check-bill and the lines a case offers for it (ADR-067)."""

from decimal import Decimal

from tests.clinical_helpers import client
from tests.test_dawacheck_price_basis_pipeline import _bench, _upload

URL = "/api/v1/dawacheck/check-bill"
DOLO = {"name": "Dolo 650", "form": "tablet", "release": "PLAIN", "quantity": 15, "quantity_unit": "tablet", "amount_paid": "40.00"}


def test_the_total_equals_the_sum_of_the_lines_in_decimal_strings():
    lines = [
        DOLO,
        {**DOLO, "amount_paid": 32.29},
        {"name": "Augmentin 625", "form": "tablet", "release": "PLAIN", "quantity": 1, "quantity_unit": "strip", "pack_size": 10, "pack_unit": "tablet", "amount_paid": "220"},
        {**DOLO, "name": "Glycomet GP 500"},
    ]
    res = client.post(URL, json={"lines": lines})
    assert res.status_code == 200, res.text
    body = res.json()
    assert [r["status"] for r in body["lines"]] == ["ABOVE", "AT_OR_UNDER", "ABOVE", "NOT_COMPARED"]
    assert [r["above_by"] for r in body["lines"]] == ["7.71", "0.00", "23.23", None]
    assert body["total_above"] == "30.94"
    assert Decimal(body["total_above"]) == sum(Decimal(r["above_by"]) for r in body["lines"] if r["above_by"])
    assert body["lines_not_compared"] == 1 and body["lines"][3]["unknown_word"] == "gp"
    assert "does not include tax" in body["tax_note"]


def test_a_salt_in_the_name_is_read_past_and_said():
    """ADR-079: a strip prints "Paracetamol" as itself, but "Metformin Hydrochloride" with its salt."""
    line = {**DOLO, "name": "Metformin Hydrochloride 500 mg"}
    lines = [line, {**line, "name": "Metformin 500 mg"}, {**line, "name": "Metoprolol Succinate 50 mg"}, {**line, "name": "Losartan Potassium 50 mg"}]
    salt, plain, slow, unlisted = client.post(URL, json={"lines": lines}).json()["lines"]
    assert (salt["status"], salt["above_by"], salt["ceiling_per_unit"]) == (plain["status"], plain["above_by"], plain["ceiling_per_unit"])
    assert (salt["salt_in_name"], plain["salt_in_name"]) == ("hydrochloride", None)
    assert (slow["reason_code"], slow["unknown_word"], slow["salt_in_name"]) == ("UNKNOWN_WORD", "succinate", None)
    assert (unlisted["reason_code"], unlisted["official_rows"]) == ("NOT_LISTED", [])
    one = client.post("/api/v1/dawacheck/benchmark", json={"brand_name": "Cetirizine Dihydrochloride 10 mg tablet", "mrp": 1.5}).json()
    assert "hydrochloride" in str(one) and "Cetirizine 10mg" in str(one)


def test_bad_requests_are_refused_without_repeating_the_medicine():
    for lines in ([], [DOLO] * 101, [{**DOLO, "amount_paid": -1}], [{**DOLO, "price": 1}], [{**DOLO, "quantity": True}]):
        assert client.post(URL, json={"lines": lines}).status_code == 422


def test_a_known_medicine_that_is_not_the_listed_product_says_why():
    res = client.post("/api/v1/dawacheck/benchmark", json={"brand_name": "Paracetamol 1000mg tablet", "mrp": 5})
    message = res.json()["detail"]["message"]
    assert res.status_code == 404 and "the strength differs" in message and "Paracetamol 650mg Tablet" in message
    asked = client.post("/api/v1/dawacheck/benchmark", json={"brand_name": "Paracetamol", "mrp": 5}).json()["detail"]["message"]
    assert asked.startswith("The strength is not stated.")


def test_a_case_says_why_a_listed_medicine_was_not_compared(monkeypatch):
    text = "SYNTHETIC PHARMACY BILL\nAmoxicillin 500mg 90.00\nZzbrand 40 25.00"
    rows = _bench(_upload(monkeypatch, text, [
        {"name": "Amoxicillin", "dosage": "500mg", "cost": 90.0}, {"name": "Zzbrand 40", "cost": 25.0},
    ]))
    listed, unknown = rows["Amoxicillin"], rows["Zzbrand 40"]
    assert listed["benchmark"] is None and listed["note"].startswith("The dosage form is not stated")
    assert "Amoxicillin 500mg Capsule" in listed["note"]
    assert unknown["benchmark"] is None and "not in ArogyaRakshak's reference price list" in unknown["note"]


def test_a_case_offers_its_medicines_as_lines_to_confirm(monkeypatch):
    text = "SYNTHETIC PHARMACY BILL\nTab Azithral 500 (Strip of 3) 90.00\nTab Zzbrand 40 Qty: 10 25.00"
    rows = _bench(_upload(monkeypatch, text, [
        {"name": "Azithral 500", "dosage": "500mg twice daily", "cost": 90.0}, {"name": "Zzbrand 40", "cost": 25.0},
    ]))
    line = rows["Azithral 500"]["bill_line"]
    assert (line["strength"], line["form"], line["release"]) == ("500mg", "tablet", None)
    assert (line["quantity"], line["quantity_unit"], line["pack_size"], line["amount_paid"]) == ("1", "strip", "3", "90.00")
    # A medicine that is not in the list is still a line of the bill.
    assert rows["Zzbrand 40"]["bill_line"]["quantity"] == "10"


def test_an_older_wrong_mapping_does_not_bring_back_a_refused_product(monkeypatch):
    import asyncio

    from app.models import DawaCheckGenericMapping
    from tests.conftest import TestingSessionLocal

    async def seed():
        async with TestingSessionLocal() as session:
            session.add(DawaCheckGenericMapping(id="MAP-gp", brand_name="glycomet gp 500", generic_name="Metformin 500mg", ceiling_price=2.07))
            await session.commit()

    asyncio.run(seed())
    rows = _bench(_upload(monkeypatch, "Tab Glycomet GP 500 Qty: 10 90.00", [{"name": "Glycomet GP 500", "cost": 90.0}]))
    assert rows["Glycomet GP 500"]["benchmark"] is None
