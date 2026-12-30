"""
DawaCheck: checking every medicine line of a bill or prescription at once.

Each line ends in one of three ways: at or under the ceiling, above it (by an exact amount), or not
compared, with the reason. Unlike the single check, nothing is taken from the list on the person's
behalf: a missing strength, form, release form or quantity is asked for. Money is exact decimal
rupees, and the total is the sum of the amounts shown on the lines.
"""

import logging
from datetime import date
from decimal import Decimal
from enum import Enum
from typing import Annotated, Any, List, Literal, Mapping, NamedTuple, Optional, Sequence

from pydantic import BaseModel, BeforeValidator, ConfigDict, Field

from dawacheck.checker import data_source, notification_text, special_pack_order
from dawacheck.matching import MedicineMatch, match_medicine
from dawacheck.medicine_name import strengths_only
from dawacheck.price_basis import PAISA, PriceBasis, allowed_amount, units_billed
from dawacheck.reasons import explain_match, explain_quantity, match_code
from dawacheck.reference_data import LATEST_ORDER, MEDICINE_GST_BASIS, PRICES_FROM, reference_is_outdated
from dawacheck.reference_table import OfficialRow, ReferenceRow, ReferenceTable, current_table

logger = logging.getLogger("arogyarakshak.dawacheck.bill_check")

MAX_LINES = 100

TAX_NOTE = (
    "The listed ceiling does not include tax. A line is called above the ceiling only when the amount paid is "
    "more than the ceiling plus 5 percent. " + MEDICINE_GST_BASIS
)

FormName = Literal[
    "tablet", "capsule", "injection", "liquid", "drops", "eye drops", "ear drops", "nasal drops", "oral drops",
    "cream", "ointment", "eye ointment", "gel", "lotion", "solution", "powder", "sachet", "suppository", "pessary",
    "inhaler", "metered dose inhaler", "dry powder inhaler", "nebuliser solution", "nasal spray", "patch", "lozenge",
]
ReleaseName = Literal["PLAIN", "SR", "ER", "MR", "CR", "PR", "DR", "EC", "ODT", "DT", "EFFERVESCENT", "CHEWABLE", "LA"]
UnitName = Literal[
    "tablet", "capsule", "vial", "ampoule", "ml", "g", "dose", "suppository", "pessary", "sachet", "patch", "lozenge",
    "strip", "pack", "bottle", "tube", "inhaler",
]
ContentUnit = Literal["tablet", "capsule", "vial", "ampoule", "ml", "g", "dose", "suppository", "pessary", "sachet", "patch", "lozenge"]


def _not_a_bool(value: Any) -> Any:
    if isinstance(value, bool):
        raise ValueError("a number is required, not true or false")
    return value


Rupees = Annotated[Decimal, BeforeValidator(_not_a_bool), Field(ge=0, max_digits=10, decimal_places=2)]
Count = Annotated[Decimal, BeforeValidator(_not_a_bool), Field(ge=0, max_digits=9, decimal_places=3)]


class MedicineLine(BaseModel):
    """One medicine as printed on the bill. Whatever is left out is asked for, never assumed."""

    model_config = ConfigDict(extra="forbid")

    name: str = Field(..., max_length=200, description="The medicine as printed: ingredient names, or a brand.")
    strength: Optional[str] = Field(None, max_length=120, description="As printed: '500 mg', '500 mg + 125 mg', '250 mg/5 ml', '2%'.")
    form: Optional[FormName] = None
    release: Optional[ReleaseName] = Field(None, description="PLAIN, or the release form printed on the pack.")
    quantity: Optional[Count] = Field(None, description="How many of `quantity_unit` the amount paid covers.")
    quantity_unit: Optional[UnitName] = None
    pack_size: Optional[Count] = Field(None, description="How much one strip, pack, bottle, vial, tube or inhaler holds.")
    pack_unit: Optional[ContentUnit] = None
    amount_paid: Optional[Rupees] = Field(None, description="The amount paid for the whole line, in rupees, with tax.")


class MedicineLineStatus(str, Enum):
    AT_OR_UNDER = "AT_OR_UNDER"
    ABOVE = "ABOVE"
    NOT_COMPARED = "NOT_COMPARED"


