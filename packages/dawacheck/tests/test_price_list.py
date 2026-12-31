"""The price list of the app: NPPA's orders, row by row (plan item M1).

The prices below were copied by hand from the pages of the orders (PDF), not from the data file.
"""

import re
from datetime import date
from decimal import Decimal

import pytest

from dawacheck.bill_check import MedicineLine, check_line
from dawacheck.checker import benchmark_medicine, explain_refusal, row_for_recorded_generic
from dawacheck.matching import match_medicine
from dawacheck.price_list import BRANDS, price_list
from dawacheck.price_list import in_force_from, latest_order, next_revision
from dawacheck.reference_data import LATEST_ORDER, NEXT_REVISION, PRICES_FROM, REFERENCE_SOURCE, source_line
from dawacheck.reference_table import current_table

PLAIN_TABLET = {"form": "tablet", "release": "PLAIN"}


def _row(name, **facts):
    match = match_medicine(name, **facts)
    assert match.row is not None, (name, match.problem, match.missing)
    return match.row


# --- the whole list ------------------------------------------------------------------------------


def test_every_row_has_its_order_its_number_there_and_a_date():
    table = current_table()
    assert len(table.rows) == 913
    for row in table.rows:
        assert re.fullmatch(r"S\.O\. \d{4}\(E\)", row.entry["so_number"]) and row.entry["serial"] >= 1, row.key
        assert date(2026, 3, 25) <= date.fromisoformat(row.entry["so_date"]) <= date(2026, 11, 2), row.key
        assert row.price > 0, row.key
    assert len({row.key for row in table.rows}) == len(table.rows)


def test_no_serial_number_of_an_order_is_missing():
    data = price_list()
    here = {(r["order"], r["serial"]) for r in data["rows"] + data["hand_read"] + data["special_packs"] + data["replaced"]}
    for order in data["orders"]:
        assert {serial for number, serial in here if number == order["number"]} == set(range(1, order["rows"] + 1)), order["number"]


def test_the_dates_come_from_the_list():
    assert (PRICES_FROM, LATEST_ORDER, NEXT_REVISION) == (date(2026, 4, 1), date(2026, 11, 2), date(2027, 4, 1))
    assert REFERENCE_SOURCE == "NPPA ceiling prices effective 1 April 2026, with later orders up to 2 November 2026"


def _orders(*orders):
    return {"orders": [{"number": f"S.O. {n}(E)", "date": day, "effective_from": start, "rows": rows} for n, (day, start, rows) in enumerate(orders)]}


def test_a_new_list_brings_its_own_dates():
    yearly = ("2027-03-24", "2027-04-01", 770)
    fresh = _orders(yearly, ("2027-03-24", "2027-04-01", 140))
    assert in_force_from(fresh) == date(2027, 4, 1) and latest_order(fresh) is None
    assert source_line(in_force_from(fresh), None) == "NPPA ceiling prices effective 1 April 2027"
    # One later order with a start date of its own must not put off the next revision, and so the warning, by a year.
    changed = _orders(yearly, ("2027-06-10", "2027-06-15", 2))
    assert in_force_from(changed) == date(2027, 4, 1) and latest_order(changed) == date(2027, 6, 10)


def test_the_next_revision_is_the_first_of_april_after_the_start():
    assert next_revision(date(2027, 4, 1)) == date(2028, 4, 1)
    assert next_revision(date(2027, 1, 15)) == date(2027, 4, 1)


def test_the_rows_that_can_be_compared_are_counted():
    """A change here is a change in what the app can answer: look at `unread_rows` before editing the numbers."""
    rows = current_table().rows
    assert sum(r.comparable and not r.pack_condition for r in rows) == 759
    assert sum(r.pack_condition for r in rows) == 31


