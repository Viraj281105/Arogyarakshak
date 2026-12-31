from dawacheck.checker import benchmark_medicine
from dawacheck.reference_table import current_table


def test_benchmark_medicine_overcharged():
    result = benchmark_medicine(brand_name="paracetamol 650mg", mrp=3.5)
    
    assert result is not None
    assert result.active_ingredient == "Paracetamol 650mg"
    assert result.is_overcharged is True
    assert result.deviation_percentage > 0.0
    assert "Jan Aushadhi" in result.generic_substitute_store_info


def test_benchmark_medicine_not_overcharged():
    result = benchmark_medicine(brand_name="amoxicillin 500mg capsule", mrp=5.0)
    
    assert result is not None
    assert result.is_overcharged is False
    assert result.deviation_percentage == 0.0


def test_benchmark_medicine_not_found():
    result = benchmark_medicine(brand_name="unknown brand XYZ", mrp=100.0)
    assert result is None


def test_benchmark_medicine_exact_match_reports_match_method():
    result = benchmark_medicine(brand_name="paracetamol 650mg", mrp=3.5)
    assert result.match_method == "exact_or_alias"
    assert result.dosage_normalized is False
    assert result.reference_dosage_mg == 650.0
    assert result.queried_dosage_mg == 650.0


def test_benchmark_medicine_fuzzy_phonetic_spelling_variant():
    """OCR/spelling variants of a known ingredient (issue #72: Double Metaphone match)."""
    result = benchmark_medicine(brand_name="Amoxicilin 500mg capsule", mrp=6.0)
    assert result is not None
    assert result.match_method == "fuzzy_phonetic"
    assert result.active_ingredient == "Amoxicillin 500mg"
    assert result.nppa_ceiling_price == 7.54


def test_benchmark_medicine_fuzzy_match_does_not_false_positive():
    """A phonetic match must not be fabricated for an unrelated word."""
    result = benchmark_medicine(brand_name="Completely Unrelated Product", mrp=100.0)
    assert result is None


def test_a_listed_strength_variant_uses_its_own_notified_ceiling():
    """Issue #73, revised: another strength is compared with the ceiling notified for it."""
    result = benchmark_medicine(brand_name="Paracetamol 500mg", mrp=2.0)
    assert result is not None
    assert result.reference_dosage_mg == 500.0 and result.queried_dosage_mg == 500.0
    assert result.nppa_ceiling_price == 0.93 and result.dosage_normalized is False
    assert result.is_overcharged is True


def test_an_unlisted_strength_is_not_scaled():
    assert benchmark_medicine(brand_name="Paracetamol 1000mg", mrp=3.0) is None


def test_benchmark_medicine_dosage_hint_used_when_brand_name_has_no_strength():
    """Kadi-extracted medicine entities carry dosage separately from the brand name."""
    result = benchmark_medicine(brand_name="Paracetamol", mrp=2.0, dosage_hint="500mg")
    assert result is not None
    assert result.queried_dosage_mg == 500.0 and result.nppa_ceiling_price == 0.93


def test_generic_note_states_no_price_or_saving_without_a_source():
    """No list of Jan Aushadhi products is held, so nothing is called available, and no price is quoted (ADR-081)."""
    for name in ("Dolo 650", "Paracetamol 500mg", "Meropenem 1g Injection"):
        result = benchmark_medicine(brand_name=name, mrp=5.0, price_basis="per_unit")
        note = result.generic_substitute_store_info
        assert result.generic_substitute_available is False, name
        assert "₹" not in note and "%" not in note, name
        assert "Jan Aushadhi" in note and result.active_ingredient in note and "does not know" in note, name
