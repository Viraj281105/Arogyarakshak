"""Salt names (ADR-079): which words after a medicine are its salt, and which still mean another product."""

import pytest

from dawacheck.bill_check import MedicineLine, check_line
from dawacheck.checker import benchmark_medicine, explain_refusal
from dawacheck.matching import match_medicine
from dawacheck.medicine_name import read_medicine_name
from dawacheck.reference_table import current_table
from dawacheck.salt_names import SALTS_OF


def find(name, **stated):
    return match_medicine(name, **stated)


def row_facts(match):
    assert match.row is not None, (match.problem, match.missing, match.word)
    return match.row.ingredients, match.row.shown.strength


@pytest.mark.parametrize("name, ingredient, strength", [
    ("Metformin Hydrochloride 500 mg tablet", "metformin", "500mg"),
    ("Tab. METFORMIN HCl 500mg", "metformin", "500mg"),
    ("Cetirizine Dihydrochloride Tablets IP 10 mg", "cetirizine", "10mg"),
    ("Amlodipine Besylate 5 mg tablet", "amlodipine", "5mg"),
    ("Amlodipine (as Besilate) 5 mg tablet", "amlodipine", "5mg"),
    ("Azithromycin Dihydrate 500 mg tablet", "azithromycin", "500mg"),
    ("Azithromycin (Anhydrous) 500 mg tablet", "azithromycin", "500mg"),
    ("Clopidogrel Hydrogen Sulphate 75 mg tablet", "clopidogrel", "75mg"),
    ("Clopidogrel bisulfate 75 mg tablet", "clopidogrel", "75mg"),
    ("Escitalopram Oxalate 10 mg tablet", "escitalopram", "10mg"),
    ("Salbutamol Sulfate 4 mg tablet", "salbutamol", "4 mg"),
    ("Atorvastatin Calcium Trihydrate 10 mg tablet", "atorvastatin", "10mg"),
    ("Levothyroxine Sodium 50 mcg tablet", "levothyroxine", "50mcg"),
    ("Diclofenac Sodium 50 mg tablet", "diclofenac", "50mg"),
    ("Diclofenac Potassium 50 mg tablet", "diclofenac", "50mg"),
    ("Metoprolol Tartrate 50 mg tablet", "metoprolol", "50mg"),
])
def test_a_salt_of_a_listed_medicine_is_that_medicine(name, ingredient, strength):
    assert row_facts(find(name, release="PLAIN")) == ((ingredient,), strength)


def test_the_salt_that_was_read_past_is_kept():
    assert read_medicine_name("Metformin HCl 500 mg").salts == ("hydrochloride",)
    assert read_medicine_name("Ondansetron Hydrochloride Dihydrate 4 mg").salts == ("hydrochloride", "dihydrate")
    assert read_medicine_name("Metformin 500 mg").salts == ()


def test_the_other_spelling_of_a_medicine_takes_its_salt_too():
    match = find("Amoxycillin Trihydrate 500 mg + Clavulanate Potassium 125 mg tablet", release="PLAIN")
    assert match.row is not None and set(match.row.ingredients) == {"amoxicillin", "clavulanic"}
    assert find("Lidocaine Hydrochloride 2% injection").row.ingredients == ("lignocaine",)


@pytest.mark.parametrize("name, word", [
    # A supplement in the same tablet, not a salt.
    ("Cholecalciferol calcium 1000 IU tablet", "calcium"),
    ("Ascorbic acid calcium 500 mg tablet", "calcium"),
    ("Paracetamol potassium 500 mg tablet", "potassium"),
    # An ester or a prodrug: the national list calls these different medicines.
    ("Cefuroxime Axetil 500 mg tablet", "axetil"),
    ("Betamethasone Dipropionate 0.05% cream", "dipropionate"),
    ("Hydrocortisone Acetate 10 mg tablet", "acetate"),
    ("Fluphenazine Decanoate 25 mg/ml injection", "decanoate"),
    ("Clindamycin Phosphate 150 mg/ml injection", "phosphate"),
    # Always a slow-release tablet, and its amount is often the weight of the salt (47.5 mg for 50 mg).
    ("Metoprolol Succinate 50 mg tablet", "succinate"),
    # Not a salt of this medicine that we know.
    ("Metformin Sodium 500 mg tablet", "sodium"),
])
def test_other_words_after_a_medicine_still_stop_the_match(name, word):
    match = find(name, release="PLAIN")
    assert (match.row, match.problem, match.word) == (None, "UNKNOWN_WORD", word)


