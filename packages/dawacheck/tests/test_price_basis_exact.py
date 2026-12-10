"""Exact-output tests for dawacheck.price_basis.

Mutation testing (mutmut, 2026-12-06 and 2026-12-10) left about 150 changes to this module
undetected: the older tests checked that a comparison was refused or made, but rarely which
reason, which source, which evidence, or where a boundary lies. These tests pin those details,
because the patient reads them: a wrong reason or a wrong unit is a wrong answer.
"""

import pytest

from dawacheck.price_basis import (
    UNIT_NOUN,
    BilledPrice,
    ComparisonStatus,
    PriceBasis,
    annotate_medicine_price_facts,
    basis_label,
    compare_with_ceiling,
    detect_forms,
    document_price_statement,
    parse_quantity_text,
    price_facts_for_medicine,
    resolve_billed_price,
)

# --- enum values are part of the stored and served contract -------------------------------


def test_enum_values_are_stable_strings():
    assert [b.value for b in PriceBasis] == ["PER_UNIT", "PER_STRIP", "PER_PACK", "LINE_TOTAL", "UNKNOWN"]
    assert [s.value for s in ComparisonStatus] == ["COMPARED", "CANNOT_COMPARE"]


# --- dosage forms ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "text, forms",
    [
        ("Dolo 650 tab", {"tablet"}),
        ("Omez 20 Cap", {"capsule"}),
        ("Pantop 40 capsules", {"capsule"}),
        ("Ceftriaxone 1g Inj", {"injection"}),
        ("NS 500 ml IV", {"injection", "liquid"}),
        ("Amoxyclav susp", {"liquid"}),
        ("Benadryl syrup", {"liquid"}),
        ("Tablets and capsules", {"tablet", "capsule"}),
        ("captain", set()),
        ("", set()),
    ],
)
def test_detect_forms(text, forms):
    assert detect_forms(text) == frozenset(forms)


def test_form_at_the_very_start_or_end_is_found():
    assert detect_forms("tab") == {"tablet"}
    assert detect_forms("x caps") == {"capsule"}


def test_unit_nouns():
    assert UNIT_NOUN == {"tablet": "tablet", "capsule": "capsule", "injection": "vial", "liquid": "bottle"}


# --- parse_quantity_text --------------------------------------------------------------------


def test_nothing_stated():
    f = parse_quantity_text("Paracetamol 500")
    assert (f.basis, f.units_per_pack, f.quantity, f.evidence, f.conflict, f.source) == (None, None, None, None, None, "none")
    assert parse_quantity_text("").source == "none"


@pytest.mark.parametrize(
    "text, basis, size, evidence",
    [
        ("Dolo 650 strip of 10", PriceBasis.PER_STRIP, 10, "strip of 10"),
        ("Dolo 650 10 tablets per strip", PriceBasis.PER_STRIP, 10, "10 tablets per strip"),
        ("Crocin box of 30", PriceBasis.PER_PACK, 30, "box of 30"),
        ("Crocin 30 tablets in a pack", PriceBasis.PER_PACK, 30, "30 tablets in a pack"),
        ("Dolo 650 (15s)", PriceBasis.PER_PACK, 15, "15s"),
        ("Dolo 650 15's", PriceBasis.PER_PACK, 15, "15's"),
        ("Pan 40 1x10", PriceBasis.PER_PACK, 10, "1x10"),
        ("Pan 40 10 x 10", PriceBasis.PER_PACK, 100, "10 x 10"),
    ],
)
def test_pack_statements(text, basis, size, evidence):
    f = parse_quantity_text(text)
    assert (f.basis, f.units_per_pack, f.evidence, f.conflict, f.source) == (basis, size, evidence, None, "line")
    assert f.quantity is None


def test_a_dosing_schedule_is_not_a_pack():
    f = parse_quantity_text("Augmentin 625 1-0-1 x 5 days")
    assert f.basis is None and f.units_per_pack is None


