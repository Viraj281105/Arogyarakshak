"""One call that reads a document of the type the person named (ADR-077). Rules only: no model, no network, nothing kept."""

from typing import Dict, List, Sequence

from kadi.case_documents.discharge_summary import read_discharge_summary
from kadi.case_documents.models import FACT_KEYS, FIELDS, KINDS, DocumentField, DocumentReading, DocumentType
from kadi.case_documents.policy_schedule import labels_on, read_policy_schedule
from kadi.case_documents.prescription import read_prescription
from kadi.denial_letter.fields import normalise_digits
from kadi.denial_letter.models import LetterFact, quote_appears_in
from kadi.policy_document.pages import PolicyPage

MAX_LINES = 60
_MOST_SCHEDULE_PAGES = 4
_FEW_PAGES = 2
_LEAST_LABELS = 3

_READERS = {
    DocumentType.POLICY_SCHEDULE: read_policy_schedule,
    DocumentType.DISCHARGE_SUMMARY: read_discharge_summary,
    DocumentType.PRESCRIPTION: read_prescription,
}


def schedule_pages(pages: Sequence[PolicyPage]) -> List[PolicyPage]:
    """The pages that look like the schedule. The wording around them states rules for everybody, not this person's values."""
    if len(pages) <= _FEW_PAGES:
        return list(pages)
    scores = [labels_on(normalise_digits(page.text)) for page in pages]
    best = max(scores)
    if best < _LEAST_LABELS:
        return []
    likely = sorted(range(len(pages)), key=lambda k: (-scores[k], k))[:_MOST_SCHEDULE_PAGES]
    return [pages[k] for k in sorted(likely) if scores[k] >= max(_LEAST_LABELS, best / 2)]


def _page_of(words: str, pages: Sequence[PolicyPage]) -> "int | None":
    return next((page.number for page in pages if page.number is not None and quote_appears_in(words, page.text)), None)


def read_document(document_type: DocumentType, pages: Sequence[PolicyPage]) -> DocumentReading:
    """Every field of the type, found or not, and the lines. A value whose words are not in the document is dropped."""
    used = schedule_pages(pages) if document_type is DocumentType.POLICY_SCHEDULE else list(pages)
    original = "\n\n".join(page.text for page in used)
    facts, lines = _READERS[document_type](normalise_digits(original), original)
    return DocumentReading(
        document_type=document_type,
        fields=[_field(name, facts, original, used) for name in FIELDS[document_type]],
        lines=[line.model_copy(update={"page": _page_of(line.text, used)}) for line in lines[:MAX_LINES]],
        more_lines=max(0, len(lines) - MAX_LINES),
    )


def _field(name: str, facts: Dict[str, LetterFact], original: str, pages: Sequence[PolicyPage]) -> DocumentField:
    fact = facts.get(name, LetterFact.not_found())
    if fact.quote and not quote_appears_in(fact.quote, original):
        fact = LetterFact.not_found()
    return DocumentField(
        name=name, kind=KINDS.get(name, "text"), fact=fact, page=_page_of(fact.quote, pages) if fact.quote else None, fact_key=FACT_KEYS.get(name))


