"""Reading a photo of a medicine strip or of a printed prescription for the bill check (plan item M4, ADR-078).

The use case behind ``POST /api/v1/dawacheck/medicines/read``. Kadi reads the words (``kadi.medicine_pack``, ``kadi.case_documents``)
and DawaCheck puts them in the fields of a bill line. Nothing is compared here: the person confirms name, strength and price first.

Privacy (zero document retention): the photo, its text and the result live only in this call's memory. No database row, no file and no
log line carries the file name, its text or a value; the log records the kind of photo and counts.
"""

import logging
from enum import Enum
from typing import List, Literal, Optional, Tuple

from pydantic import BaseModel, Field
from starlette.concurrency import run_in_threadpool

from app.services.case_papers import within_limit
from app.services.denial_letter import OcrBusy, _source  # noqa: F401 - the route answers OcrBusy
from app.services.policy_clause import pages_of_file
from app.telemetry import claim_flow_metrics as flow
from dawacheck.bill_check import MedicineLine
from dawacheck.photo_line import line_from_photo
from kadi.case_documents import DocumentType, read_document
from kadi.medicine_pack import read_pack
from kadi.policy_document import PolicyPage

logger = logging.getLogger("arogyarakshak.medicine_photo")

MAX_CHARS = 50_000

CONFIRM_NOTICE = "These are words of your photo. Compare the name, the strength and the price with the pack or the prescription; nothing is compared until you confirm them."


class PhotoKind(str, Enum):
    PACK = "pack"
    PRESCRIPTION = "prescription"


class MedicineFromPhoto(BaseModel):
    """A bill line to correct. The words show where a value was read; the choices are readings that do not agree."""

    line: MedicineLine = Field(..., description="What was read. An empty name was not read; whatever is null has to be filled in by the person.")
    name_words: Optional[str] = None
    strength_words: Optional[str] = None
    price_words: Optional[str] = Field(None, description="The printed price is the most the pack may cost, not what was paid.")
    strength_choices: List[str] = []
    price_choices: List[str] = []


class MedicinePhotoResponse(BaseModel):
    status: Literal["read", "partly_read", "unreadable"]
    note: Optional[Literal["partial", "low_quality"]] = None
    pages_total: int = 0
    pages_read: int = 0
    medicines: List[MedicineFromPhoto] = []
    unread: List[str] = Field([], description="Lines about a medicine that were not read for certain, and medicines to stop, as printed.")
    more_lines: int = Field(0, description="Lines of a prescription beyond the limit that are not listed.")
    several: bool = Field(False, description="The photo shows more than one pack. None was chosen.")
    requires_confirmation: Literal[True] = True
    notice: str = CONFIRM_NOTICE


def _pack(pages: List[PolicyPage]) -> Tuple[List[MedicineFromPhoto], List[str], int, bool]:
    read = read_pack("\n".join(page.text for page in pages))
    if read.several or not any(f.value or f.candidates for f in (read.name, read.strength, read.contents, read.price)):
        return [], read.unread, 0, read.several
    return [MedicineFromPhoto(
        line=line_from_photo(read.name.value, read.strength.value, read.form_words, read.contents.value, read.price.value),
        name_words=read.name.quote, strength_words=read.strength.quote, price_words=read.price.quote,
        strength_choices=read.strength.candidates, price_choices=read.price.candidates)], read.unread, 0, False


def _prescription(pages: List[PolicyPage]) -> Tuple[List[MedicineFromPhoto], List[str], int, bool]:
    read = read_document(DocumentType.PRESCRIPTION, pages)
    medicines = [
        MedicineFromPhoto(
            line=line_from_photo(line.name, line.strength, [line.form] if line.form else [], None, None),
            name_words=line.text, strength_words=line.text if line.strength else None)
        for line in read.lines if line.kind == "medicine"]
    return medicines, [line.text for line in read.lines if line.kind == "unread"], read.more_lines, False


async def read_medicine_photo(kind: PhotoKind, file_bytes: bytes, filename: str) -> MedicinePhotoResponse:
    with flow.flow_span("dawacheck.medicine_photo.read", source=_source(filename)):
        found = await pages_of_file(file_bytes, filename)
        pages = within_limit(found.pages, MAX_CHARS)
        if not any(page.text.strip() for page in pages):
            logger.info("medicine photo: kind=%s status=unreadable", kind.value)
            return MedicinePhotoResponse(status="unreadable", pages_total=found.total)
        # Pattern matching: off the event loop.
        medicines, unread, more, several = await run_in_threadpool(_pack if kind is PhotoKind.PACK else _prescription, pages)
        read = min(found.read, len(pages))
        partial = read < found.total
        logger.info("medicine photo: kind=%s medicines=%d unread=%d several=%s pages=%d/%d", kind.value, len(medicines), len(unread), several, read, found.total)
        return MedicinePhotoResponse(
            status="partly_read" if partial or found.low_quality else "read", note="partial" if partial else "low_quality" if found.low_quality else None,
            pages_total=found.total, pages_read=read, medicines=medicines, unread=unread, more_lines=more, several=several)