def test_strip_or_pack_word_without_a_size():
    strip = parse_quantity_text("Dolo 650 per strip")
    assert (strip.basis, strip.units_per_pack) == (PriceBasis.PER_STRIP, None)
    bottle = parse_quantity_text("Benadryl bottle")
    assert (bottle.basis, bottle.units_per_pack) == (PriceBasis.PER_PACK, None)


@pytest.mark.parametrize(
    "text, qty, evidence",
    [
        ("Dolo 650 Qty: 3", 3, "qty: 3"),
        ("Dolo 650 3 nos", 3, "3 nos"),
        ("Dolo 650 x 3 tabs", 3, "x 3 tabs"),
        ("Dolo 650 3 tablets", 3, "3 tablets"),
    ],
)
def test_quantity_statements(text, qty, evidence):
    f = parse_quantity_text(text)
    assert (f.basis, f.quantity, f.units_per_pack, f.evidence, f.conflict) == (PriceBasis.LINE_TOTAL, qty, None, evidence, None)


def test_per_unit_statement():
    f = parse_quantity_text("Rate per tablet")
    assert (f.basis, f.evidence, f.conflict) == (PriceBasis.PER_UNIT, "per tablet", None)


def test_evidence_lists_each_distinct_statement_once_joined_by_semicolons():
    f = parse_quantity_text("strip of 10 (10 tablets per strip)")
    assert f.evidence == "strip of 10; 10 tablets per strip"
    assert (f.basis, f.units_per_pack) == (PriceBasis.PER_STRIP, 10)


def test_a_count_inside_a_pack_statement_is_not_a_quantity():
    f = parse_quantity_text("strip of 10 tablets")
    assert (f.basis, f.units_per_pack, f.quantity, f.conflict) == (PriceBasis.PER_STRIP, 10, None, None)


def test_a_later_separate_count_is_still_read_after_an_overlapping_one():
    # "10 tablets" sits inside the strip statement and is skipped; "3 tablets" must still be read.
    f = parse_quantity_text("strip of 10 tablets, 3 tablets")
    assert f.conflict and "quantity and a pack size" in f.conflict


@pytest.mark.parametrize(
    "text, message",
    [
        ("strip of 10 box of 20", "The text states more than one pack size."),
        ("qty 2 3 nos", "The text states more than one quantity."),
        ("per tablet strip of 10", "The text states both a per-unit price and a pack size."),
        ("per tablet strip", "The text states both a per-unit price and a pack size."),
        ("each, in a box", "The text states both a per-unit price and a pack size."),
        (
            "qty 2 strip of 10",
            "The text states both a quantity and a pack size; it is not clear whether the quantity counts units or packs.",
        ),
        (
            "qty 2 strip",
            "The text states both a quantity and a pack size; it is not clear whether the quantity counts units or packs.",
        ),
        (
            "qty 2 box",
            "The text states both a quantity and a pack size; it is not clear whether the quantity counts units or packs.",
        ),
    ],
)
def test_conflicts_are_named_exactly(text, message):
    f = parse_quantity_text(text)
    assert f.conflict == message
    assert f.basis is None


def test_two_mentions_of_the_same_quantity_are_not_a_conflict():
    f = parse_quantity_text("qty 3 (3 nos)")
    assert (f.basis, f.quantity, f.conflict) == (PriceBasis.LINE_TOTAL, 3, None)


# --- document-wide statement ----------------------------------------------------------------


@pytest.mark.parametrize(
    "heading, basis, forms",
    [
        ("Rate per tablet/capsule (Rs)", PriceBasis.PER_UNIT, ["capsule", "tablet"]),
        ("MRP per strip", PriceBasis.PER_STRIP, []),
        ("Price per pack", PriceBasis.PER_PACK, []),
        ("Amount per vial", PriceBasis.PER_UNIT, ["injection"]),
    ],
)
def test_document_statement(heading, basis, forms):
    f = document_price_statement(f"PHARMACY BILL\n{heading}\nDolo 650  2.10")
    assert (f.basis, f.forms, f.evidence, f.source) == (basis, forms, heading, "document")


