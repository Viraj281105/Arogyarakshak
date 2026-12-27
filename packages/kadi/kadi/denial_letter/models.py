"""
Facts read from an insurer's rejection letter (ADR-038).

Every fact is a ``LetterFact``: a value, the exact text it was read from, and a state.
The person confirms each one before it reaches an appeal letter; this module only
describes what was read. Rules enforced here, not left to each extractor:

  * ``found``     -> a value AND the quoted letter text it came from;
  * ``not_found`` -> no value, no quote (the letter does not say it, or it could not be read);
  * ``unclear``   -> no value, and two or more candidates for the person to choose from.

Nothing is guessed: an extractor that is unsure returns ``unclear`` or ``not_found``,
never its best guess as ``found``. ``quote_appears_in`` lets a caller discard any
``found`` fact whose quote is not actually in the letter text (for example a value
invented by a language model).

The letter text itself is never stored (zero document retention): these objects hold
only short quotes and values, and are returned to the person, not persisted.
"""

import re
from enum import Enum
from typing import Dict, List, Literal, Optional, Tuple

from pydantic import BaseModel, Field, model_validator

MAX_QUOTE_CHARS = 400
MIN_CANDIDATES = 2


class FactState(str, Enum):
    FOUND = "found"
    NOT_FOUND = "not_found"
    UNCLEAR = "unclear"


class LetterFact(BaseModel):
    """One fact from the letter: a value, where it came from, and how sure we are."""

    state: FactState = FactState.NOT_FOUND
    # Canonical form: ISO date (YYYY-MM-DD), amount as plain digits with an optional
    # decimal point ("125000.50"), text as written.
    value: Optional[str] = None
    # The exact words in the letter this value was read from.
    quote: Optional[str] = Field(default=None, max_length=MAX_QUOTE_CHARS)
    # Only for ``unclear``: the readings the person can choose between.
    candidates: List[str] = Field(default_factory=list)
    # Who proposed it: the rule-based reader, or an optional language-model pass (model_pass.py).
    # A model-proposed value is still only a span of the letter, checked against the letter text.
    source: Literal["rules", "model"] = "rules"

    @model_validator(mode="after")
    def _state_matches_content(self) -> "LetterFact":
        has_value = bool(self.value and self.value.strip())
        has_quote = bool(self.quote and self.quote.strip())
        if self.state is FactState.FOUND:
            if not (has_value and has_quote):
                raise ValueError("a found fact needs both a value and the quoted letter text")
            if self.candidates:
                raise ValueError("a found fact has no candidates")
        elif self.state is FactState.NOT_FOUND:
            if has_value or has_quote or self.candidates:
                raise ValueError("a not_found fact carries no value, quote or candidates")
        else:  # UNCLEAR
            if has_value:
                raise ValueError("an unclear fact carries no value; the person chooses from the candidates")
            if len({c.strip() for c in self.candidates if c.strip()}) < MIN_CANDIDATES:
                raise ValueError("an unclear fact needs at least two different candidates")
        return self

    @classmethod
    def found(cls, value: str, quote: str) -> "LetterFact":
        return cls(state=FactState.FOUND, value=value, quote=quote)

    @classmethod
    def not_found(cls) -> "LetterFact":
        return cls(state=FactState.NOT_FOUND)

    @classmethod
    def unclear(cls, candidates: List[str]) -> "LetterFact":
        return cls(state=FactState.UNCLEAR, candidates=candidates)


class DenialLetterFacts(BaseModel):
    """What was read from one rejection letter. Every field defaults to ``not_found``."""

    insurer_name: LetterFact = Field(default_factory=LetterFact.not_found)
    policy_number: LetterFact = Field(default_factory=LetterFact.not_found)
    claim_number: LetterFact = Field(default_factory=LetterFact.not_found)
    letter_date: LetterFact = Field(default_factory=LetterFact.not_found)
    claimed_amount: LetterFact = Field(default_factory=LetterFact.not_found)
    paid_amount: LetterFact = Field(default_factory=LetterFact.not_found)
    denied_amount: LetterFact = Field(default_factory=LetterFact.not_found)
    stated_reason: LetterFact = Field(default_factory=LetterFact.not_found)
    clause_cited: LetterFact = Field(default_factory=LetterFact.not_found)

    def states(self) -> dict:
        """Field name -> state, for a client that shows found / unclear / missing."""
        return {name: getattr(self, name).state for name in type(self).model_fields}


class LetterAnswers(BaseModel):
    """Answers the letter gives to questions the denial rules ask (ADR-059). Proposals: found or not_found, never unclear.
    Values are those of ``kadi.claim_facts``; a "NO" is never proposed."""

    waiting_period_kind: LetterFact = Field(default_factory=LetterFact.not_found)
    policy_limit_kind: LetterFact = Field(default_factory=LetterFact.not_found)
    policy_limit_value: LetterFact = Field(default_factory=LetterFact.not_found)
    missing_papers_from_hospital: LetterFact = Field(default_factory=LetterFact.not_found)
    fraud_alleged: LetterFact = Field(default_factory=LetterFact.not_found)


def quote_from(original: str, start: int, end: int) -> str:
    return original[start:end].strip()[:MAX_QUOTE_CHARS]


def fact_from(candidates: List[Tuple[str, str]]) -> LetterFact:
    """(value, quote) readings in order of appearance -> found / unclear / not_found."""
    seen: Dict[str, str] = {}
    for value, quote in candidates:
        seen.setdefault(value, quote)
    if not seen:
        return LetterFact.not_found()
    if len(seen) == 1:
        value, quote = next(iter(seen.items()))
        return LetterFact.found(value, quote)
    return LetterFact.unclear(list(seen))


def _squash(text: str) -> str:
    """Compare text ignoring case and runs of whitespace (OCR line breaks differ)."""
    return re.sub(r"\s+", " ", text).strip().casefold()


def quote_appears_in(quote: str, letter_text: str) -> bool:
    """True if the quoted words really occur in the letter text."""
    q = _squash(quote)
    return bool(q) and q in _squash(letter_text)
