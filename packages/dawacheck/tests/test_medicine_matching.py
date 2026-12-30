"""Ingredients, strength, dosage form and release form must all agree (plan item M3).

Every price and row here is INVENTED (invented_table.py).
"""

import time

import pytest

from dawacheck.matching import match_medicine
from dawacheck.medicine_name import read_medicine_name
from dawacheck.reference_table import row_from_record, table_from_records
from invented_table import INVENTED, INVENTED_ROWS


def _match(name, **facts):
    return match_medicine(name, table=INVENTED, **facts)


def _price(name, **facts):
    row = _match(name, **facts).row
    return None if row is None else str(row.price)


TABLET = {"form": "tablet", "release": "PLAIN"}


# --- the same product --------------------------------------------------------------------------


@pytest.mark.parametrize("name, facts, price", [
    ("Paracetamol", {"strength": "500 mg", **TABLET}, "1.00"),
    ("Paracetamol", {"strength": "0.5 g", **TABLET}, "1.00"),
    ("Tab. Paracetamol IP 650mg", TABLET, "2.00"),
    ("Inventol 650", TABLET, "2.00"),
    ("Inventol 650 (Paracetamol)", TABLET, "2.00"),
    ("Paracetamol", {"strength": "120 mg/5 ml", "form": "liquid"}, "0.50"),
    ("Paracetamol syrup 24mg/ml 60 ml", {}, "0.50"),  # the same concentration, written per ml
    ("Ondansetron", {"strength": "4 mg/2 ml", "form": "injection"}, "6.00"),
    ("Inj Meropenem 500mg", {}, "700.00"),
    ("Betamethasone valerate cream 0.1% 20 g", {}, "1.10"),
    ("Atropine eye drops 1%", {}, "4.00"),  # the row says "Drops"
    ("Budesonide", {"strength": "100 mcg", "form": "metered dose inhaler"}, "1.40"),
    ("Metformin SR 500 mg tablet", {}, "2.50"),
    ("Metformin", {"strength": "500mg", "form": "tablet", "release": "SR"}, "2.50"),
    ("Aspirin", {"strength": "150 mg", "form": "tablet", "release": "EC"}, "0.70"),  # one row for four release forms
    ("Levothyroxine", {"strength": "0.05 mg", **TABLET}, "1.20"),
    ("Insulin Glargine injection 100 IU/ml", {}, "200.00"),
])
def test_the_same_product_is_found(name, facts, price):
    assert _price(name, **facts) == price


@pytest.mark.parametrize("name, strength", [
    ("Amoxicillin 500mg + Clavulanic Acid 125mg", None),
    ("Clavulanic Acid 125mg + Amoxicillin 500mg", None),
    ("Amoxicillin + Potassium Clavulanate", "500 mg + 125 mg"),
    ("Clavulanic acid and Amoxicillin", "125mg + 500mg"),
    ("Amoxicillin & Clavulanate 500/125 mg", None),
    ("500mg Amoxicillin with 125mg Clavulanate", None),
    ("Inventoclav 625", None),
    ("Inventoclav 625", "500mg + 125mg"),
    ("Inventoclav", "125 mg + 500 mg"),
])
def test_a_combination_matches_in_any_order(name, strength):
    assert _price(name, strength=strength, **TABLET) == "18.00"


def test_a_volume_after_the_last_ingredient_is_shared():
    assert _price("Amoxicillin 200mg + Clavulanic acid 28.5mg/5ml syrup") == "1.80"
    assert _price("Amoxicillin 200mg + Clavulanic acid 28.5mg/10ml syrup") is None


# --- a different product: no price, and what differs --------------------------------------------


@pytest.mark.parametrize("name, facts, differs", [
    ("Paracetamol", {"strength": "1000 mg", **TABLET}, ("strength",)),
    ("Paracetamol", {"strength": "5 mg", **TABLET}, ("strength",)),
    ("Paracetamol", {"strength": "650 mg", "form": "capsule", "release": "PLAIN"}, ("form",)),
    ("Paracetamol", {"strength": "650 mg", "form": "tablet", "release": "SR"}, ("release",)),
    ("Metformin", {"strength": "500 mg", "form": "tablet", "release": "ER"}, ("strength", "release")),  # SR is not ER; the 1000 mg row covers ER
    ("Metformin", {"strength": "1000 mg", **TABLET}, ("strength", "release")),
    ("Amoxicillin 125mg + Clavulanic acid 500mg", TABLET, ("strength",)),  # swapped
    ("Amoxicillin 250mg + Clavulanic acid 375mg", TABLET, ("strength",)),  # the same total
    ("Budesonide", {"strength": "100 mcg", "form": "dry powder inhaler"}, ("strength", "form")),
    ("Betamethasone valerate", {"strength": "0.5%", "form": "cream"}, ("strength",)),
])
def test_what_differs_is_named_and_the_real_rows_are_listed(name, facts, differs):
    m = _match(name, **facts)
    assert m.row is None and m.problem == "FACTS_DIFFER" and m.differs == differs
    assert m.near_rows


