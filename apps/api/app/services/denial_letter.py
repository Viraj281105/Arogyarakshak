"""Reading an insurer's rejection letter for the BimaNyay form (ADR-038, week plan task 2.5).

The use case behind ``POST /api/v1/bimanyay/denial-letter/read``: text is extracted from the uploaded
document, the rule-based reader (``kadi.denial_letter``) proposes the facts, and BimaNyay suggests a
denial category. Nothing here is stored.

Privacy (zero document retention): the file and its text live only in this call's memory. No database
row, no file and no log line carries the file name, its text, a quote or a value; the log records only
counts. Every proposal still has to be confirmed by the person before it reaches an appeal letter.
"""

import logging
from typing import List, Literal, Optional

from pydantic import BaseModel
from starlette.concurrency import run_in_threadpool

import os

from app.config import settings
from app.telemetry import claim_flow_metrics as flow
from bimanyay.categorise import CategorySuggestion, suggest_category
from kadi.denial_letter import DenialLetterFacts, FactState, LetterAnswers, fill_gaps, read_answers, read_letter, reason_options
from kadi.llm import LlmRequest, PromptVersion, ResilientLlmClient, register_prompt_version
from kadi.ocr.ocr_parser import OCR_BUSY_MESSAGE, parse_document

logger = logging.getLogger("arogyarakshak.denial_letter")

# A rejection letter is one to three pages; more text than this is not a letter.
MAX_LETTER_CHARS = 20_000

ALLOWED_LETTER_EXTENSIONS = frozenset({".pdf", ".png", ".jpg", ".jpeg", ".webp", ".bmp", ".txt"})

CONFIRM_NOTICE = (
    "These are what the rules read from your letter. Check each one against the letter and "
    "correct it; nothing is used in an appeal until you confirm it."
)
UNREADABLE_MESSAGE = (
    "We could not read text from this document. Try a clearer photo or a text PDF, "
    "or type the details in by hand."
)
PARTIAL_MESSAGE = "Only part of this document could be read, so some facts may be missing."
LOW_QUALITY_MESSAGE = (
    "This photo was hard to read, so what we found may be wrong or incomplete. Check every value against "
    "your letter, or take a clearer photo in good light."
)
# Said when the Hindi/Marathi second pass ran and the photo still could not be read well, and when it did not run
# (switched off or its weights missing) and the first reading was garbage, which is what a Devanagari letter looks
# like to the English reader. Plain words; the web and mobile apps show their own translated copy keyed on `note`.
SCRIPT_TRIED_MESSAGE = (
    "We read this photo in English and again as Hindi and Marathi, and still could not read it well. Photograph one "
    "page flat, in good light, close enough to fill the frame, or type the details in by hand."
)
SCRIPT_NOT_ENABLED_MESSAGE = (
    "We could not read this photo. If the letter is in Hindi or Marathi, this reader is not set up for those "
    "languages here yet. Try a clearer photo, or type the details in by hand."
)
# Mean engine confidence below which a photographed letter is flagged; below the second figure and with no
# fact found at all, it is treated as unreadable instead of showing an empty "read" result.
LOW_QUALITY_CONFIDENCE = 0.55
UNREADABLE_CONFIDENCE = 0.35


_PROMPT = register_prompt_version(PromptVersion("kadi.denial_letter", "1"))


def _model_completer():
    """The optional model pass's ``(system, prompt) -> text`` callable, or None when it is switched off
    (DENIAL_LETTER_LLM_ENABLED) or there is no GROQ_API_KEY. The rules alone then answer."""
    if not (settings.denial_letter_llm_enabled and settings.groq_api_key):
        return None

    def complete(system: str, prompt: str) -> str:
        request = LlmRequest(system=system, prompt=prompt, kind="kadi.denial_letter", prompt_version=_PROMPT, max_tokens=700)
        return ResilientLlmClient(api_key=settings.groq_api_key, model=settings.groq_model).complete(request).text

    return complete


class OcrBusy(Exception):
    """The OCR engine is occupied by another document; the caller should try again shortly."""


class ReasonOption(BaseModel):
    """One sentence of the letter that may be the insurer's reason, and the rejection type that sentence points to."""

    text: str
    category_suggestion: CategorySuggestion


class DenialLetterReadResponse(BaseModel):
    status: Literal["read", "partly_read", "unreadable"]
    message: Optional[str] = None
    # Why the reading is poor, for the apps to word in the person's language: "partial" (some pages were not read),
    # "low_quality" (hard to read), "script_tried" (Hindi and Marathi were tried as well and it is still poor),
    # "script_not_enabled" (garbage, and the Hindi/Marathi pass did not run). None when nothing needs saying.
    note: Optional[Literal["partial", "low_quality", "script_tried", "script_not_enabled"]] = None
    facts: DenialLetterFacts
    category_suggestion: CategorySuggestion
    # Up to three sentences to pick the reason from, most likely first. ``facts.stated_reason`` is still the one
    # the reader would name, or not; with two or more options the apps ask instead of showing that one.
    reason_options: List[ReasonOption] = []
    # Answers the letter seems to give to the questions the rules ask, each with its sentence. The apps show only those the
    # agreed type needs, and send one only after the person says it is right (ADR-059).
    answers: LetterAnswers = LetterAnswers()
    requires_confirmation: Literal[True] = True
    notice: str = CONFIRM_NOTICE