@pytest.mark.parametrize("name, facts, unit, price, order", [
    ("Paracetamol", {"strength": "650 mg", **PLAIN_TABLET}, "tablet", "2.05", "S.O. 1575(E)"),
    ("Amoxicillin", {"strength": "500 mg", "form": "capsule", "release": "PLAIN"}, "capsule", "7.54", "S.O. 1575(E)"),
    ("Meropenem", {"strength": "500 mg", "form": "injection"}, "vial", "740.38", "S.O. 1575(E)"),  # NPPA's web page says 740.37
    ("Metformin", {"strength": "1000 mg", "form": "tablet", "release": "MR"}, "tablet", "4.15", "S.O. 1575(E)"),
    ("Ondansetron", {"strength": "2 mg/ml", "form": "injection"}, "ml", "6.10", "S.O. 1575(E)"),
    ("Trastuzumab", {"strength": "440 mg/50 ml", "form": "injection"}, "vial", "56039.24", "S.O. 1575(E)"),
    ("Aspirin", {"strength": "350 mg", **PLAIN_TABLET}, "tablet", "0.39", "S.O. 1581(E)"),
    ("Aspirin", {"strength": "300 mg", **PLAIN_TABLET}, "tablet", "0.28", "S.O. 1582(E)"),
    # changed by a later order
    ("Cisplatin", {"strength": "1 mg/ml", "form": "injection"}, "ml", "10.89", "S.O. 3004(E)"),
    ("Carboplatin", {"strength": "10 mg/ml", "form": "injection"}, "ml", "90.74", "S.O. 3004(E)"),
    ("Anti-rabies immunoglobulin", {"strength": "300 IU/ml", "form": "injection"}, "ml", "119.48", "S.O. 3715(E)"),
    ("Benzathine benzylpenicillin", {"strength": "6 lac units", "form": "injection"}, "vial", "13.42", "S.O. 2681(E)"),
])
def test_prices_copied_from_the_orders(name, facts, unit, price, order):
    row = _row(name, **facts)
    assert (row.unit, row.price, row.entry["so_number"]) == (unit, Decimal(price), order)


@pytest.mark.parametrize("old", ["7.26", "60.49", "112.19", "11.97", "2287.59", "1274.68", "1920.79"])
def test_a_price_that_a_later_order_replaced_is_gone(old):
    names = {"cisplatin", "carboplatin", "anti rabies immunoglobulin", "benzathine benzylpenicillin", "oxaliplatin", "anti tetanus immunoglobulin"}
    assert not [r.key for r in current_table().rows if r.ingredients[0] in names and r.price == Decimal(old)]


def test_every_brand_name_finds_its_own_row():
    for brand in BRANDS:
        for alias in brand.aliases:
            result = benchmark_medicine(alias, 1.0)
            assert result is not None and result.active_ingredient.split()[0].lower() == brand.name.split()[0].lower(), alias
            assert result.generic_substitute_available, alias
            assert result.comparison_status == "COMPARED", alias  # a known brand settles the form, an injection too


# --- names ---------------------------------------------------------------------------------------


@pytest.mark.parametrize("name, facts, order_name", [
    ("Amoxycillin", {"strength": "500 mg", "form": "capsule", "release": "PLAIN"}, "Amoxicillin"),
    ("Co-trimoxazole", {"strength": "800 mg + 160 mg", **PLAIN_TABLET}, "Co-trimoxazole"),
    ("Aciclovir", {"strength": "400 mg", **PLAIN_TABLET}, "Acyclovir"),
    ("Lidocaine", {"strength": "2%", "form": "injection"}, "Lignocaine"),
    ("Norepinephrine", {"strength": "2 mg/ml", "form": "injection"}, "Noradrenaline"),
    ("Vitamin C", {"strength": "500 mg", **PLAIN_TABLET}, "Ascorbic acid"),
    ("Vitamin D3", {"strength": "60000 IU", "form": "capsule", "release": "PLAIN"}, "Cholecalciferol"),
    ("Vitamin A", {"strength": "50,000 IU", "form": "capsule", "release": "PLAIN"}, "Vitamin A"),
    ("Mesalamine", {"strength": "400 mg", **PLAIN_TABLET}, "5-aminosalicylic"),
    ("5-Fluorouracil", {"strength": "250 mg/5 ml", "form": "injection"}, "5-Fluorouracil"),
    ("6-Mercaptopurine 50mg", PLAIN_TABLET, "6-Mercaptopurine"),
    ("Dextrose 25%", {"form": "injection"}, "Glucose"),
    ("Mannitol 20% w/v", {"form": "injection"}, "Mannitol"),
    ("Inj. Meropenem 1g", {}, "Meropenem"),
    ("Benzathine benzylpenicillin 12 lakh units", {"form": "injection"}, "Benzathine"),
    ("Montelukast 5 mg", {"form": "tablet", "release": "CHEWABLE"}, "Montelukast"),
])
def test_names_as_people_write_them(name, facts, order_name):
    assert _row(name, **facts).shown.name.startswith(order_name)


@pytest.mark.parametrize("strength", ["30 mg/5 ml", "100 mg/16.7 ml", "300 mg/50 ml", "260 mg/43.4 ml", "250 mg/41.7 ml", "200 mg/33.4 ml", "6 mg/ml"])
def test_the_strengths_that_note_i_puts_under_one_paclitaxel_price(strength):
    assert _row("Paclitaxel", strength=strength, form="injection").price == Decimal("220.61")