@pytest.mark.parametrize("name", [
    "Amoxicillin 500mg + Cloxacillin 125mg", "Paracetamol 500mg + Metformin 500mg", "Clavulanic acid 125 mg",
    "Inventol 650 + Metformin 500mg", "Inventomet GP 500", "Inventomet-GP 500", "Inventol Plus 650", "Inventol Plus Paracetamol 650", "Inventol+ 650mg", "Paracetamol Plus 500 mg", "Inventol 650+",
    "Paracetamol Forte 500mg", "Paracetamol 500mg कैफीन", "Insulin 100 IU/ml", "Vitamin B12 500 mcg", "Inventol 650 MD5",
])
def test_another_or_an_added_ingredient_is_never_priced(name):
    for form in ("tablet", "injection"):
        assert _match(name, form=form, release="PLAIN").row is None


def test_an_unknown_word_is_named():
    m = _match("Inventomet GP 500", **TABLET)
    assert (m.problem, m.word) == ("UNKNOWN_WORD", "gp")


def test_mg_is_not_compared_with_mg_per_ml():
    m = _match("Ondansetron", strength="4 mg", form="injection")
    assert m.row is None and m.problem == "STRENGTH_KIND_DIFFERS" and m.near_rows
    assert _match("Paracetamol", strength="12%", form="liquid").row is None


# --- a missing fact is asked for ----------------------------------------------------------------


@pytest.mark.parametrize("name, facts, missing", [
    ("Paracetamol", {}, ("STRENGTH_MISSING", "FORM_MISSING", "RELEASE_MISSING")),
    ("Paracetamol 500 mg", {}, ("FORM_MISSING", "RELEASE_MISSING")),
    ("Paracetamol 500 mg tablet", {}, ("RELEASE_MISSING",)),
    ("Paracetamol 500 mg OD", {"form": "tablet"}, ("RELEASE_MISSING",)),
    ("Paracetamol 500", TABLET, ("STRENGTH_UNIT_MISSING",)),
    ("Levothyroxine 50", TABLET, ("STRENGTH_UNIT_MISSING",)),  # 50 mcg: "50 mg" must not be read into it
    ("Amoxicillin + Clavulanic acid 625 mg", TABLET, ("STRENGTH_PARTS_MISSING",)),
    ("Amoxicillin + Clavulanic acid 1000 mg", TABLET, ("STRENGTH_PARTS_MISSING",)),
    ("Proparacaine drops 0.5%", {}, ("FORM_MISSING",)),  # the row is for eye drops
    ("Budesonide inhaler 100 mcg", {}, ("FORM_MISSING",)),
    ("Amoxycillin 500mg", {"form": "capsule", "release": "PLAIN"}, ("SPELLING_UNCONFIRMED",)),
])
def test_a_missing_fact_is_asked_for_not_assumed(name, facts, missing):
    m = _match(name, **facts)
    assert m.row is None and m.problem is None and m.missing == missing


def test_a_misspelling_is_offered_not_used():
    assert _match("Paracetmol 500mg", **TABLET).suggestion == "paracetamol"
    # Prednisone is another medicine, not a misspelt prednisolone.
    assert _match("Prednisone 5 mg", **TABLET).problem == "NOT_LISTED"


@pytest.mark.parametrize("name, facts", [
    ("Inventol 650", {"strength": "500 mg", **TABLET}),
    ("Paracetamol 650mg", {"strength": "500 mg", **TABLET}),
    ("Paracetamol 500mg injection", TABLET),
    ("Metformin SR 500mg", TABLET),
    ("Metformin SR ER 500mg", {"form": "tablet"}),
    ("Paracetamol 500mg 650mg", TABLET),
])
def test_a_name_and_a_field_that_disagree_are_not_settled_by_us(name, facts):
    assert _match(name, **facts).problem == "FACTS_CONFLICT"