def test_an_isomer_is_another_medicine():
    assert find("S-Amlodipine Besylate 5 mg tablet", release="PLAIN").row is None
    assert find("Levamlodipine Besylate 5 mg tablet", release="PLAIN").row is None


@pytest.mark.parametrize("name", [
    "Diclofenac + Potassium 50 mg tablet", "Diclofenac, Potassium 50 mg tablet", "Diclofenac and Potassium 50 mg tablet",
    "Atorvastatin + Calcium 10 mg tablet", "Atorvastatin/Calcium 10 mg tablet", "Diclofenac 50 mg Potassium tablet",
])
def test_a_salt_word_that_stands_apart_is_an_ingredient(name):
    assert find(name, release="PLAIN").row is None


@pytest.mark.parametrize("name, ingredients", [
    ("Betamethasone Valerate 0.1% cream", {"betamethasone valerate"}),
    ("Sodium Valproate 200 mg tablet", {"sodium valproate"}),
    ("Tenofovir Disoproxil Fumarate 300 mg tablet", None),
    ("Tenofovir Disproxil Fumarate 300 mg tablet", {"tenofovir disproxil fumarate"}),
    ("Zinc Sulphate 20 mg dispersible tablet", {"zinc sulphate"}),
    ("Potassium Chloride 150 mg/ml injection", {"potassium chloride"}),
    ("Magnesium Sulphate 500 mg/ml injection", {"magnesium sulphate"}),
])
def test_a_medicine_the_list_names_with_its_salt_is_unchanged(name, ingredients):
    match = find(name)
    found = set((match.row or (match.candidates or match.near_rows)[0]).ingredients)
    assert ingredients is None or found == ingredients
    assert match.name.salts == ()


def test_the_weight_of_the_salt_is_not_turned_into_the_weight_of_the_medicine():
    match = find("Amlodipine Besylate 6.94 mg tablet", release="PLAIN")
    assert match.row is None and match.problem == "FACTS_DIFFER" and match.differs == ("strength",)


def test_a_medicine_that_is_not_listed_does_not_show_rows_of_its_salt_word():
    """"Losartan Potassium" must not be answered with potassium chloride."""
    match = find("Losartan Potassium 50 mg tablet")
    assert (match.problem, match.near_rows) == ("NOT_LISTED", ())
    assert find("Potassium 150 mg/ml injection").problem == "NAME_INCOMPLETE"


def test_every_medicine_in_the_table_of_salts_is_in_the_price_list():
    table = current_table()
    known = set(table.ingredients_by_word) | set(table.same_words)
    assert sorted(set(SALTS_OF) - known) == []


def test_no_pair_hides_a_row_that_the_list_names_with_that_salt():
    named = {i for row in current_table().rows for i in row.ingredients}
    assert not {f"{medicine} {salt}" for medicine, salts in SALTS_OF.items() for salt in salts} & named


def test_no_row_of_the_list_was_read_past():
    """The list's own names are read in full: a salt printed there says which product it is."""
    for row in current_table().rows:
        assert read_medicine_name(str(row.entry.get("ingredient") or row.entry["name"])).salts == ()


def test_the_bill_check_says_which_salt_was_read_past():
    line = dict(form="tablet", release="PLAIN", quantity=1, quantity_unit="strip", pack_size=10, pack_unit="tablet", amount_paid=20)
    with_salt = check_line(MedicineLine(name="Metformin Hydrochloride 500 mg", **line))
    without = check_line(MedicineLine(name="Metformin 500 mg", **line))
    assert (with_salt.status, with_salt.allowed_with_tax) == (without.status, without.allowed_with_tax)
    assert (with_salt.salt_in_name, without.salt_in_name) == ("hydrochloride", None)
    differs = check_line(MedicineLine(name="Amlodipine Besylate 6.94 mg", **line))
    assert differs.salt_in_name == "besylate" and differs.status == "NOT_COMPARED"
    unknown = check_line(MedicineLine(name="Metoprolol Succinate 50 mg", **line))
    assert unknown.salt_in_name is None and unknown.unknown_word == "succinate"