@pytest.mark.parametrize("strength", ["40 mg/0.4 ml", "60 mg/0.6 ml", "80 mg/0.8 ml", "20 mg/0.2 ml", "300 mg/3 ml"])
def test_the_strengths_that_note_h_puts_under_one_enoxaparin_price(strength):
    row = _row("Enoxaparin", strength=strength, form="injection")
    assert (row.unit, row.price) == ("ml", Decimal("1146.80"))  # 114.68 for 0.10 ml


@pytest.mark.parametrize("name", ["Insulin 40 IU/ml", "Tenofovir 300 mg", "Hyoscine 20 mg/ml", "Valproate 200 mg"])
def test_part_of_a_listed_name_is_not_called_unknown(name):
    match = match_medicine(name)
    assert (match.row, match.problem) == (None, "NAME_INCOMPLETE") and match.near_rows
    assert "longer name" in explain_refusal(name)


# Real medicines that are not in the list, each close to one that is. None may get a price or a verdict.
LOOK_ALIKES = [
    "Prednisone 5mg", "Esomeprazole 20mg", "Levocetirizine 5mg", "Valacyclovir 500mg", "Clobetasol 0.05% cream",
    "Hydralazine 25mg", "Hydroxyzine 25mg", "Chlorpropamide 250mg", "Clonidine 100mcg", "Cefpodoxime 200mg",
    "Cefazoline 1g", "Celecoxib 200mg", "Torsemide 10mg", "Tolterodine 2mg", "Metoprolol succinate 25mg",
    "Glipizide 5mg", "Rosuvastatin 10mg", "Olmesartan 20mg", "S-amlodipine besylate 5mg", "Nimodipine 30mg", "Nicardipine 10mg", "Vinorelbine 10mg/ml",
    "Epirubicin 50mg", "Idarubicin 5mg", "Mesna 200mg tablet", "Ropivacaine 0.5%", "Levobupivacaine 0.5%", "Sulfadiazine 500mg",
    "Risedronate 35mg", "Quetiapine 25mg", "Dopexamine 10mg", "Ephedrine 30mg/ml", "Epinephrine 1mg/ml", "Desloratadine 5mg", "Oxcarbazepine 300mg",
    "Primidone 250mg", "Pyridostigmine 60mg", "Thioridazine 25mg", "Methyldopa 250mg", "Metolazone 5mg", "Tamsulosin 0.4mg", "Terazosin 1mg",
    "Ticagrelor 90mg", "Prasugrel 10mg", "Penicillin 500mg", "Ampiclox 500mg", "Dexketoprofen 25mg", "Betahistine 16mg", "Fluvoxamine 50mg",
]


@pytest.mark.parametrize("name", LOOK_ALIKES)
def test_a_look_alike_gets_no_verdict(name):
    result = benchmark_medicine(name, 100000.0)
    assert result is None or (result.is_overcharged is None and result.comparison_status == "CANNOT_COMPARE"), result.active_ingredient
    for form in ("tablet", "injection"):
        line = MedicineLine(name=name, form=form, release="PLAIN", quantity=1, quantity_unit="tablet" if form == "tablet" else "vial", amount_paid="99999")
        assert check_line(line).status == "NOT_COMPARED"


# --- ceilings that need care ------------------------------------------------------------------------


@pytest.mark.parametrize("name, facts, problem", [
    ("Aspirin", {"strength": "150 mg", **PLAIN_TABLET}, "SEVERAL_ROWS"),  # 0.72 in S.O. 1575(E), 0.51 in S.O. 1581(E)
    ("D-Penicillamine", {"strength": "250 mg", "form": "capsule", "release": "PLAIN"}, "SEVERAL_ROWS"),
    ("Sodium chloride", {"strength": "0.9%", "form": "injection"}, "ROW_NOT_COMPARABLE"),  # by size, and by glass or not
    ("Dexamethasone", {"strength": "4 mg/ml", "form": "injection"}, "PACK_CONDITION"),
    ("Water for injection", {}, "ROW_NOT_COMPARABLE"),
])
def test_a_ceiling_that_is_not_certain_is_not_used(name, facts, problem):
    match = match_medicine(name, **facts)
    assert match.row is None and match.problem == problem and match.near_rows


