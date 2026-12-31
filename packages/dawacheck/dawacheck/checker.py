"""
DawaCheck — Medicine Pricing Intelligence.

Benchmarks MRP against NPPA ceiling prices and suggests generic alternatives.
"""

import logging
from datetime import date
from typing import Any, Mapping, NamedTuple, Optional, Tuple
from pydantic import BaseModel, Field

from dawacheck.price_basis import (
    UNIT_NOUN,
    ComparisonStatus,
    PriceBasis,
    PriceComparison,
    compare_with_ceiling,
    resolve_billed_price,
)
from dawacheck import matching
from dawacheck.awareness_stats import record_benchmark_outcome
from dawacheck.matching import MedicineMatch, match_medicine
from dawacheck.medicine_name import read_medicine_name, strengths_only
from dawacheck.medicine_words import SOLID_ORAL
from dawacheck.reasons import SALT_NOTE, SINGLE_ROW_NOTE, SPECIAL_PACK_NOTE, explain_match
from dawacheck.reference_data import (
    LATEST_ORDER,
    PRICES_FROM,
    REFERENCE_SOURCE,
    max_price_with_gst,
    reference_is_outdated,
)
from dawacheck.reference_table import ReferenceRow, ReferenceTable, current_table

logger = logging.getLogger("DawaCheck.Checker")
logger.setLevel(logging.INFO)


class MedicineBenchmark(BaseModel):
    brand_name: str
    active_ingredient: str
    mrp: float = Field(
        ...,
        description="The amount as billed/entered, on the basis in `price_basis` (not necessarily "
        "per unit). The per-unit figure compared with the ceiling is `billed_unit_price`.",
    )
    nppa_ceiling_price: float = Field(..., description="Notified ceiling per `unit_label` (one tablet/capsule/vial), before GST.")
    max_price_with_gst: float = Field(0.0, description="The ceiling plus the highest GST that may apply; only a price above this is flagged.")
    reference_outdated: bool = Field(False, description="True from the next 1 April revision onwards.")
    prices_from: date = Field(PRICES_FROM, description="The day the price list came into force.")
    latest_order: Optional[date] = Field(LATEST_ORDER, description="The newest later order that is in the list, if any.")
    notification: Optional[str] = Field(None, description="The gazette notification that set this ceiling.")
    # None when the comparison could not be made (`comparison_status` = CANNOT_COMPARE):
    # an unknown answer is never reported as "within ceiling".
    is_overcharged: Optional[bool]
    deviation_percentage: Optional[float]
    generic_substitute_available: bool = Field(
        False, description="Always false: no list of Jan Aushadhi products is held, so none is called available (ADR-081). Kept for installed apps."
    )
    generic_substitute_store_info: str = Field(..., description="Where to ask for a cheaper generic. States no price and no stock.")
    data_source: str = Field(
        REFERENCE_SOURCE,
        description="Provenance of the ceiling price. The list holds NPPA's general orders, "
        "so absence from it does not mean a medicine is uncontrolled.",
    )
    reference_entry_count: int = Field(
        0, description="Number of ceilings in the list used for this lookup."
    )
    match_method: str = Field(
        "exact_or_alias",
        description=(
            "How the name was resolved to a reference row: 'exact_or_alias' (the ingredients or a "
            "listed brand), 'fuzzy_phonetic' (a spelling variant: lowest confidence, shown to the "
            "person as a suggestion) or 'learned_mapping' (a brand resolved on an earlier case)."

        ),
    )
    dosage_normalized: bool = Field(
        False,
        description="Always false: a ceiling is never scaled from another strength. Kept for older clients.",
    )
    reference_dosage_mg: Optional[float] = Field(
        None, description="Strength (mg) of the matched reference entry."
    )
    queried_dosage_mg: Optional[float] = Field(
        None, description="Strength (mg) parsed from the query brand name/dosage hint, if any."
    )
    # --- Price basis (see dawacheck.price_basis) ---
    comparison_status: ComparisonStatus = ComparisonStatus.COMPARED
    price_basis: PriceBasis = PriceBasis.PER_UNIT
    price_basis_label: str = "per unit"
    basis_source: str = Field(
        "API_DEFAULT",
        description="Where the basis came from: DECLARED (entered by the person), DOCUMENT_LINE, "
        "DOCUMENT_HEADER (e.g. a 'Rate per tablet' column), API_DEFAULT (legacy manual-API "
        "contract: MRP per unit), NONE.",
    )
    basis_evidence: Optional[str] = Field(None, description="The short text the basis was read from.")
    billed_unit_price: Optional[float] = Field(None, description="Billed price per unit, when it could be worked out.")
    unit_label: str = "unit"
    comparison_reason_code: Optional[str] = None
    comparison_note: Optional[str] = Field(None, description="Why no comparison was made, in plain language.")
    assumption_note: Optional[str] = Field(
        None, description="What the person did not state and the comparison took from the only row that fits."
    )