def test_document_statement_evidence_is_capped_at_80_characters():
    line = "Rate per tablet " + "x" * 100
    assert document_price_statement(line).evidence == line[:80]


def test_document_statement_absent_or_ambiguous():
    assert document_price_statement("") is None
    assert document_price_statement("no headings here") is None
    assert document_price_statement("Rate per tablet\nRate per strip") is None
    assert document_price_statement("Rate per tablet\nPrice per tab").basis == PriceBasis.PER_UNIT


# --- facts stored with an extracted medicine --------------------------------------------------


def test_line_statement_wins_over_the_document():
    doc = document_price_statement("Rate per tablet")
    facts = price_facts_for_medicine("Dolo 650 strip of 15", doc)
    assert (facts["basis"], facts["units_per_pack"], facts["source"]) == ("PER_STRIP", 15, "line")


def test_document_statement_fills_in_the_form_only_when_the_line_names_none():
    doc = document_price_statement("Rate per tablet/capsule")
    assert price_facts_for_medicine("Omez 20 cap", doc)["forms"] == ["capsule"]
    unnamed = price_facts_for_medicine("Omez 20", doc)
    assert unnamed["forms"] == ["capsule", "tablet"]
    assert (unnamed["basis"], unnamed["source"]) == ("PER_UNIT", "document")


def test_without_any_statement_the_line_facts_are_stored():
    facts = price_facts_for_medicine("Omez 20", None)
    assert (facts["basis"], facts["source"]) == (None, "none")


def test_annotate_reads_the_source_line_then_the_name_and_drops_the_raw_line():
    meds = [
        {"name": "Dolo 650", "source_line": "Dolo 650 strip of 15 33.00"},
        {"name": "Crocin box of 20"},
        {"name": None},
    ]
    annotate_medicine_price_facts(meds, "")
    assert "source_line" not in meds[0]
    assert meds[0]["price_facts"]["units_per_pack"] == 15
    assert meds[1]["price_facts"]["units_per_pack"] == 20
    assert meds[2]["price_facts"]["source"] == "none"


# --- resolve_billed_price -------------------------------------------------------------------


@pytest.mark.parametrize("amount", [None, "", "abc", 0, -5])
def test_invalid_amount(amount):
    b = resolve_billed_price(amount, declared_basis="PER_UNIT")
    assert (b.problem_code, b.problem, b.basis, b.basis_source) == (
        "INVALID_AMOUNT", "No valid billed amount was recorded for this medicine.", PriceBasis.UNKNOWN, "NONE",
    )


def test_an_amount_of_one_rupee_is_valid():
    assert resolve_billed_price(1, declared_basis="PER_UNIT").problem is None


def test_declared_per_unit():
    b = resolve_billed_price("2.10", declared_basis="per_unit", name_text="Dolo 650 tab")
    assert (b.amount, b.basis, b.basis_source, b.forms, b.problem) == (2.10, PriceBasis.PER_UNIT, "DECLARED", ["tablet"], None)


def test_declared_basis_with_a_conflicting_name():
    b = resolve_billed_price(10, declared_basis="PER_STRIP", units_per_pack=10, name_text="strip of 10 box of 20")
    assert (b.problem_code, b.problem, b.basis, b.basis_source) == (
        "CONFLICTING_QUANTITY", "The text states more than one pack size.", PriceBasis.PER_STRIP, "DECLARED",
    )
    assert b.evidence == "strip of 10; box of 20"


def test_declared_per_unit_contradicted_by_the_name():
    b = resolve_billed_price(31.5, declared_basis="PER_UNIT", name_text="Dolo 650 (15s)")
    assert (b.problem_code, b.basis_source, b.evidence) == ("BASIS_CONTRADICTS_NAME", "DECLARED", "15s")
    assert b.problem == (
        "You entered a price per tablet/unit, but the name mentions a quantity or pack ('15s'). "
        "Check whether the amount is for one unit or for the whole strip/pack."
    )