def _mean_confidence(segments) -> Optional[float]:
    values = [float(seg["confidence"]) for seg in segments or [] if isinstance(seg, dict) and "confidence" in seg]
    return sum(values) / len(values) if values else None


def _poor_photo_note(second_pass: Optional[str]) -> Literal["low_quality", "script_tried", "script_not_enabled"]:
    if second_pass == "ran":
        return "script_tried"
    if second_pass in ("off", "unavailable"):
        return "script_not_enabled"
    return "low_quality"


_NOTE_MESSAGES = {
    "partial": PARTIAL_MESSAGE,
    "low_quality": LOW_QUALITY_MESSAGE,
    "script_tried": SCRIPT_TRIED_MESSAGE,
    "script_not_enabled": SCRIPT_NOT_ENABLED_MESSAGE,
}


def _unreadable(note: Optional[str] = None) -> "DenialLetterReadResponse":
    """Nothing could be read. Only the script notes change the wording: for any other cause the plain message stands."""
    named = note if note in ("script_tried", "script_not_enabled") else None
    return DenialLetterReadResponse(
        status="unreadable",
        message=_NOTE_MESSAGES[named] if named else UNREADABLE_MESSAGE,
        note=named,
        facts=DenialLetterFacts(),
        category_suggestion=CategorySuggestion(state="none"),
    )


def _reason_options(letter: str, facts: DenialLetterFacts) -> List[ReasonOption]:
    texts = reason_options(letter)
    named = facts.stated_reason.value
    if named and named not in texts:  # the reader's own pick, or the optional model's, is always on the list
        texts = [*texts[:2], named]
    return [ReasonOption(text=t, category_suggestion=suggest_category(t)) for t in texts]


def _source(filename: str) -> str:
    ext = os.path.splitext(filename or "")[1].lower()
    return "pdf" if ext == ".pdf" else "text" if ext == ".txt" else "image"


def _count(facts: DenialLetterFacts, state: FactState) -> int:
    return sum(1 for s in facts.states().values() if s is state)


async def read_denial_letter(file_bytes: bytes, filename: str) -> DenialLetterReadResponse:
    source = _source(filename)
    with flow.flow_span("bimanyay.denial_letter.read", source=source) as span:
        result = await _read_denial_letter(file_bytes, filename, source)
        if span is not None:
            span.set_attribute("arogya.status", result.status)
        return result


async def _read_denial_letter(file_bytes: bytes, filename: str, source: str) -> DenialLetterReadResponse:
    parsed = await run_in_threadpool(parse_document, file_bytes=file_bytes, filename=filename)
    if not parsed.get("extraction_ok"):
        if parsed.get("extraction_error") == OCR_BUSY_MESSAGE:
            flow.record_letter_read("busy", source)
            raise OcrBusy
        flow.record_letter_read("unreadable", source, quality="refused" if source == "image" else None)
        logger.info("denial letter read: status=unreadable")
        return _unreadable(_poor_photo_note(parsed.get("ocr_second_pass")) if source == "image" else None)

    text = parsed.get("full_text_content") or ""
    partial = bool(parsed.get("partial")) or len(text) > MAX_LETTER_CHARS
    letter = text[:MAX_LETTER_CHARS]
    facts = read_letter(letter)
    completer = _model_completer()
    if completer is not None:
        # Blocking HTTP call: off the event loop.
        facts = await run_in_threadpool(fill_gaps, letter, facts, completer)
    suggestion = suggest_category(facts.stated_reason.value or "")
    confidence = _mean_confidence(parsed.get("ocr_segments"))
    found = _count(facts, FactState.FOUND)
    if confidence is not None and confidence < UNREADABLE_CONFIDENCE and found == 0:
        flow.record_letter_read("unreadable", source, quality="refused", confidence=confidence)
        logger.info("denial letter read: status=unreadable found=0")
        return _unreadable(_poor_photo_note(parsed.get("ocr_second_pass")))
    low_quality = confidence is not None and confidence < LOW_QUALITY_CONFIDENCE
    status = "partly_read" if (partial or low_quality) else "read"
    note = "partial" if partial else (_poor_photo_note(parsed.get("ocr_second_pass")) if low_quality else None)
    message = _NOTE_MESSAGES[note] if note else None
    quality = "not_ocr" if confidence is None else ("low" if low_quality else "clear")
    flow.record_letter_read(status, source, states=facts.states(), quality=quality, confidence=confidence)
    logger.info("denial letter read: status=%s found=%d unclear=%d", status, found, _count(facts, FactState.UNCLEAR))
    return DenialLetterReadResponse(
        status=status, message=message, note=note, facts=facts, category_suggestion=suggestion,
        reason_options=_reason_options(letter, facts), answers=read_answers(letter))