class MedicineLineResult(BaseModel):
    line: int = Field(..., description="The position of the line in the request, from 1.")
    name: str
    status: MedicineLineStatus
    amount_paid: Optional[Decimal] = None
    # Set for a compared line. The ceiling is for one `ceiling_unit`, before tax.
    listed_as: Optional[OfficialRow] = None
    notification: Optional[str] = None
    ceiling_per_unit: Optional[Decimal] = None
    ceiling_unit: Optional[str] = None
    units: Optional[Decimal] = None
    ceiling_for_line: Optional[Decimal] = Field(None, description="Ceiling for all the units, before tax.")
    allowed_with_tax: Optional[Decimal] = Field(None, description="The same with the GST allowance; only more than this is above.")
    above_by: Optional[Decimal] = Field(None, description="Amount paid minus `allowed_with_tax`, when above; 0 when not.")
    special_pack_order: Optional[str] = Field(
        None, description="Set when the line is above and this order gives packs with special features (a dual chamber bag) a ceiling of their own."
    )
    salt_in_name: Optional[str] = Field(
        None, description="The salt in the name, for example 'hydrochloride', when the list has the medicine without it. Its salts share one ceiling."
    )
    # Set for a line that was not compared.
    reason_code: Optional[str] = None
    reason: Optional[str] = None
    missing: List[str] = Field(default_factory=list, description="Codes of the facts to ask for.")
    differs: List[str] = Field(default_factory=list, description="Which facts differ from the list: name, strength, form, release.")
    unknown_word: Optional[str] = None
    suggestion: Optional[str] = None
    official_rows: List[OfficialRow] = Field(default_factory=list, description="Rows of the list with this medicine. No prices: none is this product.")


class MedicineBillCheck(BaseModel):
    lines: List[MedicineLineResult]
    total_above: Decimal = Field(..., description="The sum of `above_by` over the lines.")
    lines_above: int
    lines_at_or_under: int
    lines_not_compared: int
    data_source: str
    tax_note: str = TAX_NOTE
    reference_outdated: bool
    prices_from: date = Field(PRICES_FROM, description="The day the price list came into force.")
    latest_order: Optional[date] = Field(LATEST_ORDER, description="The newest later order that is in the list, if any.")
    reference_entry_count: int


def _not_compared(number: int, line: MedicineLine, code: str, reason: str, *, match: Optional[MedicineMatch] = None,
                  row: Optional[ReferenceRow] = None, salt: Optional[str] = None) -> MedicineLineResult:
    near = match.near_rows if match and match.row is None else ()
    return MedicineLineResult(
        line=number, name=line.name, status=MedicineLineStatus.NOT_COMPARED, amount_paid=line.amount_paid,
        listed_as=row.shown if row else None, ceiling_unit=row.unit if row else None,
        reason_code=code, reason=reason,
        missing=list(match.missing) if match and match.missing else ([code] if code.endswith("_MISSING") else []),
        differs=list(match.differs) if match else [], unknown_word=match.word if match else None,
        suggestion=match.suggestion if match else None, official_rows=[r.shown for r in near], salt_in_name=salt,
    )


class _PackSize(NamedTuple):
    size: Optional[Decimal]
    unit: Optional[str]
    conflict: bool = False


def _pack_size(line: MedicineLine, match: MedicineMatch) -> _PackSize:
    """The pack size entered on the line; else the one volume or weight printed in the name."""
    for unit, printed in (("ml", match.name.volumes_ml), ("g", match.name.weights_g)):
        if len(printed) != 1:
            continue
        size = next(iter(printed))
        in_name = Decimal(size.numerator) / Decimal(size.denominator)
        if line.pack_size is None and match.row and match.row.unit == unit:
            return _PackSize(in_name, unit)
        if line.pack_unit == unit and line.pack_size is not None and line.pack_size != in_name:
            return _PackSize(None, None, conflict=True)
    return _PackSize(line.pack_size, line.pack_unit)


