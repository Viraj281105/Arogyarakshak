"""
BillNyay CGHS audit — application use case.

Moved out of ``app.api.v1.endpoints.billnyay`` (ADR-018) because it is shared by the
audit route, Kadi's auto-triggers, the Claim Pack and the evaluation harness. None of
those callers should import an HTTP endpoint module to reach business logic. The route
module re-exports these names, so existing imports keep working.

Callers must enforce case access and consent before calling the ``build_*`` functions.
"""

import json
import logging
import os
from typing import Any, Dict, List, Literal, NamedTuple, Optional

from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import KadiCase, KadiEntity
from app.services.case_context import load_case_entities
from app.services.claim_facts import hospital_of
from billnyay.agents.icd_audit import ICDProcedureAuditItem, audit_icd_procedure_consistency
from billnyay import full_list
from billnyay.bill_checks import BillChecks, BillLine, check_bill
from billnyay.explain import explain_audit_line
from billnyay.hospital import Hospital, describe, entry_at, rate_version
from billnyay.package_view import PackageView, PricedLine, view_packages
from billnyay.line_kinds import KindTotal, LineKind, kind_of_line, money_by_kind
from billnyay.question_list import AuditedLine, BillQuestion, list_questions
from billnyay.matching import match_key
from billnyay.rate_basis import benchmark_line, count_words, most_possible
from kadi.bill_words import read_in_english
from kadi.line_items import without_leading_date
from kadi.explanation import Explanation

logger = logging.getLogger("arogyarakshak.api.billnyay")


# --- Load CGHS Rate Schedule Data Source --------------------------------------
# Version label of the loaded rate schedule (None for the hardcoded fallback).
CGHS_VERSION: Optional[str] = None


