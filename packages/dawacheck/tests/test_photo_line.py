"""A bill line to correct and confirm, from the words read on a pack or a prescription (plan item M4, ADR-078)."""

from decimal import Decimal

import pytest

from dawacheck.bill_check import MedicineLineStatus, check_line
from dawacheck.photo_line import line_from_photo


def test_a_strip_fills_the_line_but_not_the_kind_of_release():
    line = line_from_photo("Paracetamol", "650 mg", ["Tablets", "uncoated tablet"], "15 Tablets", "30.75")
    assert line.model_dump(exclude_none=True) == {
        "name": "Paracetamol", "strength": "650 mg", "form": "tablet", "quantity": Decimal(1), "quantity_unit": "pack",
        "pack_size": Decimal(15), "pack_unit": "tablet", "amount_paid": Decimal("30.75")}
    assert check_line(line).missing == ["RELEASE_MISSING"]
    assert check_line(line.model_copy(update={"release": "PLAIN"})).status is not MedicineLineStatus.NOT_COMPARED


@pytest.mark.parametrize("words, form, release", [
    (["Prolonged-release Tablets", "uncoated prolonged release tablet"], "tablet", "PR"), (["hard gelatin capsule"], "capsule", None),
    (["Oral Suspension"], "liquid", None), (["Dry Syrup"], "liquid", None), (["Powder for Injection"], "injection", None), (["Eye Drops"], "eye drops", None),
    (["Cream"], "cream", None), (["Tab"], "tablet", None), (["Tablets", "Capsules"], None, None), (["गोली"], None, None), ([], None, None),
    (["Sustained release tablets", "Extended release tablets"], "tablet", None),
])
def test_the_kind_is_filled_in_only_when_the_words_agree(words, form, release):
    line = line_from_photo("Paracetamol", None, words, None, None)
    assert (line.form, line.release) == (form, release)


@pytest.mark.parametrize("contents, size, unit", [
    ("60 ml", 60, "ml"), ("30 g", 30, "g"), ("30 gm", 30, "g"), ("10 Caps", 10, "capsule"), ("1 Vial", 1, "vial"), ("5 Ampoules", 5, "ampoule"), ("6 Softgels", 6, "capsule"), ("4 Sachets", 4, "sachet"),
])
def test_what_the_pack_holds(contents, size, unit):
    line = line_from_photo("X", None, [], contents, None)
    assert (line.quantity, line.quantity_unit, line.pack_size, line.pack_unit) == (1, "pack", size, unit)


def test_what_was_not_read_stays_empty():
    assert line_from_photo(None, None, [], None, None).model_dump(exclude_none=True) == {"name": ""}
    assert line_from_photo("a" * 500, "1 mg " * 100, [], "99999999 ml", "99999999999").model_dump(exclude_none=True) == {"name": ""}
