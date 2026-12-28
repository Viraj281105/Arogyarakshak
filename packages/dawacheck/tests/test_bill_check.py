"""A whole bill at once (plan item M5). Every price here is INVENTED (invented_table.py)."""

from decimal import Decimal

import pytest
from pydantic import ValidationError

from dawacheck.bill_check import MAX_LINES, MedicineLine, check_bill, line_from_document
from dawacheck.price_basis import allowed_amount, units_billed
from invented_table import INVENTED


def _line(name="Paracetamol", strength="500 mg", form="tablet", release="PLAIN", quantity=10, quantity_unit="tablet", amount_paid="10", **more):
    return MedicineLine(name=name, strength=strength, form=form, release=release, quantity=quantity,
                    quantity_unit=quantity_unit, amount_paid=amount_paid, **more)


def _one(**facts):
    return check_bill([_line(**facts)], INVENTED).lines[0]


# --- one line -------------------------------------------------------------------------------------


def test_a_line_above_the_ceiling_says_by_how_much():
    r = _one(amount_paid="12.00")  # ceiling 1.00 x 10 = 10.00, with 5 percent GST 10.50
    assert r.status == "ABOVE"
    assert (r.ceiling_per_unit, r.units, r.ceiling_for_line, r.allowed_with_tax, r.above_by) == tuple(
        map(Decimal, ("1.00", "10", "10.00", "10.50", "1.50")))
    assert r.ceiling_unit == "tablet" and r.listed_as.strength == "500 mg"


@pytest.mark.parametrize("paid, status, above", [("10.50", "AT_OR_UNDER", "0.00"), ("10.51", "ABOVE", "0.01"), ("0.01", "AT_OR_UNDER", "0.00")])
def test_the_edge_is_the_ceiling_plus_gst(paid, status, above):
    r = _one(amount_paid=paid)
    assert (r.status, r.above_by) == (status, Decimal(above))


@pytest.mark.parametrize("facts, units", [
    ({"quantity": 2, "quantity_unit": "strip", "pack_size": 10, "pack_unit": "tablet"}, "20"),
    ({"quantity": 1, "quantity_unit": "pack", "pack_size": 15, "pack_unit": "tablet"}, "15"),
    ({"strength": "120 mg/5 ml", "form": "liquid", "release": None, "quantity": 2, "quantity_unit": "bottle", "pack_size": 60, "pack_unit": "ml"}, "120"),
    ({"name": "Paracetamol syrup 60 ml", "strength": "120 mg/5 ml", "form": None, "release": None, "quantity": 1, "quantity_unit": "bottle"}, "60"),
    ({"name": "Ondansetron", "strength": "2 mg/ml", "form": "injection", "release": None, "quantity": 3, "quantity_unit": "ampoule", "pack_size": 2, "pack_unit": "ml"}, "6"),
    ({"name": "Meropenem", "strength": "500 mg", "form": "injection", "release": None, "quantity": 3, "quantity_unit": "vial"}, "3"),
    ({"name": "Betamethasone valerate", "strength": "0.1%", "form": "cream", "release": None, "quantity": 1, "quantity_unit": "tube", "pack_size": "15", "pack_unit": "g"}, "15"),
    ({"name": "Budesonide", "strength": "100 mcg", "form": "metered dose inhaler", "release": None, "quantity": 1, "quantity_unit": "inhaler", "pack_size": 200, "pack_unit": "dose"}, "200"),
])
def test_the_quantity_is_converted_to_the_unit_of_the_ceiling(facts, units):
    assert _one(amount_paid="1", **facts).units == Decimal(units)


@pytest.mark.parametrize("facts, code", [
    ({"quantity": None}, "QUANTITY_MISSING"),
    ({"quantity_unit": None}, "QUANTITY_MISSING"),
    ({"quantity_unit": "strip"}, "PACK_SIZE_MISSING"),
    ({"quantity_unit": "strip", "pack_size": 10}, "PACK_SIZE_MISSING"),
    ({"quantity": 0}, "INVALID_QUANTITY"),
    ({"quantity": "2.5"}, "INVALID_QUANTITY"),
    ({"quantity_unit": "strip", "pack_size": "7.5", "pack_unit": "tablet"}, "INVALID_QUANTITY"),
    ({"quantity_unit": "ml"}, "UNIT_NOT_CONVERTIBLE"),
    ({"quantity_unit": "strip", "pack_size": 10, "pack_unit": "capsule"}, "UNIT_NOT_CONVERTIBLE"),
    ({"name": "Ondansetron", "strength": "2 mg/ml", "form": "injection", "quantity_unit": "vial"}, "PACK_SIZE_MISSING"),
    ({"name": "Meropenem", "strength": "500 mg", "form": "injection", "quantity_unit": "ampoule"}, "UNIT_NOT_CONVERTIBLE"),
    ({"name": "Betamethasone valerate", "strength": "0.1%", "form": "cream", "quantity_unit": "tube", "pack_size": 15, "pack_unit": "ml"}, "UNIT_NOT_CONVERTIBLE"),
    ({"name": "Paracetamol 60 ml", "strength": "120 mg/5 ml", "form": "liquid", "quantity_unit": "bottle", "pack_size": 100, "pack_unit": "ml"}, "PACK_SIZE_CONFLICT"),
    ({"amount_paid": None}, "AMOUNT_MISSING"),
    ({"amount_paid": 0}, "AMOUNT_MISSING"),
])
def test_a_quantity_that_does_not_convert_is_not_compared(facts, code):
    r = _one(**({"release": None} if facts.get("form") else {}) | facts)
    assert (r.status, r.reason_code) == ("NOT_COMPARED", code)
    assert r.reason and r.above_by is None and r.ceiling_per_unit is None