def test_the_single_check_says_it_too():
    found = benchmark_medicine("Amlodipine Besylate 5 mg tablet", 3.0)
    assert found is not None and "besylate" in found.assumption_note
    assert "besylate" not in (benchmark_medicine("Amlodipine 5 mg tablet", 3.0).assumption_note or "")
    assert "succinate" in explain_refusal("Metoprolol Succinate 50 mg tablet")


@pytest.mark.parametrize("name", [
    "Amlodipine Besylate IP equivalent to Amlodipine 5 mg tablet", "Amlodipine Besylate (eq. to Amlodipine) 5 mg tablet",
    "Amlodipine Besylate equivalent to 5 mg Amlodipine tablet",
])
def test_the_amount_after_equivalent_to_is_the_medicine(name):
    match = find(name, release="PLAIN")
    assert match.row is not None and match.row.shown.strength == "5mg", (match.problem, match.word)


@pytest.mark.parametrize("name", [
    "Amlodipine Besylate 6.94 mg equivalent to Amlodipine 5 mg tablet",  # two amounts: the person copies the right one
    "Amlodipine Besylate equivalent to Felodipine 5 mg tablet",
    "Metoprolol Succinate equivalent to Metoprolol Tartrate 50 mg tablet",
    "Amlodipine equivalent to 5 mg tablet",
])
def test_other_equivalents_are_not_read_past(name):
    assert find(name, release="PLAIN").row is None


def test_a_misspelled_medicine_with_a_salt_is_still_a_question():
    match = find("Metformine Hydrochloride 500 mg tablet", release="PLAIN")
    assert match.row is None and "SPELLING_UNCONFIRMED" in match.missing and match.suggestion == "metformin"
    # The salt must fit the medicine that was meant.
    assert find("Metformine Potassium 500 mg tablet", release="PLAIN").suggestion is None


def test_a_salt_word_is_never_corrected_into_a_medicine():
    """"Hydrochloride" sounds like "hydrochlorothiazide"."""
    match = find("Telmisartan Hydrochloride 40 mg tablet", release="PLAIN")
    assert (match.suggestion, match.problem, match.word) == (None, "UNKNOWN_WORD", "hydrochloride")


@pytest.mark.parametrize("name, ingredient", [
    ("Anhydrous Azithromycin 500 mg tablet", "azithromycin"),
    ("Azithromycin Dihydrate IP equivalent to Anhydrous Azithromycin 500 mg tablet", "azithromycin"),
    ("Meropenem Trihydrate equivalent to Anhydrous Meropenem 500 mg injection", "meropenem"),
])
def test_anhydrous_may_stand_before_a_medicine_sold_as_a_hydrate(name, ingredient):
    match = find(name, release="PLAIN")
    assert match.row is not None and match.row.ingredients == (ingredient,)
    assert "anhydrous" in match.name.salts or "trihydrate" in match.name.salts or "dihydrate" in match.name.salts


def test_anhydrous_before_another_medicine_still_stops_the_match():
    assert find("Anhydrous Caffeine 20 mg/ml injection").word == "anhydrous"


def test_every_pair_finds_the_row_that_the_plain_name_finds():
    table, checked = current_table(), 0
    for medicine, salts in SALTS_OF.items():
        for row in table.by_ingredients.get(frozenset({table.same_words.get(medicine, medicine)}), []):
            stated = dict(strength=row.shown.strength, form=sorted(row.forms)[0] if row.forms else None, release=sorted(row.releases)[0])
            plain = find(medicine, **stated)
            for salt in salts:
                found = find(f"{medicine} {salt}", **stated)
                assert (found.row, found.problem, found.missing) == (plain.row, plain.problem, plain.missing), (medicine, salt, row.key)
                checked += 1
    assert checked > 300
