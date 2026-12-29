"""Combination products map to a combination entry or are refused; phonetic matches apply the
dosage rule (Wave 2 / F)."""

import pytest

from dawacheck.checker import benchmark_medicine, explain_refusal


@pytest.mark.parametrize("name", [
    "Paracetamol + Ibuprofen",
    "Pantoprazole + Domperidone",
    "Paracetamol 650mg + Ibuprofen 400mg",       # contains a listed single-ingredient key verbatim
    "Pantoprazole 40mg & Domperidone 10mg",
    "Metformin 500mg / Glimepiride 1mg",
    "Paracetamol and Ibuprofen",
])
def test_combination_without_a_combination_entry_is_refused(name):
    assert benchmark_medicine(name, 5.0) is None


def test_amoxicillin_clavulanate_maps_to_the_combination_entry_not_plain_amoxicillin():
    r = benchmark_medicine("Amoxicillin Clavulanate 625", 25.0)
    assert r is not None
    assert r.active_ingredient == "Amoxicillin 500mg + Clavulanic acid 125mg"
    assert r.nppa_ceiling_price == 18.74


def test_amoxicillin_plus_clavulanate_maps_to_the_combination_entry():
    r = benchmark_medicine("Amoxicillin + Clavulanate 625", 25.0)
    assert r is not None
    assert r.active_ingredient.startswith("Amoxicillin 500mg + Clavulanic")


def test_combination_never_maps_to_a_single_ingredient_ceiling():
    for name in ("Amoxicillin + Ibuprofen", "Azithromycin + Cefixime", "Pantoprazole + Domperidone"):
        r = benchmark_medicine(name, 5.0)
        assert r is None, name


def test_extra_unrelated_drug_word_blocks_a_phonetic_match():
    # 'Paracetmol' alone is a spelling variant and still maps; with a second drug it must not.
    assert benchmark_medicine("Paracetmol 650mg", 2.0) is not None
    assert benchmark_medicine("Paracetmol Ibuprofen", 2.0) is None


def test_single_drug_formats_still_map():
    assert benchmark_medicine("Crocin 650mg tablet", 2.0).active_ingredient == "Paracetamol 650mg"
    assert benchmark_medicine("Inj Meropenem 1g", 800.0).active_ingredient.startswith("Meropenem")
    assert benchmark_medicine("Metformin 500mg", 2.0) is not None


def test_a_bare_strength_selects_that_strengths_own_ceiling():
    r = benchmark_medicine("Dolo 500", 2.0)
    assert r is not None and r.queried_dosage_mg in (None, 500.0)
    assert r.nppa_ceiling_price == 0.93 and r.dosage_normalized is False


def test_a_name_with_the_listed_strength_uses_that_row():
    r = benchmark_medicine("Dolo650", 2.0)
    assert r is not None and r.dosage_normalized is False
    assert r.nppa_ceiling_price == 2.05


# --- combination strengths are never scaled from one component ------------------------
def test_component_strengths_that_sum_to_the_reference_are_not_scaled():
    r = benchmark_medicine("Amoxicillin 500mg + Clavulanate 125mg", 19.5)
    assert r is not None
    assert r.nppa_ceiling_price == 18.74 and r.dosage_normalized is False
    assert r.is_overcharged is False  # 19.50 <= 18.74 plus GST (19.68)


@pytest.mark.parametrize("name", [
    "Amoxicillin + Clavulanate 375",          # bare strength that is not the reference combination
    "Amoxicillin 250mg + Clavulanate 125mg",  # components do not add up to 625
    "Augmentin 375mg",
])
def test_other_combination_strengths_are_refused_not_scaled_linearly(name):
    assert benchmark_medicine(name, 10.0) is None


def test_reference_combination_strength_forms_still_map():
    assert benchmark_medicine("Amoxicillin + Clavulanate 625", 20.0).nppa_ceiling_price == 18.74
    assert benchmark_medicine("Augmentin 625 Duo", 20.0).match_method == "exact_or_alias"


def test_a_combination_named_by_its_ingredients_is_not_called_a_spelling_match():
    assert benchmark_medicine("Amoxicillin Clavulanate 625", 25.0).match_method == "exact_or_alias"
    assert benchmark_medicine("Amoxicilin Clavulanate 625", 25.0).match_method == "fuzzy_phonetic"


def test_a_combination_without_a_strength_is_not_compared_and_the_strength_is_asked_for():
    assert benchmark_medicine("Amoxicillin and Clavulanate", 25.0) is None
    assert "strength is not stated" in explain_refusal("Amoxicillin and Clavulanate")


# --- combinations written without a marker ---------------------------------------------
@pytest.mark.parametrize("name", [
    "Amoxicillin 500mg Clavulanate", "Paracetamol 650mg Ibuprofen", "Paracetamol 650mg Plus Caffeine",
    "Paracetamol Plus Caffeine",
])
def test_unmarked_or_plus_combinations_are_refused(name):
    assert benchmark_medicine(name, 5.0) is None


# --- pack sizes and codes are not strengths -------------------------------------------
@pytest.mark.parametrize("name", ["Dolo 650 x 15", "Dolo 650 10's", "Paracetamol 650 strip of 10"])
def test_a_pack_size_does_not_change_the_stated_strength(name):
    r = benchmark_medicine(name, 5.0)
    assert r is not None and r.nppa_ceiling_price == 2.05


@pytest.mark.parametrize("name", [
    "Dolo 15s", "Dolo strip of 10", "Dolo 500 650", "Dolo 5", "Dolo 1000",
    "Paracetmol 10 tablets", "Paracetmol qty 30", "Paracetmol 15 strips", "Paracetmol 10 caps", "Paracetmol b12",
])
def test_an_unstated_or_unlisted_strength_is_not_compared(name):
    # Paracetamol has two notified strengths; neither may be assumed and neither is scaled.
    assert benchmark_medicine(name, 5.0) is None


# --- false refusals / intended refusals, pinned ----------------------------------------
@pytest.mark.parametrize("name", [
    "Metformin 500mg with meals", "Paracetamol 650mg tablet with food", "Amoxicillin and Clavulanate 625",
])
def test_dosing_instruction_words_do_not_make_a_single_drug_a_combination(name):
    assert benchmark_medicine(name, 5.0) is not None


@pytest.mark.parametrize("name", [
    # INTENDED refusals: an extra word the entry does not account for (a brand qualifier, an
    # unknown release form, a second pack word) is treated as "a different product" and refused;
    # 'cannot compare' is the safe direction. Documented in docs/evaluation/matcher-fixes.md.
    "Crocin Advance 500mg / 10 tablets",
    "Crocin Advance 500",
    "Metformin Prolonged Release 500mg",
])
def test_intentional_refusals_of_possibly_single_drug_lines(name):
    assert benchmark_medicine(name, 5.0) is None