def test_declared_per_unit_with_a_per_unit_name_is_fine():
    assert resolve_billed_price(2, declared_basis="PER_UNIT", name_text="Dolo each").problem is None


@pytest.mark.parametrize("basis", ["PER_STRIP", "PER_PACK"])
def test_declared_pack_size(basis):
    ok = resolve_billed_price(31.5, declared_basis=basis, units_per_pack="15", name_text="Dolo 650 tab")
    assert (ok.basis, ok.basis_source, ok.units_per_pack, ok.problem) == (PriceBasis(basis), "DECLARED", 15, None)
    one = resolve_billed_price(5, declared_basis=basis, units_per_pack=1)
    assert one.problem is None and one.units_per_pack == 1
    from_name = resolve_billed_price(31.5, declared_basis=basis, name_text="Dolo 650 15's")
    assert (from_name.units_per_pack, from_name.evidence) == (15, "15's")
    missing = resolve_billed_price(31.5, declared_basis=basis)
    assert (missing.problem_code, missing.basis, missing.basis_source) == ("PACK_SIZE_MISSING", PriceBasis(basis), "DECLARED")
    assert missing.problem == "The number of units in the strip/pack was not stated, so the price per unit cannot be worked out."
    for bad in (0, -1, 1.5, "x"):
        b = resolve_billed_price(31.5, declared_basis=basis, units_per_pack=bad)
        assert (b.problem_code, b.basis_source) == ("INVALID_QUANTITY", "DECLARED"), bad
        assert b.problem == "The number of units in the strip/pack must be a whole number above zero."


def test_declared_line_total():
    ok = resolve_billed_price(63, declared_basis="LINE_TOTAL", quantity=30)
    assert (ok.basis, ok.basis_source, ok.quantity, ok.problem) == (PriceBasis.LINE_TOTAL, "DECLARED", 30, None)
    one = resolve_billed_price(2, declared_basis="LINE_TOTAL", quantity=1)
    assert one.problem is None and one.quantity == 1
    from_name = resolve_billed_price(63, declared_basis="LINE_TOTAL", name_text="Dolo 30 nos")
    assert from_name.quantity == 30
    missing = resolve_billed_price(63, declared_basis="LINE_TOTAL")
    assert (missing.problem_code, missing.basis_source) == ("QUANTITY_MISSING", "DECLARED")
    assert missing.problem == "The number of units billed was not stated, so the price per unit cannot be worked out."
    for bad in (0, -2, 2.5):
        b = resolve_billed_price(63, declared_basis="LINE_TOTAL", quantity=bad)
        assert (b.problem_code, b.basis_source) == ("INVALID_QUANTITY", "DECLARED"), bad
        assert b.problem == "The number of units billed must be a whole number above zero."


def test_an_unknown_declared_basis_falls_through_to_the_document():
    b = resolve_billed_price(2, declared_basis="nonsense", name_text="Dolo per tablet")
    assert (b.basis, b.basis_source) == (PriceBasis.PER_UNIT, "DOCUMENT_LINE")


def test_without_a_declaration_or_statement_it_refuses_unless_the_api_default_is_allowed():
    b = resolve_billed_price(2)
    assert (b.problem_code, b.basis, b.basis_source) == ("BASIS_UNKNOWN", PriceBasis.UNKNOWN, "NONE")
    assert b.problem == (
        "The document does not say whether this amount is for one tablet, a strip, a pack or several units, "
        "so it cannot be compared with a per-unit ceiling price."
    )
    d = resolve_billed_price(2, allow_api_default=True, name_text="Dolo tab")
    assert (d.basis, d.basis_source, d.forms, d.problem) == (PriceBasis.PER_UNIT, "API_DEFAULT", ["tablet"], None)


def test_name_conflict_without_declaration():
    b = resolve_billed_price(2, name_text="qty 2 3 nos")
    assert (b.problem_code, b.basis_source, b.evidence) == ("CONFLICTING_QUANTITY", "DOCUMENT_LINE", "qty 2; 3 nos")
    assert b.problem == "The text states more than one quantity."