def check_line(line: MedicineLine, number: int = 1, table: Optional[ReferenceTable] = None) -> MedicineLineResult:
    table = table or current_table()
    match = match_medicine(line.name, strength=line.strength, form=line.form, release=line.release, table=table)
    row, salt = match.row, " ".join(match.name.salts) or None
    if row is None:
        return _not_compared(number, line, match_code(match), explain_match(match), match=match, salt=salt)

    def refuse(code: str) -> MedicineLineResult:
        return _not_compared(number, line, code, explain_quantity(code, row.unit), row=row, salt=salt)

    if not line.amount_paid:
        return refuse("AMOUNT_MISSING")
    pack = _pack_size(line, match)
    if pack.conflict:
        return refuse("PACK_SIZE_CONFLICT")
    bought = units_billed(line.quantity, line.quantity_unit, pack.size, pack.unit, row.unit or "")
    if bought.units is None:
        return refuse(bought.problem_code or "QUANTITY_MISSING")

    allowed = allowed_amount(row.price, bought.units)
    above_by = max(line.amount_paid - allowed, Decimal(0)).quantize(PAISA)
    return MedicineLineResult(
        line=number, name=line.name, status=MedicineLineStatus.ABOVE if above_by else MedicineLineStatus.AT_OR_UNDER,
        amount_paid=line.amount_paid, listed_as=row.shown, notification=notification_text(row.entry),
        ceiling_per_unit=row.price, ceiling_unit=row.unit, units=bought.units,
        ceiling_for_line=(row.price * bought.units).quantize(PAISA), allowed_with_tax=allowed, above_by=above_by,
        special_pack_order=special_pack_order(row, table) if above_by else None, salt_in_name=salt,
    )


def check_bill(lines: Sequence[MedicineLine], table: Optional[ReferenceTable] = None) -> MedicineBillCheck:
    if len(lines) > MAX_LINES:
        raise ValueError(f"at most {MAX_LINES} lines can be checked at once")
    table = table or current_table()
    results = [check_line(line, number, table) for number, line in enumerate(lines, start=1)]
    counts = {status: sum(r.status == status for r in results) for status in MedicineLineStatus}
    logger.info("[DawaCheck] Bill of %d lines: %d compared.", len(results), len(results) - counts[MedicineLineStatus.NOT_COMPARED])
    return MedicineBillCheck(
        lines=results,
        total_above=sum((r.above_by for r in results if r.above_by is not None), Decimal("0.00")),
        lines_above=counts[MedicineLineStatus.ABOVE], lines_at_or_under=counts[MedicineLineStatus.AT_OR_UNDER],
        lines_not_compared=counts[MedicineLineStatus.NOT_COMPARED],
        data_source=data_source(), reference_outdated=reference_is_outdated(), reference_entry_count=len(table.rows),
    )


# --- filling the lines from a document ----------------------------------------------------------


def line_from_document(name: str, amount: Any, dosage: Any, price_facts: Optional[Mapping[str, Any]]) -> MedicineLine:
    """A bill line to correct and confirm, from what Kadi read: only what the document states is filled in.
    A form that is stated is filled in; the release form is left for the person to choose."""
    facts = price_facts or {}
    try:
        rupees = float(amount or 0)
    except (TypeError, ValueError):
        rupees = 0.0
    forms = [f for f in facts.get("forms") or [] if f in ("tablet", "capsule")]
    solid = forms[0] if len(forms) == 1 and len(facts.get("forms") or []) == 1 else None
    basis, size, count = facts.get("basis"), facts.get("units_per_pack"), facts.get("quantity")
    filled: dict = {}
    if basis == PriceBasis.PER_UNIT.value and solid:
        filled = {"quantity": 1, "quantity_unit": solid}
    elif basis in (PriceBasis.PER_STRIP.value, PriceBasis.PER_PACK.value):
        filled = {"quantity": 1, "quantity_unit": "strip" if basis == PriceBasis.PER_STRIP.value else "pack"}
        if size and solid:
            filled |= {"pack_size": _count(size), "pack_unit": solid}
    elif basis == PriceBasis.LINE_TOTAL.value and count and solid:
        filled = {"quantity": _count(count), "quantity_unit": solid}
    paid = Decimal(str(rupees)).quantize(PAISA) if 0 < rupees < 10_000_000 else None
    return MedicineLine(name=name[:200], strength=strengths_only(str(dosage or ""))[:120] or None, form=solid, amount_paid=paid, **filled)


def _count(value: float) -> Decimal:
    return Decimal(f"{value:g}")
