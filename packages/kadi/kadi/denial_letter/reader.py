"""One call that reads every fact the rules can read from a rejection letter (ADR-038)."""

from kadi.denial_letter.fields import read_fields
from kadi.denial_letter.models import DenialLetterFacts
from kadi.denial_letter.reason import read_reason_and_clause


def read_letter(letter_text: str) -> DenialLetterFacts:
    """Identifiers, date, amounts, stated reason and clause. The insurer name is not read by rules yet."""
    facts = read_fields(letter_text)
    return facts.model_copy(update=read_reason_and_clause(letter_text))