@pytest.mark.parametrize("name, plain, special, special_name", [
    ("Amphotericin B 50 mg injection", "232.86", "6807.87", "Amphotericin B liposomal 50 mg injection"),
    ("Insulin glargine 100 IU/ml injection", "208.34", "250.00", "Insulin glargine disposable pen 100 IU/ml injection"),
])
def test_a_medicine_that_also_has_a_dearer_kind_is_asked_about(name, plain, special, special_name):
    asked = match_medicine(name)
    assert (asked.row, asked.problem) == (None, "SEVERAL_KINDS")
    assert {str(r.price) for r in asked.near_rows} >= {plain, special}
    assert match_medicine(f"{name} conventional").row.price == Decimal(plain)
    assert match_medicine(special_name).row.price == Decimal(special)
    assert benchmark_medicine(name, 6000.0) is None and "more than one kind" in explain_refusal(name)


def test_only_our_own_brands_settle_the_form():
    # "Dextrose" is a second name printed in the list, not a brand of one product.
    second_names = [r for r in current_table().rows if r.aliases and "generic_info" not in r.entry and r.comparable and not r.forms <= {"tablet", "capsule"}]
    assert second_names
    for row in second_names:
        result = benchmark_medicine(row.aliases[0], 5.0)
        assert result is None or result.is_overcharged is None, row.key


def test_an_amount_above_the_ceiling_mentions_a_special_pack_with_its_own_ceiling():
    line = {"name": "Meropenem", "strength": "500 mg", "form": "injection", "quantity": 1, "quantity_unit": "vial"}
    above = check_line(MedicineLine(**line, amount_paid="900"))
    assert above.status == "ABOVE" and above.special_pack_order == "S.O. 1589(E)"
    assert check_line(MedicineLine(**line, amount_paid="700")).special_pack_order is None
    other = check_line(MedicineLine(name="Paracetamol", strength="650 mg", form="tablet", release="PLAIN", quantity=1, quantity_unit="tablet", amount_paid="9"))
    assert other.status == "ABOVE" and other.special_pack_order is None
    single = benchmark_medicine("Meropenem 500mg injection", 900.0)
    assert single.is_overcharged is True and "S.O. 1589(E)" in single.assumption_note


def test_the_result_names_the_order_and_the_number_in_it():
    assert benchmark_medicine("Dolo 650", 2.0).notification == "S.O. 1575(E) of 2026-03-25, serial no. 569, effective 2026-04-01"
    line = MedicineLine(name="Cisplatin", strength="1 mg/ml", form="injection", quantity=1, quantity_unit="vial", pack_size=50, pack_unit="ml", amount_paid="600")
    result = check_line(line)
    assert (result.notification, str(result.allowed_with_tax), str(result.above_by)) == ("S.O. 3004(E) of 2026-06-11, serial no. 2", "571.73", "28.27")


def test_a_generic_recorded_on_an_earlier_case_finds_todays_row():
    for label in ("Paracetamol 650mg", "Amoxicillin (500mg) + Clavulanic Acid (125mg)", "Meropenem 1000mg Powder for Injection"):
        assert row_for_recorded_generic(label) is not None, label
    assert row_for_recorded_generic("Paracetamol") is None and row_for_recorded_generic("Imaginarycillin 5mg") is None


def test_a_recorded_generic_with_a_price_for_a_millilitre_is_not_used():
    assert row_for_recorded_generic("Ondansetron 2mg/mL, Injection") is None


# NLEM 2022, page 58 of the file: "Modified Release" stands for controlled, sustained, prolonged and extended release (ADR-079).
@pytest.mark.parametrize("release", ["SR", "ER", "PR", "CR", "MR"])
def test_a_modified_release_row_covers_the_other_words_for_slow_release(release):
    for stated in ({"release": release}, {}):
        name = "Metformin 1000 mg tablet" if stated else f"Metformin {release} 1000 mg tablet"
        match = match_medicine(name, table=current_table(), **stated)
        assert match.row and match.row.releases == {"MR"} and str(match.row.price) == "4.15", (name, match.problem)


@pytest.mark.parametrize("name", [
    "Metformin DR 1000 mg tablet", "Metformin enteric coated 1000 mg tablet",  # the page does not name delayed release
    "Metformin SR 500 mg tablet",       # only a plain row: never the plain price
    "Morphine ER 30 mg tablet", "Morphine MR 30 mg tablet",  # the row says SR, and only "modified" stands for the others
    "Phenytoin SR 300 mg capsule",      # the capsule row says ER
])
def test_no_other_release_word_stands_for_another(name):
    match = match_medicine(name, table=current_table())
    assert match.row is None and match.problem == "FACTS_DIFFER" and "release" in match.differs, (match.problem, match.differs)