def _price_fields(comparison: PriceComparison) -> dict:
    return dict(
        mrp=comparison.billed_amount,
        is_overcharged=comparison.is_overcharged,
        deviation_percentage=comparison.deviation_percentage,
        comparison_status=comparison.status,
        price_basis=comparison.price_basis,
        price_basis_label=comparison.price_basis_label,
        basis_source=comparison.basis_source,
        basis_evidence=comparison.basis_evidence,
        billed_unit_price=comparison.billed_unit_price,
        unit_label=comparison.unit_label,
        comparison_reason_code=comparison.reason_code,
        comparison_note=comparison.reason,
    )


def notification_text(entry: Mapping[str, Any]) -> Optional[str]:
    if not entry.get("so_number"):
        return None
    text = f"{entry['so_number']} of {entry.get('so_date')}"
    if entry.get("serial"):
        text += f", serial no. {entry['serial']}"
    return f"{text}, effective {entry['effective_from']}" if entry.get("effective_from") else text


def special_pack_order(row: ReferenceRow, table: ReferenceTable) -> Optional[str]:
    """The order that sets a ceiling of its own for a pack with special features of this medicine."""
    return table.special_pack_orders.get(frozenset(row.ingredients)) if "injection" in row.forms else None


def data_source() -> str:
    if reference_is_outdated():
        return f"{REFERENCE_SOURCE}; a newer revision is due, so confirm the price on Pharma Sahi Daam"
    return REFERENCE_SOURCE


# What a single check may take from the list when exactly one row fits, and always says it did.
# The bill check (bill_check.py) takes none of these and asks instead.
_MAY_ASSUME = frozenset(SINGLE_ROW_NOTE)


class _SingleRow(NamedTuple):
    row: ReferenceRow
    assumed: Tuple[str, ...] = ()
    problem_code: Optional[str] = None
    problem: Optional[str] = None


def where_to_ask(label: str) -> str:
    """The way to a cheaper generic. Their price and shop lists may not be copied without permission (ADR-081)."""
    return (
        f"Jan Aushadhi shops sell generic medicines: ask for {label}, or look it up in the official app Jan Aushadhi Sugam. "
        "DawaCheck does not know their prices or stock."
    )


def _row_for_single_check(match: MedicineMatch) -> Optional[_SingleRow]:
    if match.row is not None:
        return _SingleRow(match.row)
    if len(match.candidates) != 1 or not match.candidates[0].comparable or match.candidates[0].pack_condition:
        return None
    row = match.candidates[0]
    if match.problem:
        # The right strength in another form: the row is shown, and the price is not compared with it.
        same_but_form = match.problem == matching.FACTS_DIFFER and match.differs == ("form",)
        return _SingleRow(row, problem_code="DOSAGE_FORM_MISMATCH", problem=explain_match(match)) if same_but_form else None
    asked = [code for code in match.missing if code not in _MAY_ASSUME]
    our_brand = match.by_brand and "our_brand" in row.entry  # it stands for this one product, so its form is known
    if matching.FORM in match.missing and not row.forms <= SOLID_ORAL and not our_brand:
        asked.append(matching.FORM)  # an injection's ceiling says nothing about a tablet that the list does not have
    if match.name.once_daily and matching.RELEASE in match.missing:
        asked.append(matching.RELEASE)  # "OD" may be the dose or a slow-release product
    if asked:
        only_these = match._replace(missing=tuple(dict.fromkeys(asked)))
        return _SingleRow(row, problem_code=asked[0], problem=explain_match(only_these))
    return _SingleRow(row, assumed=match.missing)


def _strength_from_hint(brand_name: str, dosage_hint: Optional[str]) -> Optional[str]:
    """A strength recorded beside the name is used when the name itself prints none with a unit."""
    return None if read_medicine_name(brand_name).strengths else strengths_only(str(dosage_hint or "")) or None


def _form_from_document(brand_name: str, price_facts: Optional[Mapping[str, Any]]) -> Optional[str]:
    """The one form printed on the document's line for this medicine, used when the name itself prints none."""
    forms = list((price_facts or {}).get("forms") or ())
    return forms[0] if len(forms) == 1 and forms[0] in SOLID_ORAL and not read_medicine_name(brand_name).forms else None