def test_document_facts_conflict_and_source():
    facts = {"conflict": "The text states more than one pack size.", "source": "document", "evidence": "e"}
    b = resolve_billed_price(2, facts=facts)
    assert (b.problem_code, b.basis_source, b.evidence) == ("CONFLICTING_QUANTITY", "DOCUMENT_HEADER", "e")
    odd = resolve_billed_price(2, facts={"conflict": "c", "source": "elsewhere"})
    assert odd.basis_source == "NONE"


def test_document_facts_are_used_when_the_name_states_nothing():
    b = resolve_billed_price(33, name_text="Dolo 650", facts={"basis": "PER_STRIP", "units_per_pack": 15, "source": "line", "evidence": "strip of 15", "forms": ["tablet"]})
    assert (b.basis, b.basis_source, b.units_per_pack, b.evidence, b.forms) == (PriceBasis.PER_STRIP, "DOCUMENT_LINE", 15, "strip of 15", ["tablet"])
    header = resolve_billed_price(2, facts={"basis": "PER_UNIT", "source": "document"})
    assert header.basis_source == "DOCUMENT_HEADER"
    unlabelled = resolve_billed_price(2, facts={"basis": "PER_UNIT", "source": "other"})
    assert unlabelled.basis_source == "DOCUMENT_LINE"
    declared_fact = resolve_billed_price(2, facts={"basis": "PER_UNIT", "source": "declared"})
    assert declared_fact.basis_source == "DECLARED"


def test_the_name_wins_over_document_facts():
    b = resolve_billed_price(33, name_text="Dolo strip of 15", facts={"basis": "PER_UNIT", "source": "document"})
    assert (b.basis, b.units_per_pack, b.basis_source) == (PriceBasis.PER_STRIP, 15, "DOCUMENT_LINE")


def test_document_pack_without_size_zero_size_and_bad_quantity():
    missing = resolve_billed_price(33, facts={"basis": "PER_PACK", "source": "line", "evidence": "box"})
    assert (missing.problem_code, missing.basis, missing.basis_source, missing.evidence) == ("PACK_SIZE_MISSING", PriceBasis.PER_PACK, "DOCUMENT_LINE", "box")
    assert missing.problem == "The document prices this medicine per strip/pack but does not say how many units the strip/pack holds."
    zero = resolve_billed_price(33, facts={"basis": "PER_STRIP", "units_per_pack": 0, "source": "line"})
    assert (zero.problem_code, zero.problem) == ("INVALID_QUANTITY", "The stated pack size is zero.")
    one = resolve_billed_price(33, facts={"basis": "PER_STRIP", "units_per_pack": 1, "source": "line"})
    assert one.problem is None
    for q in (None, 0, 2.5):
        b = resolve_billed_price(33, facts={"basis": "LINE_TOTAL", "quantity": q, "source": "line"})
        assert (b.problem_code, b.problem) == ("INVALID_QUANTITY", "The stated quantity is not a whole number above zero."), q
    ok = resolve_billed_price(33, facts={"basis": "LINE_TOTAL", "quantity": 1, "source": "line"})
    assert ok.problem is None and ok.quantity == 1


def test_empty_document_facts_are_ignored():
    assert resolve_billed_price(2, facts={}).problem_code == "BASIS_UNKNOWN"


# --- labels and comparison ------------------------------------------------------------------


def _billed(basis, **kw):
    return BilledPrice(amount=kw.pop("amount", 30.0), basis=basis, basis_source="DECLARED", **kw)


