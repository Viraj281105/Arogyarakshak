"""Reading an insurer's rejection letter for the BimaNyay form (ADR-038, week plan task 2.5).

The use case behind ``POST /api/v1/bimanyay/denial-letter/read``: text is extracted from the uploaded
document, the rule-based reader (``kadi.denial_letter``) proposes the facts, and BimaNyay suggests a
denial category. Nothing here is stored.

Privacy (zero document retention): the file and its text live only in this call's memory. No database
row, no file and no log line carries the file name, its text, a quote or a value; the log records only
counts. Every proposal still has to be confirmed by the person before it reaches an appeal letter.
"""

import logging
from typing import Literal, Optional

from pydantic import BaseModel
from starlette.concurrency import run_in_threadpool

from app.config import settings
from bimanyay.categorise import CategorySuggestion, suggest_category
from kadi.denial_letter import DenialLetterFacts, FactState, fill_gaps, read_letter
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


class DenialLetterReadResponse(BaseModel):
    status: Literal["read", "partly_read", "unreadable"]
    message: Optional[str] = None
    facts: DenialLetterFacts
    category_suggestion: CategorySuggestion
    requires_confirmation: Literal[True] = True
    notice: str = CONFIRM_NOTICE


def _count(facts: DenialLetterFacts, state: FactState) -> int:
    return sum(1 for s in facts.states().values() if s is state)


async def read_denial_letter(file_bytes: bytes, filename: str) -> DenialLetterReadResponse:
    parsed = await run_in_threadpool(parse_document, file_bytes=file_bytes, filename=filename)
    if not parsed.get("extraction_ok"):
        if parsed.get("extraction_error") == OCR_BUSY_MESSAGE:
            raise OcrBusy
        logger.info("denial letter read: status=unreadable")
        return DenialLetterReadResponse(
            status="unreadable",
            message=UNREADABLE_MESSAGE,
            facts=DenialLetterFacts(),
            category_suggestion=CategorySuggestion(state="none"),
        )

    text = parsed.get("full_text_content") or ""
    partial = bool(parsed.get("partial")) or len(text) > MAX_LETTER_CHARS
    letter = text[:MAX_LETTER_CHARS]
    facts = read_letter(letter)
    completer = _model_completer()
    if completer is not None:
        # Blocking HTTP call: off the event loop.
        facts = await run_in_threadpool(fill_gaps, letter, facts, completer)
    suggestion = suggest_category(facts.stated_reason.value or "")
    logger.info(
        "denial letter read: status=%s found=%d unclear=%d",
        "partly_read" if partial else "read",
        _count(facts, FactState.FOUND),
        _count(facts, FactState.UNCLEAR),
    )
    return DenialLetterReadResponse(
        status="partly_read" if partial else "read",
        message=PARTIAL_MESSAGE if partial else None,
        facts=facts,
        category_suggestion=suggestion,
    )
