"""Finding the clause an insurer cites in the person's own policy (plan item I5, ADR-066).

The use case behind ``POST /api/v1/bimanyay/policy-clause/find``: the policy's text is read from the uploaded file, or taken as it was
typed, and ``kadi.policy_document`` looks for the clause. The answer is words of the policy or "not found".

Privacy (zero document retention): the policy and its text live only in this call's memory. No database row, no file and no log line
carries the file name, its text, the reference or a quote; the log records the outcome and counts.
"""

import logging
from dataclasses import dataclass
from typing import List, Literal, Optional

from pydantic import BaseModel, Field
from starlette.concurrency import run_in_threadpool

from app.services.denial_letter import LOW_QUALITY_CONFIDENCE, OcrBusy, _mean_confidence, _source
from app.telemetry import claim_flow_metrics as flow
from kadi.ocr.ocr_parser import OCR_BUSY_MESSAGE, parse_document
from kadi.policy_document import PolicyClauseResult, PolicyPage, find_clause, pages_from_text

logger = logging.getLogger("arogyarakshak.policy_clause")

# About 250 full pages. What comes after is not read, and the answer says so.
MAX_POLICY_CHARS = 1_000_000
MAX_TYPED_POLICY_CHARS = 200_000
MAX_REFERENCE_CHARS = 300

CONFIRM_NOTICE = "These are words of the policy you gave us. Compare them with your own copy before you use them; nothing is used until you confirm it."


class PolicyClauseResponse(BaseModel):
    status: Literal["read", "partly_read", "unreadable"] = Field(
        ..., description="How much of the policy was read. With partly_read, a clause that was not found may stand on a page that was not read.")
    note: Optional[Literal["partial", "low_quality"]] = None
    pages_total: int = 0
    pages_read: int = 0
    result: Optional[PolicyClauseResult] = Field(None, description="Null when the policy was unreadable.")
    requires_confirmation: Literal[True] = True
    notice: str = CONFIRM_NOTICE


def _within_limit(pages: List[PolicyPage]) -> List[PolicyPage]:
    left, kept = MAX_POLICY_CHARS, []
    for page in pages:
        if len(page.text) > left:
            break
        left -= len(page.text)
        kept.append(page)
    return kept


async def _search(pages: List[PolicyPage], reference: str, *, total: int, read: int, low_quality: bool = False) -> PolicyClauseResponse:
    kept = _within_limit(pages)
    partial = read < total or len(kept) < len(pages)
    read = min(read, len(kept)) if len(kept) < len(pages) else read
    # Pattern matching over a whole policy: off the event loop.
    result = await run_in_threadpool(find_clause, kept, reference)
    logger.info("policy clause: status=%s reason=%s places=%d pages=%d/%d", result.status, result.reason, len(result.clauses), read, total)
    return PolicyClauseResponse(
        status="partly_read" if partial or low_quality else "read", note="partial" if partial else "low_quality" if low_quality else None,
        pages_total=total, pages_read=read, result=result)


async def find_in_text(policy_text: str, reference: str) -> PolicyClauseResponse:
    with flow.flow_span("bimanyay.policy_clause.find", source="typed"):
        pages = pages_from_text(policy_text)
        return await _search(pages, reference, total=len(pages), read=len(pages))


@dataclass(frozen=True)
class FilePages:
    pages: List[PolicyPage]
    total: int
    read: int
    low_quality: bool = False


async def pages_of_file(file_bytes: bytes, filename: str) -> FilePages:
    """The text of an uploaded paper, page by page; no pages when it could not be read. Nothing is kept."""
    parsed = await run_in_threadpool(parse_document, file_bytes=file_bytes, filename=filename)
    total = int(parsed.get("pages_total") or 0)
    if not parsed.get("extraction_ok"):
        if parsed.get("extraction_error") == OCR_BUSY_MESSAGE:
            raise OcrBusy
        return FilePages([], total, 0)
    texts = parsed.get("page_texts") or []
    if texts:
        pages, read = [PolicyPage(number, text) for number, text in enumerate(texts, start=1)], int(parsed.get("pages_read") or 0)
    else:
        pages = pages_from_text(parsed.get("full_text_content") or "")
        total = read = len(pages)
    confidence = _mean_confidence(parsed.get("ocr_segments"))
    return FilePages(pages, total, read, confidence is not None and confidence < LOW_QUALITY_CONFIDENCE)


async def find_in_file(file_bytes: bytes, filename: str, reference: str) -> PolicyClauseResponse:
    with flow.flow_span("bimanyay.policy_clause.find", source=_source(filename)):
        found = await pages_of_file(file_bytes, filename)
        if not found.pages:
            logger.info("policy clause: status=unreadable")
            return PolicyClauseResponse(status="unreadable", pages_total=found.total)
        return await _search(found.pages, reference, total=found.total, read=found.read, low_quality=found.low_quality)