def _load_cghs_rates() -> Dict[str, Any]:
    candidates: List[str] = []
    # 1. Look up via installed/editable billnyay package
    try:
        import billnyay
        if hasattr(billnyay, "__file__") and billnyay.__file__:
            pkg_dir = os.path.dirname(os.path.abspath(billnyay.__file__))
            candidates.append(os.path.join(pkg_dir, "data", "cghs_rates.json"))
    except Exception as e:
        logger.debug(f"Could not resolve billnyay package directory: {e}")

    # 2. Look up via relative directory paths from this file
    current_file_dir = os.path.dirname(os.path.abspath(__file__))
    candidates.extend([
        # 4 levels up from apps/api/app/services/billnyay_audit.py -> repo root
        os.path.abspath(os.path.join(current_file_dir, "../../../../packages/billnyay/billnyay/data/cghs_rates.json")),
        os.path.abspath(os.path.join(current_file_dir, "../../../packages/billnyay/billnyay/data/cghs_rates.json")),
        os.path.abspath(os.path.join(os.getcwd(), "packages/billnyay/billnyay/data/cghs_rates.json")),
        os.path.abspath(os.path.join(os.getcwd(), "packages/billnyay/data/cghs_rates.json")),
    ])

    for path in candidates:
        if os.path.exists(path):
            try:
                with open(path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    rates = data.get("rates", {})
                    if rates:
                        global CGHS_VERSION
                        CGHS_VERSION = data.get("version")
                        logger.info(f"Loaded {len(rates)} CGHS benchmark rates from {path}")
                        return rates
            except Exception as e:
                logger.warning(f"Failed to read CGHS rates from {path}: {e}")

    # No stand-in figures: without the cited table every line is reported as not compared.
    logger.error("Could not load cghs_rates.json; bill lines will not be benchmarked")
    return {}

CGHS_RATES = _load_cghs_rates()


def _rate_of(entry: Any):
    """Normalises a CGHS rates entry into (benchmark_rate, is_bundled)."""
    if isinstance(entry, dict):
        rate = entry.get("benchmark_rate")
        return (float(rate) if rate is not None else None), bool(entry.get("bundled", False))
    try:
        return float(entry), False
    except (TypeError, ValueError):
        return None, False


def _billing_unit_of(norm_name: str, rates_source: Dict[str, Any]) -> Optional[str]:
    """The matched entry's billing unit (per_day, per_visit, ... per_service), using the
    same longest-substring match as _match_cghs_rate."""
    key = _match_cghs_key(norm_name, rates_source)
    entry = rates_source.get(key) if key else None
    return entry.get("billing_unit") if isinstance(entry, dict) else None


def _match_cghs_rate(norm_name: str, rates_source: Dict[str, Any]):
    """Finds the CGHS benchmark for a billed item name.

    Returns (benchmark_rate, is_bundled), or (None, False) when the item has no CGHS
    counterpart. Callers must treat None as "not benchmarked" — never as "fair".

    Among substring candidates the LONGEST key wins, so "icu day charges" is preferred
    over the shorter "icu". The previous implementation returned whichever key dict
    iteration happened to reach first.
    """
    key = _match_cghs_key(norm_name, rates_source)
    if key is None:
        return None, False
    return _rate_of(rates_source[key])


def _match_cghs_key(norm_name: str, rates_source: Dict[str, Any]) -> Optional[str]:
    """The CGHS rate key a billed item name resolves to (exact, else longest WHOLE-WORD
    match of a key inside the line, after the unreviewed synonym table; a modifier such as
    "catheter" or "report copy" refuses the match), or None. See billnyay.matching.
    Exposed so the evaluation harness (BMA) can score the mapping itself rather than
    only the resulting rate."""
    return match_key(norm_name, rates_source)


# --- Which CGHS row a line is compared with -----------------------------------
# Saved in the bill line's own metadata, so it is deleted with the case.
CHOICE_KEY = "cghs_choice"
NONE_FITS = "NONE"
# {"count": 3, "unit": "per_visit"}: the unit is kept so that an answer in visits is never read as days.
COUNT_KEY = "line_count"
_CHOOSE = "The CGHS list has rows that may fit this line. Choose the one that matches your bill to compare it."
_WORDS_NOT_KNOWN = "Some Hindi or Marathi words on this line are not in our list, so it was not compared."
_NONE_FITS = "You said that none of the suggested CGHS rows fits this line, so it was not compared."


class _LineRow(NamedTuple):
    key: Optional[str] = None
    entry: Any = None
    how: Literal["exact", "contained", "full_list", "person"] = "contained"
    offered: tuple = ()
    choice: Optional[str] = None
    reason: Optional[str] = None


def _row_for_line(name: str, saved_choice: Any, rates_source: Dict[str, Any], use_full_list: bool) -> _LineRow:
    """The hand-picked names first, then the full list, then the person's own answer to a question the list left open.
    A line in Hindi or Marathi is looked up by its English reading, and only when every word of it was understood."""
    reading = read_in_english(without_leading_date(name))
    if not reading.complete:
        return _LineRow(reason=_WORDS_NOT_KNOWN)
    name = reading.text
    norm_name = name.lower().strip()
    key = _match_cghs_key(norm_name, rates_source)
    if key is not None:
        return _LineRow(key, rates_source[key], "exact" if key == norm_name else "contained")
    if not use_full_list:
        return _LineRow()
    found = full_list.find(name)
    if found.code:
        return _LineRow(found.code, full_list.entry_for(found.code), "full_list")
    if not found.candidates:
        return _LineRow()
    if saved_choice == NONE_FITS:
        return _LineRow(offered=found.candidates, choice=NONE_FITS, reason=_NONE_FITS)
    # Only a row that is offered for this line counts, so an answer cannot outlive a change of the list.
    if any(row.code == saved_choice for row in found.candidates):
        return _LineRow(saved_choice, full_list.entry_for(saved_choice), "person", found.candidates, saved_choice)
    return _LineRow(offered=found.candidates, reason=_CHOOSE)


def _saved_count(meta: Dict[str, Any], unit: Optional[str]) -> Any:
    saved = meta.get(COUNT_KEY)
    return saved.get("count") if isinstance(saved, dict) and unit and saved.get("unit") == unit else None


def unit_name(billing_unit: str) -> str:
    """"visit" for "per_visit"."""
    return count_words(billing_unit)


# --- Result schemas -----------------------------------------------------------
class LineCount(BaseModel):
    """How many visits, days or eyes the line covers, when the rate needs it and the bill does not say."""

    unit: str
    # The most that can be right, e.g. 2 eyes.
    most: int
    # The person's saved answer.
    answer: Optional[int] = None


class CghsRow(BaseModel):
    code: str
    name: str
    rate: float
    # What the rate is for, e.g. "per visit".
    unit: str


def _public_row(entry: Any) -> Optional[CghsRow]:
    if not isinstance(entry, dict) or not entry.get("code") or entry.get("benchmark_rate") is None:
        return None
    return CghsRow(
        code=entry["code"], name=entry.get("name") or entry["code"], rate=float(entry["benchmark_rate"]),
        unit=(entry.get("billing_unit") or "per_service").replace("_", " "),
    )


class AuditResultItem(BaseModel):
    item_name: str
    charged: float
    # None when the item has no CGHS counterpart. Previously this defaulted to the
    # charged amount, which made every unrecognised line report a 0% deviation and
    # display as "Fair" — an unchecked charge presented to the patient as verified.
    cghs_benchmark: Optional[float] = None
    deviation_percentage: float
    is_deviation: bool
    benchmarked: bool
    status: Literal["overcharged", "within_benchmark", "bundled", "not_benchmarked"]
    # What the reference covers for this line, e.g. "₹4,500 per day × 3 days"
    # (billnyay.rate_basis). A per-day/visit/bottle rate is never applied to a line that
    # does not say how many days/visits/bottles it covers.
    benchmark_basis: Optional[str] = None
    not_benchmarked_reason: Optional[str] = None
    # "Why am I seeing this?" trail (ADR-017): the evidence, the CGHS row and the
    # reasons anything was not determined. Additive; built from the values above.
    explanation: Optional[Explanation] = None
    # Names the line when saving a choice.
    line_id: Optional[str] = None
    # A Hindi or Marathi line in English, as it was read for the comparison. Null for an English line, or when a word was
    # not understood (ADR-049).
    read_as: Optional[str] = None
    # The CGHS row the line was matched with, so the person can check it is the right one.
    cghs_row: Optional[CghsRow] = None
    # Rows the person can choose from. Empty when the line needs no choice.
    candidates: List[CghsRow] = []
    # The person's saved answer: a CGHS code, "NONE" when no row fits, or null.
    choice: Optional[str] = None
    # Set only when the person has to say how many, or has said it.
    count: Optional[LineCount] = None
    # The kind of charge, e.g. "tests" (billnyay.line_kinds). Defaulted so that older stored results still load.
    kind: LineKind = "unsorted"


class AuditHospital(BaseModel):
    """What the person said about the hospital. Null means not said: a Tier I city, an NABH-accredited hospital and a
    semi-private ward are then assumed."""

    city: Optional[str] = None
    # The CGHS city tier whose rates were used.
    tier: Literal["I", "II", "III"] = "I"
    accreditation: Optional[Literal["NABH", "NOT_ACCREDITED", "SUPER_SPECIALITY"]] = None
    ward: Optional[Literal["GENERAL", "SEMI_PRIVATE", "PRIVATE", "NO_ADMISSION"]] = None


class AuditResponse(BaseModel):
    case_id: str
    total_charged: float
    # Sums cover benchmarked items only, so potential_savings is never inflated by
    # lines that were never compared against anything.
    total_benchmark: float
    benchmarked_charged: float
    potential_savings: float
    deviations_count: int
    benchmarked_count: int
    unmatched_count: int
    unmatched_amount: float
    audit_items: List[AuditResultItem]
    # Whose rates were used. Defaulted so that older stored results still load.
    hospital: AuditHospital = AuditHospital()
    # Questions that need no rate: repeated lines, the total, the days, a package (ADR-047). Defaulted like `hospital`.
    bill_checks: BillChecks = BillChecks()
    # What each kind of charge adds up to, largest first (ADR-048). Defaulted like `hospital`.
    by_kind: List[KindTotal] = []
    # An operation, the lines the CGHS document counts in its package, and what they come to together (ADR-050). It
    # changes no line and no sum above. Defaulted like `hospital`.
    packages: List[PackageView] = []
    # The points the person can put in the letter to the hospital, biggest first (ADR-054). Defaulted like `hospital`.
    questions: List[BillQuestion] = []


async def build_case_audit(case_id: str, db: AsyncSession) -> AuditResponse:
    """CGHS audit of a case's billing items.

    Shared by the route above and Kadi's auto-triggers (app.auto_triggers, #32) so both
    always compute the same result. Callers must enforce consent first.
    """
    billing_items = await load_case_entities(
        db, case_id, ["billing_item"], module="billnyay", context="line_items"
    )

    audit = audit_billing_lines(case_id, billing_items, hospital=await hospital_of(db, case_id))
    facts = _bill_facts(billing_items)
    audit.bill_checks = check_bill([_bill_line(i) for i in billing_items], facts)
    audit.packages = view_packages(
        [_priced_line(row, item) for row, item in zip(audit.audit_items, billing_items)], facts,
        audit.bill_checks.findings, audit.bill_checks.not_checked,
    )
    audit.questions = list_questions(
        [AuditedLine(i.line_id, i.item_name, i.charged, i.cghs_benchmark, i.status) for i in audit.audit_items],
        audit.bill_checks.findings, audit.packages,
    )
    return audit


def _meta_of(entity: Any) -> Dict[str, Any]:
    return entity.meta if isinstance(entity.meta, dict) else {}


def _bill_line(item: Any) -> BillLine:
    meta = _meta_of(item)
    number = meta.get("line_number")
    return BillLine(
        line_id=item.id, item_name=item.name, charged=float(item.value) if item.value else 0.0, document=meta.get("source_file"),
        number=number if isinstance(number, int) else 0,
    )


def _priced_line(row: AuditResultItem, item: Any) -> PricedLine:
    return PricedLine(
        line_id=row.line_id, item_name=row.item_name, charged=row.charged, document=_meta_of(item).get("source_file"),
        code=row.cghs_row.code if row.cghs_row else None, reference=row.cghs_benchmark,
    )


def _bill_facts(items: List[Any]) -> Dict[Optional[str], Any]:
    """What was read about each bill's total and stay when it was uploaded, by the document's label. The first line of
    each document carries it (app.services.ingestion_mentions)."""
    return {_meta_of(i).get("source_file"): _meta_of(i)["bill"] for i in items if "bill" in _meta_of(i)}


def audit_billing_lines(
    case_id: str, billing_items: List[Any], rates_source: Optional[Dict[str, Any]] = None, hospital: Hospital = Hospital()
) -> AuditResponse:
    """Pure CGHS audit of billing lines (objects with ``.name`` and ``.value``).

    A rate table passed in is used alone; otherwise the full CGHS list is used after the hand-picked names.
    `hospital` picks the rates for its city, accreditation and ward; unsaid answers are assumed (billnyay.hospital).

    Split out of ``build_case_audit`` so the evaluation harness exercises exactly the
    production decision logic without a database.
    """
    audit_items = []
    total_charged = 0.0
    total_benchmark = 0.0
    benchmarked_charged = 0.0
    deviations = 0
    benchmarked_count = 0
    unmatched_count = 0
    unmatched_amount = 0.0

    use_full_list = rates_source is None
    if rates_source is None:
        rates_source = CGHS_RATES if CGHS_RATES else _load_cghs_rates()

    for item in billing_items:
        charged = float(item.value) if item.value else 0.0
        total_charged += charged
        item_meta = getattr(item, "meta", None)
        item_meta = item_meta if isinstance(item_meta, dict) else {}
        row = _row_for_line(item.name, item_meta.get(CHOICE_KEY), rates_source, use_full_list)
        row = row._replace(entry=entry_at(row.entry, hospital))
        entry = row.entry if isinstance(row.entry, dict) else {}
        reading = read_in_english(without_leading_date(item.name))
        read_as = reading.text if reading.translated and reading.complete else None
        line_fields = {
            "read_as": read_as,
            "line_id": getattr(item, "id", None),
            "cghs_row": _public_row(entry),
            "candidates": [_public_row(entry_at(full_list.entry_for(c.code), hospital)) for c in row.offered],
            "choice": row.choice,
            "kind": kind_of_line(item.name, entry.get("category")),
        }

        def _explain(status, benchmark_total, dev, basis, reason, _item=item, _row=row,
                     _meta=item_meta, _charged=charged, _fields=line_fields, _unit=entry.get("billing_unit"), _read_as=read_as):
            count = _fields.get("count")
            return explain_audit_line(
                item_name=_item.name, charged=_charged, status=status,
                source_file=_meta.get("source_file"), matched_key=_row.key,
                matched_entry=_row.entry, how_matched=_row.how, choice=_row.choice, offered=len(_row.offered),
                rates_version=rate_version(CGHS_VERSION, hospital), benchmark_total=benchmark_total,
                deviation_percentage=dev, benchmark_basis=basis, not_benchmarked_reason=reason,
                given_count=count_words(_unit, count.answer) if count and count.answer else None,
                hospital_details=describe(hospital) if hospital != Hospital() else None, read_as=_read_as,
            )

        matched_rate, is_bundled = _rate_of(row.entry) if row.key is not None else (None, False)

        basis_text = None
        if matched_rate is not None and not is_bundled:
            unit = entry.get("billing_unit")
            line = benchmark_line(reading.text, matched_rate, unit, _saved_count(item_meta, unit))
            basis_text = line.basis
            if line.needs_count or line.count_given:
                line_fields["count"] = LineCount(
                    unit=unit_name(unit), most=most_possible(unit), answer=int(line.quantity) if line.count_given else None
                )
            if line.benchmark_total is None:
                unmatched_count += 1
                unmatched_amount += charged
                audit_items.append(
                    AuditResultItem(
                        item_name=item.name,
                        charged=charged,
                        cghs_benchmark=None,
                        deviation_percentage=0.0,
                        is_deviation=False,
                        benchmarked=False,
                        status="not_benchmarked",
                        benchmark_basis=line.basis,
                        not_benchmarked_reason=line.reason,
                        explanation=_explain("not_benchmarked", None, 0.0, line.basis, line.reason),
                        **line_fields,
                    )
                )
                continue
            matched_rate = line.benchmark_total
            if entry.get("ward_note"):
                basis_text = f"{basis_text}, {entry['ward_note']}"
            excluded = entry.get("excludes_note")
            if excluded:
                basis_text = f"{basis_text}. {excluded}" if basis_text else excluded

        if matched_rate is None:
            # No CGHS counterpart. Report this honestly as unverified rather than
            # silently benchmarking the item against its own charge.
            unmatched_count += 1
            unmatched_amount += charged
            audit_items.append(
                AuditResultItem(
                    item_name=item.name,
                    charged=charged,
                    cghs_benchmark=None,
                    deviation_percentage=0.0,
                    is_deviation=False,
                    benchmarked=False,
                    status="not_benchmarked",
                    not_benchmarked_reason=row.reason,
                    explanation=_explain("not_benchmarked", None, 0.0, None, row.reason),
                    **line_fields,
                )
            )
            continue

        is_dev = (charged > matched_rate) or is_bundled
        if is_bundled:
            # A bundled item should not be billed separately at all.
            dev_perc = 100.0 if charged > 0 else 0.0
            item_status = "bundled"
        elif is_dev:
            dev_perc = ((charged - matched_rate) / matched_rate) * 100 if matched_rate > 0 else 0.0
            item_status = "overcharged"
        else:
            dev_perc = 0.0
            item_status = "within_benchmark"

        if is_dev:
            deviations += 1

        benchmarked_count += 1
        total_benchmark += matched_rate
        benchmarked_charged += charged
        audit_items.append(
            AuditResultItem(
                item_name=item.name,
                charged=charged,
                cghs_benchmark=matched_rate,
                deviation_percentage=round(dev_perc, 2),
                is_deviation=is_dev,
                benchmarked=True,
                status=item_status,
                benchmark_basis=basis_text,
                explanation=_explain(item_status, matched_rate, round(dev_perc, 2), basis_text, None),
                **line_fields,
            )
        )

    return AuditResponse(
        case_id=case_id,
        total_charged=round(total_charged, 2),
        total_benchmark=round(total_benchmark, 2),
        benchmarked_charged=round(benchmarked_charged, 2),
        potential_savings=round(max(benchmarked_charged - total_benchmark, 0.0), 2),
        deviations_count=deviations,
        benchmarked_count=benchmarked_count,
        unmatched_count=unmatched_count,
        unmatched_amount=round(unmatched_amount, 2),
        audit_items=audit_items,
        by_kind=money_by_kind((i.kind, i.charged) for i in audit_items),
        hospital=AuditHospital(city=hospital.city, tier=hospital.tier, accreditation=hospital.accreditation, ward=hospital.ward),
    )


class LineNotFound(Exception):
    pass


class RowNotOffered(Exception):
    """The code is not one of the rows offered for this line."""


class CountNotUsable(Exception):
    """The line needs no count, or the count cannot be right for its unit."""


async def _line_for_update(db: AsyncSession, case_id: str, line_id: str) -> KadiEntity:
    line = (
        await db.execute(
            select(KadiEntity).join(KadiCase.entities)
            .where(KadiCase.id == case_id, KadiEntity.id == line_id, KadiEntity.type == "billing_item")
            .with_for_update(of=KadiEntity)
        )
    ).scalar_one_or_none()
    if line is None:
        raise LineNotFound()
    return line


async def save_line_choice(db: AsyncSession, case_id: str, line_id: str, code: Optional[str]) -> AuditResponse:
    """Keeps the person's answer for one bill line (None removes it) and returns the new audit. Callers enforce consent."""
    line = await _line_for_update(db, case_id, line_id)
    meta = dict(line.meta) if isinstance(line.meta, dict) else {}
    meta.pop(CHOICE_KEY, None)
    if code is not None:
        if _row_for_line(line.name, code, CGHS_RATES, True).choice != code:
            raise RowNotOffered()
        meta[CHOICE_KEY] = code
    line.meta = meta
    await db.commit()
    return await build_case_audit(case_id, db)


async def save_line_count(db: AsyncSession, case_id: str, line_id: str, count: Optional[int]) -> AuditResponse:
    """Keeps how many units one bill line covers (None removes it) and returns the new audit. Callers enforce consent."""
    line = await _line_for_update(db, case_id, line_id)
    meta = dict(line.meta) if isinstance(line.meta, dict) else {}
    meta.pop(COUNT_KEY, None)
    if count is not None:
        entry = _row_for_line(line.name, meta.get(CHOICE_KEY), CGHS_RATES, True).entry
        rate, bundled = _rate_of(entry) if isinstance(entry, dict) else (None, False)
        unit = entry.get("billing_unit") if isinstance(entry, dict) else None
        if rate is None or bundled or not benchmark_line(read_in_english(without_leading_date(line.name)).text, rate, unit, count).count_given:
            raise CountNotUsable()
        meta[COUNT_KEY] = {"count": count, "unit": unit}
    line.meta = meta
    await db.commit()
    return await build_case_audit(case_id, db)


async def build_case_icd_audit(case_id: str, db: AsyncSession) -> ICDProcedureAuditItem:
    """Shared by the route above and Kadi's auto-triggers (#32). Callers enforce consent."""
    entities = await load_case_entities(
        db, case_id, ["diagnosis", "procedure"], module="billnyay", context="entities"
    )
    diagnosis_entity = next((e for e in entities if e.type == "diagnosis"), None)
    diagnosis_text = diagnosis_entity.name if diagnosis_entity else ""
    procedures_billed = [e.name for e in entities if e.type == "procedure" and e.name]

    return audit_icd_procedure_consistency(diagnosis_text, procedures_billed)