def _milligrams(text: str) -> Optional[float]:
    strengths = read_medicine_name(text).strengths
    if not strengths or any(s.kind != "mg" for s in strengths):
        return None
    return round(float(sum(s.amount for s in set(strengths))), 4)


def _benchmark_medicine_unrecorded(
    brand_name: str,
    mrp: float,
    dosage_hint: Optional[str] = None,
    *,
    price_basis: Optional[str] = None,
    units_per_pack: Optional[float] = None,
    quantity: Optional[float] = None,
    price_facts: Optional[Mapping[str, Any]] = None,
    read_name_for_quantity: bool = True,
    allow_api_default: bool = True,
    table: Optional[ReferenceTable] = None,
) -> Optional[MedicineBenchmark]:
    """Checks a billed medicine price against NPPA ceiling prices.

    The medicine must be the same product as one row of the list: the same ingredients, the same
    strength of each, the same dosage form and the same release form (`dawacheck.matching`). No
    ceiling is ever scaled. What the name leaves out is taken from the list only when a single row
    fits, and `assumption_note` then says so. Returns None when no row is this product.

    The ceiling is per dosage unit. The billed amount is first resolved to a per-unit
    price (`dawacheck.price_basis`): from the declared basis (`price_basis`,
    `units_per_pack`, `quantity`), from what the document states (`price_facts`) or from
    the name itself ("Dolo 650 (15s)"). When that cannot be done the result carries
    `comparison_status = CANNOT_COMPARE` and no overcharge verdict.
    `allow_api_default` keeps the legacy manual-API contract (an undeclared price whose
    name states no pack is per unit); document-derived callers pass False.
    """
    logger.info("[DawaCheck] Benchmarking one medicine.")  # never the name: it is health information
    table = table or current_table()
    hint = _strength_from_hint(brand_name, dosage_hint)
    match = match_medicine(brand_name, strength=hint, form=_form_from_document(brand_name, price_facts), table=table)
    found = _row_for_single_check(match)
    if found is None:
        # Absent from the list or not the same product; NOT evidence that the drug is uncontrolled.
        logger.warning("[DawaCheck] No row of the reference list (%d rows) is this product.", len(table.rows))
        return None
    row, unit_form = found.row, next(iter(found.row.forms))

    billed = resolve_billed_price(
        mrp,
        declared_basis=price_basis,
        units_per_pack=units_per_pack,
        quantity=quantity,
        name_text=brand_name if read_name_for_quantity else "",
        facts=price_facts,
        allow_api_default=allow_api_default,
    )
    if found.problem and not billed.problem:
        billed = billed.model_copy(update={"problem": found.problem, "problem_code": found.problem_code})
    elif not billed.problem and row.unit not in ("tablet", "capsule", "vial"):
        billed = billed.model_copy(update={
            "problem_code": "UNIT_NOT_STATED",
            "problem": f"The ceiling is for one {row.unit}. Use the bill check, where the amount in each pack can be entered.",
        })
    comparison = compare_with_ceiling(billed, float(row.price), unit_form if unit_form in UNIT_NOUN else None)
    notes = [SINGLE_ROW_NOTE[code] for code in found.assumed]
    if match.name.salts:
        notes.append(SALT_NOTE.format(salt=" ".join(match.name.salts)))
    special = special_pack_order(row, table)
    if comparison.is_overcharged and special:
        notes.append(SPECIAL_PACK_NOTE.format(order=special))

    benchmark = MedicineBenchmark(
        brand_name=brand_name,
        active_ingredient=row.label,
        nppa_ceiling_price=round(float(row.price), 2),
        max_price_with_gst=max_price_with_gst(float(row.price)),
        reference_outdated=reference_is_outdated(),
        notification=notification_text(row.entry),
        **_price_fields(comparison),
        generic_substitute_store_info=where_to_ask(row.label),
        data_source=data_source(),
        reference_entry_count=len(table.rows),
        match_method="fuzzy_phonetic" if match.suggestion else "exact_or_alias",
        reference_dosage_mg=round(float(sum(s.amount for s in row.strengths)), 4) if all(s.kind == "mg" for s in row.strengths) else None,
        queried_dosage_mg=_milligrams(brand_name) or _milligrams(hint or ""),
        assumption_note=" ".join(notes) or None,
    )

    logger.info(
        "[DawaCheck] Benchmarked via %s: %s",
        benchmark.match_method,
        benchmark.comparison_status.value,
    )
    return benchmark


