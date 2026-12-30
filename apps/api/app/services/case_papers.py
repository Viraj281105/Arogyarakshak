"""Reading a policy schedule, a discharge summary or a printed prescription for a case (plan item K4, ADR-077).

The use case behind ``POST /api/v1/kadi/cases/{case_id}/papers/read``. ``kadi.case_documents`` reads the paper by rules; this module adds
what the case already holds, so that a difference is named. The person confirms each value, and only then does the web save it through
the claim record (ADR-041).

Privacy (zero document retention): the paper, its text and the result live only in this call's memory. No database row, no file and no
log line carries the file name, its text or a value; the log records the type of paper and counts.
"""

import logging
from typing import Dict, List, Literal, Optional

from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.concurrency import run_in_threadpool

from app.models import KadiCase
from app.services.claim_facts import list_facts
from app.services.denial_letter import OcrBusy, _source  # noqa: F401 - the route answers OcrBusy
from app.services.policy_clause import FilePages, pages_of_file
from app.telemetry import claim_flow_metrics as flow
from kadi.case_documents import CaseRecord, Disagreement, DocumentReading, DocumentType, disagreements, read_document
from kadi.claim_facts import FactKey
from kadi.denial_letter.models import FactState
from kadi.policy_document import PolicyPage, pages_from_text

logger = logging.getLogger("arogyarakshak.case_papers")

MAX_TYPED_PAPER_CHARS = 50_000
# A policy file holds the whole wording around its schedule; the other two are a few pages.
MAX_CHARS = {DocumentType.POLICY_SCHEDULE: 600_000, DocumentType.DISCHARGE_SUMMARY: 100_000, DocumentType.PRESCRIPTION: 50_000}

CONFIRM_NOTICE = "These are words of the paper you gave us. Compare each one with your paper; nothing is kept until you confirm it."


class PaperReadResponse(BaseModel):
    status: Literal["read", "partly_read", "unreadable"] = Field(
        ..., description="How much of the paper was read. With partly_read, a value that was not found may stand on a part that was not read.")
    note: Optional[Literal["partial", "low_quality"]] = None
    pages_total: int = 0
    pages_read: int = 0
    reading: Optional[DocumentReading] = Field(None, description="Null when the paper was unreadable.")
    disagreements: List[Disagreement] = Field([], description="Where the paper contradicts itself or the confirmed facts of the case. Neither side is called wrong.")
    requires_confirmation: Literal[True] = True
    notice: str = CONFIRM_NOTICE


async def _record(db: AsyncSession, case: KadiCase) -> Optional[CaseRecord]:
    """The confirmed facts, and the dates of the stay that an imported health record gave. None without the case's consent."""
    if not case.consent_opt_in:
        return None
    facts: Dict[str, str] = {row["key"]: row["value"] for row in await list_facts(db, case.id)}
    for key, day in ((FactKey.ADMISSION_DATE, case.date_admission), (FactKey.DISCHARGE_DATE, case.date_discharge)):
        if day:
            facts.setdefault(key.value, day.date().isoformat())
    return CaseRecord(facts)


def within_limit(pages: List[PolicyPage], limit: int) -> List[PolicyPage]:
    kept: List[PolicyPage] = []
    for page in pages:
        limit -= len(page.text)
        if limit < 0:
            break
        kept.append(page)
    return kept


async def _read(db: AsyncSession, case: KadiCase, kind: DocumentType, found: FilePages) -> PaperReadResponse:
    pages = within_limit(found.pages, MAX_CHARS[kind])
    read = min(found.read, len(pages))
    if not any(page.text.strip() for page in pages):
        logger.info("case paper: type=%s status=unreadable", kind.value)
        return PaperReadResponse(status="unreadable", pages_total=found.total)
    reading = await run_in_threadpool(read_document, kind, pages)  # pattern matching: off the event loop
    partial = read < found.total
    logger.info(
        "case paper: type=%s found=%d unclear=%d lines=%d pages=%d/%d", kind.value, reading.count(FactState.FOUND),
        reading.count(FactState.UNCLEAR), len(reading.lines), read, found.total)
    return PaperReadResponse(
        status="partly_read" if partial or found.low_quality else "read", note="partial" if partial else "low_quality" if found.low_quality else None,
        pages_total=found.total, pages_read=read, reading=reading, disagreements=disagreements(reading, await _record(db, case)))


async def read_typed_paper(db: AsyncSession, case: KadiCase, kind: DocumentType, text: str) -> PaperReadResponse:
    with flow.flow_span("kadi.case_paper.read", source="typed"):
        pages = pages_from_text(text)
        return await _read(db, case, kind, FilePages(pages, len(pages), len(pages)))


async def read_paper_file(db: AsyncSession, case: KadiCase, kind: DocumentType, file_bytes: bytes, filename: str) -> PaperReadResponse:
    with flow.flow_span("kadi.case_paper.read", source=_source(filename)):
        return await _read(db, case, kind, await pages_of_file(file_bytes, filename))