def test_basis_labels():
    assert basis_label(_billed(PriceBasis.PER_UNIT), "tablet") == "per tablet"
    assert basis_label(_billed(PriceBasis.PER_STRIP, units_per_pack=15), "tablet") == "per strip of 15"
    assert basis_label(_billed(PriceBasis.PER_STRIP), "tablet") == "per strip (size not stated)"
    assert basis_label(_billed(PriceBasis.PER_PACK, units_per_pack=2.5), "tablet") == "per pack of 2.5"
    assert basis_label(_billed(PriceBasis.PER_PACK), "tablet") == "per pack (size not stated)"
    assert basis_label(_billed(PriceBasis.LINE_TOTAL, quantity=30), "capsule") == "total for 30 capsules"
    assert basis_label(_billed(PriceBasis.LINE_TOTAL), "capsule") == "line total (quantity not stated)"
    assert basis_label(_billed(PriceBasis.UNKNOWN), "tablet") == "basis not stated"


@pytest.mark.parametrize("form, unit", [("tablet", "tablet"), ("capsule", "capsule"), ("injection", "vial"), ("liquid", "bottle"), (None, "unit"), ("powder", "unit")])
def test_unit_label_follows_the_reference_form(form, unit):
    c = compare_with_ceiling(_billed(PriceBasis.PER_UNIT, amount=1.0), 2.0, form)
    assert c.unit_label == unit
    assert c.price_basis_label == f"per {unit}"


def test_comparison_carries_the_billed_facts():
    b = BilledPrice(amount=33.0, basis=PriceBasis.PER_STRIP, basis_source="DOCUMENT_LINE", units_per_pack=15, evidence="strip of 15")
    c = compare_with_ceiling(b, 2.3456, "tablet")
    assert (c.billed_amount, c.price_basis, c.basis_source, c.basis_evidence) == (33.0, PriceBasis.PER_STRIP, "DOCUMENT_LINE", "strip of 15")
    assert c.ceiling_unit_price == 2.35
    assert c.billed_unit_price == 2.2
    assert (c.status, c.is_overcharged, c.deviation_percentage, c.reason_code, c.reason) == (ComparisonStatus.COMPARED, False, 0.0, None, None)


def test_unit_price_is_rounded_to_paise():
    c = compare_with_ceiling(_billed(PriceBasis.PER_STRIP, amount=10.0, units_per_pack=3), 100.0, "tablet")
    assert c.billed_unit_price == 3.33


def test_a_problem_is_passed_through():
    b = resolve_billed_price(31.5, declared_basis="PER_STRIP")
    c = compare_with_ceiling(b, 2.0, "tablet")
    assert (c.status, c.reason_code, c.reason) == (ComparisonStatus.CANNOT_COMPARE, "PACK_SIZE_MISSING", b.problem)
    assert c.billed_unit_price is None and c.is_overcharged is None


def test_dosage_form_mismatch_is_explained_exactly():
    b = _billed(PriceBasis.PER_UNIT, forms=["capsule", "liquid"])
    c = compare_with_ceiling(b, 2.0, "tablet")
    assert (c.status, c.reason_code) == (ComparisonStatus.CANNOT_COMPARE, "DOSAGE_FORM_MISMATCH")
    assert c.reason == (
        "The bill describes a capsule / a liquid (syrup/suspension) but the reference ceiling is for a tablet; "
        "different dosage forms have different ceiling prices."
    )
    inj = compare_with_ceiling(_billed(PriceBasis.PER_UNIT, forms=["injection"]), 2.0, "tablet").reason
    assert inj.startswith("The bill describes an injection but")
    unknown_ref = compare_with_ceiling(_billed(PriceBasis.PER_UNIT, forms=["tablet"]), 2.0, "patch").reason
    assert "ceiling is for patch;" in unknown_ref


def test_matching_or_unstated_forms_are_compared():
    assert compare_with_ceiling(_billed(PriceBasis.PER_UNIT, forms=["tablet", "capsule"]), 2.0, "tablet").status == ComparisonStatus.COMPARED
    assert compare_with_ceiling(_billed(PriceBasis.PER_UNIT, forms=["capsule"]), 2.0, None).status == ComparisonStatus.COMPARED