def benchmark_medicine(

    brand_name: str,
    mrp: float,
    dosage_hint: Optional[str] = None,
    *,
    price_basis: Optional[str] = None,
    units_per_pack: Optional[float] = None,
    quantity: Optional[float] = None,
    price_facts: Optional[Mapping[str, Any]] = None,
    read_name_for_quantity: bool = True,
    allow_api_default: bool = True,
    table: Optional[ReferenceTable] = None,
) -> Optional[MedicineBenchmark]:
    result = _benchmark_medicine_unrecorded(
        brand_name,
        mrp,
        dosage_hint,
        price_basis=price_basis,
        units_per_pack=units_per_pack,
        quantity=quantity,
        price_facts=price_facts,
        read_name_for_quantity=read_name_for_quantity,
        allow_api_default=allow_api_default,
        table=table,
    )
    # #91: aggregate, PII-free count of whether a generic alternative was shown.
    record_benchmark_outcome(result)
    return result


benchmark_medicine.__doc__ = _benchmark_medicine_unrecorded.__doc__


def row_for_recorded_generic(active_ingredient: str, table: Optional[ReferenceTable] = None) -> Optional[ReferenceRow]:
    """Today's row for a generic recorded on an earlier case, or None when the text fits no single row, or a row
    whose ceiling is not for one tablet, capsule or vial (the only units such a record was made with)."""
    table = table or current_table()
    same = [row for row in table.rows if row.label == active_ingredient]
    row = same[0] if len(same) == 1 else None
    if row is None:
        found = _row_for_single_check(match_medicine(active_ingredient, table=table))
        row = found.row if found and not found.problem and matching.SPELLING not in found.assumed else None
    return row if row and row.comparable and not row.pack_condition and row.unit in ("tablet", "capsule", "vial") else None


def benchmark_from_known_generic(
    brand_name: str,
    mrp: float,
    active_ingredient: str,
    ceiling_price: float,
    dosage_hint: Optional[str] = None,
    *,
    price_facts: Optional[Mapping[str, Any]] = None,
    read_name_for_quantity: bool = True,
    allow_api_default: bool = True,
) -> MedicineBenchmark:
    """Builds a benchmark from a mapping already resolved elsewhere (e.g. a DawaCheck
    brand->generic mapping learned from an earlier lookup), instead of re-running the
    matcher against the static reference table.

    Used as a fallback when a brand name is not in the curated reference list or its
    aliases/phonetic variants, but a prior lookup already recorded its generic and
    ceiling price (see the DawaCheck-Kadi case integration endpoint, issue #27).
    """
    queried_dosage_mg = _milligrams(brand_name) or _milligrams(strengths_only(str(dosage_hint or "")))

    billed = resolve_billed_price(
        mrp,
        name_text=brand_name if read_name_for_quantity else "",
        facts=price_facts,
        allow_api_default=allow_api_default,
    )
    # A learned mapping records no dosage form, so none is checked.
    comparison = compare_with_ceiling(billed, ceiling_price, None)
    current = row_for_recorded_generic(active_ingredient)

    return MedicineBenchmark(
        brand_name=brand_name,
        active_ingredient=active_ingredient,
        nppa_ceiling_price=round(ceiling_price, 2),
        max_price_with_gst=max_price_with_gst(ceiling_price),
        reference_outdated=reference_is_outdated(),
        notification=notification_text(current.entry) if current else None,
        **_price_fields(comparison),
        generic_substitute_store_info=where_to_ask(active_ingredient),
        data_source="DawaCheck learned mapping",
        reference_entry_count=len(current_table().rows),
        match_method="learned_mapping",
        dosage_normalized=False,
        reference_dosage_mg=None,
        queried_dosage_mg=queried_dosage_mg,
    )


def explain_refusal(brand_name: str, table: Optional[ReferenceTable] = None, *, dosage_hint: Optional[str] = None) -> Optional[str]:
    """Why `benchmark_medicine` returned None for a medicine the list does know, or None when it does not
    know the name at all. Names the rows that exist, without their prices."""
    match = match_medicine(brand_name, strength=_strength_from_hint(brand_name, dosage_hint), table=table)
    if match.row is not None or match.problem == matching.NOT_LISTED:
        return None
    asked = tuple(code for code in match.missing if code not in _MAY_ASSUME)
    if not asked and len(match.candidates) > 1:  # what tells the rows that fit apart
        asked = (matching.FORM,) if len({row.forms for row in match.candidates}) > 1 else (matching.RELEASE,)
    asked = tuple(code for code in asked if code in match.missing) or match.missing
    reason = explain_match(match._replace(missing=asked))
    rows = "; ".join(dict.fromkeys(f"{r.shown.name} {r.shown.strength} {r.shown.form}" for r in match.near_rows))
    return f"{reason} In the list: {rows}." if rows else reason