def test_a_ceiling_that_depends_on_the_pack_size_is_not_chosen():
    m = _match("Dexamethasone", strength="4 mg/ml", form="injection")
    assert m.row is None and m.problem == "PACK_CONDITION" and len(m.near_rows) == 2
    one = table_from_records([{"name": "Pheniramine", "form": "Injection", "strength": "22.75mg/mL (2ml)", "unit": "1 ML", "price": "1"}])
    assert match_medicine("Pheniramine injection 22.75 mg/ml", table=one).problem == "PACK_CONDITION"


def test_two_rows_for_one_product_are_not_chosen_between():
    table = table_from_records(INVENTED_ROWS + [{**INVENTED_ROWS[0], "price": "9.00"}])
    assert match_medicine("Paracetamol", strength="500 mg", table=table, **TABLET).problem == "SEVERAL_ROWS"


# --- reading the table ----------------------------------------------------------------------------


@pytest.mark.parametrize("record", [
    {"name": "Lignocaine", "form": "Injection", "strength": "5% with 7.5% glucose", "unit": "1 ML", "price": "1"},
    {"name": "Vaccine A + Vaccine B", "form": "", "strength": "As licensed", "unit": "Per 0.1 ML", "price": "1"},
    {"name": "Permethrin", "form": "Lotion", "strength": "5%", "unit": "1 ML/GM", "price": "1"},
    {"name": "Snake venom antiserum", "form": "Injection", "strength": "10 mg/ml", "unit": "1 Vial of 10 ML", "price": "1"},
    {"name": "Paracetamol", "form": "Tablet", "strength": "500 mg", "unit": "1 Tablet", "price": "n/a"},
    {"name": "Paracetamol", "form": "Tablet", "strength": "500 mg", "unit": "1 Tablet", "price": "NaN"},
    {"name": "Paracetamol", "form": "Tablet", "strength": "500 mg", "unit": "1 Tablet", "price": "-1"},
    {"name": "X (A) + Y (B)", "form": "Tablet", "strength": "5 mg (B) + 10 mg (A)", "unit": "1 Tablet", "price": "1"},
])
def test_a_row_that_cannot_be_read_in_full_is_kept_but_never_compared(record):
    table = table_from_records([record])
    assert len(table.unread_rows) == 1


def test_every_invented_row_was_read():
    assert INVENTED.unread_rows == []


def test_a_price_for_a_part_of_a_ml_becomes_a_price_for_one_ml():
    row = row_from_record({"name": "Tuberculin", "form": "Injection", "strength": "5 IU/ml", "unit": "Per 0.1 ML", "price": "2.50"})
    assert (row.unit, str(row.price)) == ("ml", "25.00")


def _thousand_rows():
    syllables = ["ba", "ce", "di", "fo", "gu", "la", "me", "ni", "ro", "tu"]
    names = [a + b + c + "mol" for a in syllables for b in syllables for c in syllables]
    return [{"name": n, "form": "Tablet", "strength": f"{5 + i} mg", "unit": "1 Tablet", "price": "1.00"} for i, n in enumerate(names)]


def test_a_thousand_rows_are_searched_quickly():
    table = table_from_records(_thousand_rows() + INVENTED_ROWS)
    started = time.perf_counter()
    for _ in range(100):
        assert match_medicine("Paracetamol 500mg", table=table, **TABLET).row is not None
        match_medicine("Bacebamoll 5 mg", table=table, **TABLET)
    assert time.perf_counter() - started < 1.0


@pytest.mark.parametrize("junk", ["1", "1,", "5mg+", "500 / ", "x 1 ", "a1", "é", "(", "tab ", "1-0-1 ", "powder for ", "§1 "])
def test_forty_thousand_characters_of_odd_text_are_refused_quickly(junk):
    text = (junk * 40_000)[:40_000]
    started = time.perf_counter()
    assert _match(text).problem == "NAME_UNREADABLE"
    assert _match("Paracetamol", strength=text, **TABLET).row is None
    assert _match((junk * 300)[:300]).row is None
    assert time.perf_counter() - started < 0.5


@pytest.mark.parametrize("text", [
    "Tab Azithral 500 strip of 3 tablets", "Tab Azithral 500 box of 3 tablets", "Tab Azithral 500 x 5 days tablets",
    "Tab Azithral 500 1-0-1 tablets",
])
def test_removing_a_count_never_turns_the_strength_beside_it_into_a_count(text):
    assert read_medicine_name(text).numbers == (500,)