def test_a_different_product_lists_what_exists_without_a_price():
    r = _one(strength="1000 mg")
    assert (r.status, r.reason_code, r.differs) == ("NOT_COMPARED", "FACTS_DIFFER", ["strength"])
    assert {"500 mg", "650mg"} <= {row.strength for row in r.official_rows}
    assert "price" not in r.official_rows[0].model_dump() and r.ceiling_per_unit is None


def test_a_missing_form_and_release_are_asked_for():
    r = _one(form=None, release=None)
    assert r.missing == ["FORM_MISSING", "RELEASE_MISSING"] and "SR" in r.reason


# --- the whole bill --------------------------------------------------------------------------------


def test_the_total_is_the_sum_of_the_shown_lines_and_nothing_is_netted():
    bill = check_bill([
        _line(amount_paid="12.00"),                                                    # 1.50 above
        _line(amount_paid="0.50"),                                                     # far under: never deducted
        _line(name="Sodium chloride", strength="0.9%", form="injection", release=None, quantity=1,
              quantity_unit="bottle", pack_size=500, pack_unit="ml", amount_paid="99.80"),  # 99.75 allowed
        _line(name="Unlisted medicine", amount_paid="500"),
    ], INVENTED)
    assert [r.line for r in bill.lines] == [1, 2, 3, 4]
    assert bill.total_above == Decimal("1.55") == sum(r.above_by for r in bill.lines if r.above_by is not None)
    assert (bill.lines_above, bill.lines_at_or_under, bill.lines_not_compared) == (2, 1, 1)


def test_many_small_amounts_add_up_exactly():
    bill = check_bill([_line(amount_paid="10.60") for _ in range(100)], INVENTED)  # 0.10 each; floats would drift
    assert bill.total_above == Decimal("10.00") and str(bill.total_above) == "10.00"


def test_a_bill_where_nothing_was_compared_has_a_zero_total_and_says_so():
    bill = check_bill([_line(name="Unlisted medicine")], INVENTED)
    assert (bill.total_above, bill.lines_not_compared) == (Decimal("0.00"), 1)


def test_the_result_says_what_the_ceiling_is_and_never_calls_a_price_illegal():
    bill = check_bill([_line(amount_paid="99")], INVENTED)
    assert "does not include tax" in bill.tax_note and "5 percent" in bill.tax_note
    text = bill.model_dump_json().lower()
    assert not any(word in text for word in ("illegal", "offence", "violat", "overcharg", "fraud"))


def test_too_many_lines_and_bad_numbers_are_refused():
    with pytest.raises(ValueError):
        check_bill([_line()] * (MAX_LINES + 1), INVENTED)
    for bad in ({"amount_paid": -1}, {"amount_paid": "NaN"}, {"amount_paid": "1.005"}, {"amount_paid": True}, {"quantity": "Infinity"},
                {"amount_paid": "1e30"}, {"name": "x" * 201}, {"form": "pill"}):
        with pytest.raises(ValidationError):
            _line(**bad)


def test_the_current_list_is_used_when_no_table_is_given():
    r = check_bill([_line(name="Dolo 650", strength=None, quantity=15, amount_paid="40")]).lines[0]
    assert r.status == "ABOVE" and r.ceiling_per_unit == Decimal("2.05")
    assert r.notification.startswith("S.O. 1575(E)")


# --- shared arithmetic -----------------------------------------------------------------------------


def test_rounding_never_accuses():
    assert allowed_amount(Decimal("2.05"), Decimal(15)) == Decimal("32.29")  # 32.2875
    assert units_billed(None, "tablet", None, None, "tablet").problem_code == "QUANTITY_MISSING"


# --- lines read from a document --------------------------------------------------------------------


def test_only_what_the_document_states_is_filled_in():
    strip = line_from_document("Pan 40", 45.0, "40mg", {"basis": "PER_STRIP", "units_per_pack": 15.0, "forms": ["tablet"]})
    assert (strip.quantity, strip.quantity_unit, strip.pack_size, strip.pack_unit) == (1, "strip", 15, "tablet")
    assert (strip.amount_paid, strip.form, strip.release) == (Decimal("45.00"), "tablet", None)
    total = line_from_document("Dolo 650", 33.0, None, {"basis": "LINE_TOTAL", "quantity": 10.0, "forms": ["tablet"]})
    assert (total.quantity, total.quantity_unit) == (10, "tablet")
    unknown = line_from_document("Dolo 650", 0.0, "", {"basis": None, "forms": ["tablet", "capsule"]})
    assert (unknown.quantity, unknown.quantity_unit, unknown.form, unknown.amount_paid, unknown.strength) == (None,) * 5
    assert line_from_document("x" * 500, None, None, None).name == "x" * 200
