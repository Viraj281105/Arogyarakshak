"""Ceilings are dated, cited and exact.

Values read on 2026-11-25 from NPPA's "Ceiling Prices" dashboard (nppa.gov.in, Compendium of Prices
2026): S.O. 1575(E) of 25 March 2026, effective 1 April 2026, per unit and excluding taxes.
"""

from datetime import date

import pytest

from dawacheck.checker import benchmark_medicine
from dawacheck.reference_data import NPPA_REFERENCE_DATA, reference_is_outdated

OFFICIAL = {
    "paracetamol 650mg": ("tablet", 2.05), "paracetamol 500mg": ("tablet", 0.93),
    "amoxicillin 500mg": ("capsule", 7.54), "amoxicillin 250mg": ("capsule", 2.50),
    "augmentin 625": ("tablet", 18.74),
    "metformin 500mg": ("tablet", 2.07), "metformin 1000mg": ("tablet", 3.57),
    "meropenem 1g": ("injection", 975.62), "meropenem 500mg": ("injection", 740.37),
    "azithromycin 500mg": ("tablet", 24.14), "azithromycin 250mg": ("tablet", 11.95),
}


def test_the_table_holds_exactly_the_verified_formulations():
    assert {k: (v["unit_form"], v["ceiling_price"]) for k, v in NPPA_REFERENCE_DATA.items()} == OFFICIAL


@pytest.mark.parametrize("key", sorted(OFFICIAL))
def test_every_row_cites_its_notification(key):
    row = NPPA_REFERENCE_DATA[key]
    assert (row["so_number"], row["so_date"], row["effective_from"]) == ("S.O. 1575(E)", "2026-03-25", "2026-04-01")


@pytest.mark.parametrize("name,ceiling", [
    ("Dolo 500", 0.93), ("Paracetamol 500mg", 0.93), ("Amoxicillin 250mg", 2.50),
    ("Azithromycin 250mg", 11.95), ("Metformin 1000mg", 3.57), ("Meropenem 500mg", 740.37),
])
def test_another_strength_uses_its_own_notified_ceiling_not_a_scaled_one(name, ceiling):
    result = benchmark_medicine(name, 1.0)
    assert result is not None and result.nppa_ceiling_price == ceiling and result.dosage_normalized is False


@pytest.mark.parametrize("name", [
    "Paracetamol 325mg", "Dolo 1000", "Azithromycin 100mg", "Metformin 850mg",   # no notified row here
    "Paracetamol",                                                              # several strengths, none stated
    "Metformin 500mg SR", "Glycomet SR 500", "Metformin 500mg XR",              # modified release is another product
    "Pantoprazole 40mg", "Pan 40",                                              # no oral ceiling in the 2026 list
])
def test_a_product_without_its_own_notified_ceiling_is_not_compared(name):
    assert benchmark_medicine(name, 5.0) is None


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
    assert "1 April 2026" in result.data_source and result.reference_outdated in (True, False)