@pytest.mark.parametrize(
    "billed",
    [
        BilledPrice(amount=30.0, basis=PriceBasis.PER_STRIP, basis_source="X"),
        BilledPrice(amount=30.0, basis=PriceBasis.PER_PACK, basis_source="X", units_per_pack=0),
        BilledPrice(amount=30.0, basis=PriceBasis.LINE_TOTAL, basis_source="X"),
        BilledPrice(amount=30.0, basis=PriceBasis.UNKNOWN, basis_source="X"),
    ],
)
def test_no_divisor_means_no_comparison(billed):
    c = compare_with_ceiling(billed, 2.0, "tablet")
    assert (c.status, c.reason_code) == (ComparisonStatus.CANNOT_COMPARE, "BASIS_UNKNOWN")
    assert c.reason == "The price per unit cannot be worked out from the information available."


def test_line_total_divides_by_the_quantity():
    c = compare_with_ceiling(_billed(PriceBasis.LINE_TOTAL, amount=63.0, quantity=30), 2.05, "tablet")
    assert c.billed_unit_price == 2.1 and c.is_overcharged is False


def test_over_the_ceiling_plus_gst_with_a_ceiling_below_one_rupee():
    # ceiling 0.50 -> allowed 0.53 with 5% GST; 1.06 is 100% above it.
    c = compare_with_ceiling(_billed(PriceBasis.PER_UNIT, amount=1.06), 0.5, "tablet")
    assert (c.is_overcharged, c.deviation_percentage) == (True, 100.0)


def test_exactly_at_ceiling_plus_gst_is_not_above():
    c = compare_with_ceiling(_billed(PriceBasis.PER_UNIT, amount=2.10), 2.0, "tablet")
    assert (c.is_overcharged, c.deviation_percentage) == (False, 0.0)


# --- second mutation pass (28 survivors): the ones a test can tell apart ---------------------


def test_model_defaults_are_none_not_empty():
    from dawacheck.price_basis import PriceComparison, QuantityFacts

    q = QuantityFacts()
    assert (q.basis, q.units_per_pack, q.quantity, q.forms, q.evidence, q.conflict, q.source) == (None, None, None, [], None, None, "none")
    b = BilledPrice(amount=1.0, basis=PriceBasis.PER_UNIT, basis_source="X")
    assert (b.units_per_pack, b.quantity, b.forms, b.evidence, b.problem, b.problem_code) == (None, None, [], None, None, None)
    c = PriceComparison(status=ComparisonStatus.COMPARED, billed_amount=1, price_basis=PriceBasis.PER_UNIT, basis_source="X", price_basis_label="l", ceiling_unit_price=1, unit_label="u")
    assert (c.basis_evidence, c.reason_code, c.reason) == (None, None, None)


def test_stored_facts_are_plain_json_strings_not_enums():
    doc = document_price_statement("Rate per tablet")
    for facts in (price_facts_for_medicine("Dolo strip of 15", None), price_facts_for_medicine("Dolo", doc), price_facts_for_medicine("Dolo", None)):
        assert facts["basis"] is None or type(facts["basis"]) is str


def test_an_empty_pack_size_field_falls_back_to_the_name():
    b = resolve_billed_price(31.5, declared_basis="PER_STRIP", units_per_pack="", name_text="Dolo 650 15's")
    assert (b.problem, b.units_per_pack) == (None, 15)
    t = resolve_billed_price(63, declared_basis="LINE_TOTAL", quantity="", name_text="Dolo 30 nos")
    assert (t.problem, t.quantity) == (None, 30)


def test_the_ceiling_is_rounded_to_paise_before_gst():
    # 2.3456 -> 2.35 -> 2.47 with GST, so 2.47 is not above it (2.346 would give 2.46).
    c = compare_with_ceiling(_billed(PriceBasis.PER_UNIT, amount=2.47), 2.3456, "tablet")
    assert c.is_overcharged is False


def test_a_zero_ceiling_reports_no_percentage_instead_of_dividing_by_zero():
    c = compare_with_ceiling(_billed(PriceBasis.PER_UNIT, amount=1.0), 0.0, "tablet")
    assert (c.is_overcharged, c.deviation_percentage) == (True, 0.0)
