"""Ceilings are dated, cited and exact.

Values read on 2026-11-25 from NPPA's "Ceiling Prices" dashboard (nppa.gov.in, Compendium of Prices
2026): S.O. 1575(E) of 25 March 2026, effective 1 April 2026, per unit and excluding taxes.
"""

from datetime import date

import pytest

from dawacheck.checker import benchmark_medicine, explain_refusal
from dawacheck.reference_data import LATEST_ORDER, PRICES_FROM, REFERENCE_SOURCE, reference_is_outdated

OFFICIAL = {
    "paracetamol 650mg": ("tablet", 2.05), "paracetamol 500mg": ("tablet", 0.93),
    "amoxicillin 500mg": ("capsule", 7.54), "amoxicillin 250mg": ("capsule", 2.50),
    "augmentin 625": ("tablet", 18.74),
    "metformin 500mg": ("tablet", 2.07), "metformin 1000mg": ("tablet", 3.57),
    "meropenem 1g": ("injection", 975.62), "meropenem 500mg": ("injection", 740.37),
    "azithromycin 500mg": ("tablet", 24.14), "azithromycin 250mg": ("tablet", 11.95),
}


@pytest.mark.parametrize("name", sorted(OFFICIAL))
def test_the_values_read_from_the_dashboard_are_in_the_list(name):
    form, price = OFFICIAL[name]
    kind = "conventional " if name == "metformin 1000mg" else ""  # the list also has a slow-release 1000 mg
    result = benchmark_medicine(f"{name} {kind}{form}", 1.0)
    # NPPA's dashboard prints one paisa less than its order for meropenem 500 mg; the order counts.
    assert result.nppa_ceiling_price == {740.37: 740.38}.get(price, price)
    assert result.notification.startswith("S.O. 1575(E) of 2026-03-25, serial no. ") and result.notification.endswith("effective 2026-04-01")


@pytest.mark.parametrize("name,ceiling", [
    ("Dolo 500", 0.93), ("Paracetamol 500mg", 0.93), ("Amoxicillin 250mg capsule", 2.50),
    ("Azithromycin 250mg tablet", 11.95), ("Metformin 1000mg conventional tablet", 3.57), ("Meropenem 500mg", 740.38),
])
def test_another_strength_uses_its_own_notified_ceiling_not_a_scaled_one(name, ceiling):
    result = benchmark_medicine(name, 1.0)
    assert result is not None and result.nppa_ceiling_price == ceiling and result.dosage_normalized is False


@pytest.mark.parametrize("name", [
    "Paracetamol 325mg", "Dolo 1000", "Azithromycin 100mg", "Metformin 850mg",   # no notified row here
    "Paracetamol",                                                              # several strengths, none stated
    "Metformin 500mg SR", "Glycomet SR 500", "Metformin 500mg XR",              # modified release is another product
    "Pan 40",                                              # no oral ceiling in the 2026 list
])
def test_a_product_without_its_own_notified_ceiling_is_not_compared(name):
    assert benchmark_medicine(name, 5.0) is None


@pytest.mark.parametrize("name", ["Pantoprazole 40mg", "Meropenem 500mg", "Ceftriaxone 1g"])
def test_the_ceiling_of_an_injection_is_not_used_when_no_form_is_stated(name):
    # The list has pantoprazole 40 mg as an injection only. The price may be of a tablet.
    result = benchmark_medicine(name, 5.0)
    assert (result.comparison_status.value, result.comparison_reason_code, result.is_overcharged) == ("CANNOT_COMPARE", "FORM_MISSING", None)


@pytest.mark.parametrize("name", ["Amoxicillin 500mg", "Azithromycin 500mg", "Metformin 1000mg"])
def test_a_strength_listed_in_several_forms_is_asked_about(name):
    assert benchmark_medicine(name, 5.0) is None
    assert "In the list:" in explain_refusal(name)


def test_a_refusal_asks_for_what_tells_the_rows_apart_and_shows_each_once():
    assert "SR, ER" in explain_refusal("Metformin 1000mg") and "dosage form" not in explain_refusal("Metformin 1000mg")
    assert "dosage form is not stated" in explain_refusal("Amoxicillin 500mg")
    assert explain_refusal("Sodium chloride 0.9% injection").count("Sodium Chloride 0.9%") == 1


def test_the_form_printed_on_the_document_s_line_settles_it():
    facts = {"basis": "PER_UNIT", "forms": ["capsule"]}
    assert benchmark_medicine("Amoxicillin 500mg", 7.0, price_facts=facts).nppa_ceiling_price == 7.54


def test_gst_allowed_on_top_of_the_ceiling_is_not_called_overcharging():
    # 2.05 before tax; with 5 percent GST a tablet may be sold at up to 2.15.
    assert benchmark_medicine("Dolo 650", 2.15).is_overcharged is False
    over = benchmark_medicine("Dolo 650", 2.40)
    assert over.is_overcharged is True
    assert over.nppa_ceiling_price == 2.05 and over.max_price_with_gst == 2.15
    assert over.deviation_percentage == pytest.approx((2.40 - 2.15) / 2.15 * 100, abs=0.01)


def test_ceilings_are_flagged_outdated_from_the_next_april_revision():
    assert reference_is_outdated(date(2027, 3, 31)) is False
    assert reference_is_outdated(date(2027, 4, 1)) is True


def test_the_result_says_which_prices_it_used():
    result = benchmark_medicine("Dolo 650", 2.0)
    assert result.data_source.startswith(REFERENCE_SOURCE) and result.prices_from == PRICES_FROM and result.latest_order == LATEST_ORDER
