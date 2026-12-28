"""
The DaaviSetu information sheet of a case: use cases (ADR-018, ADR-069).

What the case holds is only proposed; a value is on the sheet because the person typed it or said yes to it. Every sheet
that leaves the server has been read back first. The Claim Pack uses the same functions, so it cannot hand out another one.
"""

import logging
from typing import Dict, List, Mapping, Optional, Sequence

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from daavisetu.generator import ClaimData, ClaimPackage, generate_claim_package
from daavisetu.sheet_progress import SHEET_FIELDS, Proposal, SheetProgress, propose, sheet_progress
from daavisetu.sheet_readback import SheetCheckFailed, SheetProblem, checked_sheet

from app.daavisetu_playbooks import case_evidence
from app.models import DaaviSetuClaim, KadiCase
from app.services import claim_facts
from app.services.case_context import load_case_entities

logger = logging.getLogger("arogyarakshak.services.daavisetu_claims")

# Rows from before ADR-069 may hold values the server filled in by itself. They have another status and are not printed.
CONFIRMED = "confirmed"

_FIELD_WORDS = {
    "patient_name": "patient name", "policy_number": "policy number", "hospital_name": "hospital", "diagnosis": "diagnosis",
    "treatment_plan": "treatment", "estimated_cost": "estimated cost", "sum_insured": "sum insured",
}
_REASON_WORDS = {
    "cannot_be_printed": "has letters or signs this PDF cannot print",
    "too_long": "is too long for the sheet",
    "not_found": "did not come out as you entered it",
    "cut_off": "does not fit in its box",
}


class SheetNotComplete(Exception):
    """A field is empty, or its value is only proposed."""

    def __init__(self, progress: SheetProgress) -> None:
        super().__init__()
        self.missing: List[str] = [f.field for f in progress.fields if f.state == "missing"]
        self.unconfirmed: List[str] = [f.field for f in progress.fields if f.state == "waiting"]
        parts = ["The sheet was not made."]
        if self.unconfirmed:
            words = ", ".join(_FIELD_WORDS[f] for f in self.unconfirmed)
            parts.append(f"Found in your case but not confirmed by you: {words}. Confirm or type each one.")
        if self.missing:
            parts.append("Type what is missing. The hospital can tell you the diagnosis, the treatment and the cost.")
        self.message = " ".join(parts)


class NoSheet(Exception):
    pass


class SheetNotConfirmed(Exception):
    """Made before every value had to be confirmed."""


def failed_message(problems: Sequence[SheetProblem]) -> str:
    """Names the fields, never their values."""
    return "The PDF was not made. " + " ".join(f"The {_FIELD_WORDS[p.field]} {_REASON_WORDS[p.reason]}." for p in problems)


def claim_data_from_record(claim_record: DaaviSetuClaim) -> ClaimData:
    return ClaimData(
        policy_number=claim_record.policy_number,
        patient_name=claim_record.patient_name,
        hospital_name=claim_record.hospital_name,
        diagnosis=claim_record.diagnosis,
        estimated_cost=claim_record.estimated_cost,
        treatment_plan=claim_record.treatment_plan,
        sum_insured=claim_record.sum_insured,
    )


# Former private name, kept for existing importers.
_claim_data_from_record = claim_data_from_record


async def stored_sheet(db: AsyncSession, case_id: str) -> Optional[DaaviSetuClaim]:
    return (await db.execute(select(DaaviSetuClaim).where(DaaviSetuClaim.case_id == case_id))).scalar_one_or_none()


async def confirmed_sheet(db: AsyncSession, case_id: str) -> Optional[DaaviSetuClaim]:
    record = await stored_sheet(db, case_id)
    return record if record is not None and record.status == CONFIRMED else None


async def sheet_to_print(db: AsyncSession, case_id: str) -> DaaviSetuClaim:
    record = await stored_sheet(db, case_id)
    if record is None:
        raise NoSheet()
    if record.status != CONFIRMED:
        raise SheetNotConfirmed()
    return record


def sheet_pdf(record: DaaviSetuClaim) -> bytes:
    """The stored sheet, read back. Raises SheetCheckFailed."""
    return checked_sheet(record.id, claim_data_from_record(record))


async def _proposals(db: AsyncSession, case: KadiCase) -> Dict[str, List[Proposal]]:
    facts = {f["key"]: f["value"] for f in await claim_facts.list_facts(db, case.id)}
    entities = await load_case_entities(db, case.id, module="daavisetu", context="entities")
    return propose(facts, case_evidence(entities, case.total_charged or 0.0))


async def progress_of(db: AsyncSession, case: KadiCase) -> SheetProgress:
    """How far the sheet is: the values the person confirmed for it, and what the case can propose for the rest."""
    record = await confirmed_sheet(db, case.id)
    entered = {name: _text(getattr(record, name)) for name in SHEET_FIELDS} if record else {}
    left = [name for name, value in entered.items() if not value]
    return sheet_progress(entered, await _proposals(db, case), left)


def _text(value: object) -> str:
    if value is None:
        return ""
    return f"{value:.2f}".removesuffix(".00") if isinstance(value, float) else str(value)


async def submit_sheet(
    db: AsyncSession, case: KadiCase, entered: Mapping[str, object], left_for_hospital: Sequence[str], sum_insured: Optional[float]
) -> ClaimPackage:
    """Stores the sheet the person confirmed. Raises SheetNotComplete or SheetCheckFailed, and then stores nothing. Commits."""
    values = {name: entered.get(name) or None for name in SHEET_FIELDS}
    progress = sheet_progress({n: _text(v) for n, v in values.items()}, await _proposals(db, case), left_for_hospital)
    if not progress.ready:
        raise SheetNotComplete(progress)
    data = ClaimData(**{n: v if v is not None or n == "estimated_cost" else "" for n, v in values.items()}, sum_insured=sum_insured)
    package = generate_claim_package(case_id=case.id, claim_input=data)
    checked_sheet(package.claim_id, data)
    case_id = case.id

    def apply(record: DaaviSetuClaim) -> None:
        for name in SHEET_FIELDS:
            setattr(record, name, getattr(data, name))
        record.sum_insured = data.sum_insured
        record.status = CONFIRMED

    record = await stored_sheet(db, case_id)
    if record is None:
        record = DaaviSetuClaim(id=package.claim_id, case_id=case_id)
        db.add(record)
    apply(record)
    try:
        await db.commit()
    except IntegrityError:
        # Two submissions of the same sheet raced (a double tap, a retry): the other one inserted the row first
        # (unique case_id). Found by the load run. Keep the later submission's values on that row.
        await db.rollback()
        record = await stored_sheet(db, case_id)
        if record is None:
            raise
        apply(record)
        await db.commit()
    logger.info("[DaaviSetu] Persisted claim %s for case %s", record.id, case_id)
    return package


__all__ = [
    "CONFIRMED", "NoSheet", "SheetCheckFailed", "SheetNotComplete", "SheetNotConfirmed", "claim_data_from_record",
    "confirmed_sheet", "failed_message", "progress_of", "sheet_pdf", "sheet_to_print", "submit_sheet",
]
