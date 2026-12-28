"""
The insurer's stated reason and the policy clause it cites (ADR-038, task 2.2; ADR-064).

The reason is the insurer's own sentence, returned as an exact quote, never a paraphrase and never a category (suggesting a
category is ``bimanyay.categorise``, task 2.4, and the person confirms it). ``reason_rank`` scores the sentences. One is named
only when it gives a reason by itself and is clearly ahead of the next; close calls are ``unclear``, with the best sentences as
candidates; a letter with nothing that states a reason gives ``not_found``.

The clause is a reference as the letter writes it ("Clause 2.21", "अपवर्जन खंड ७.४ (दंत उपचार)"). Two different references are
``unclear``. The rules never infer a clause from the reason.
"""

from typing import Dict

from kadi.denial_letter.clause import clause_cited
from kadi.denial_letter.fields import normalise_digits
from kadi.denial_letter.models import MAX_QUOTE_CHARS, LetterFact
from kadi.denial_letter.reason_lexicon import reason_kinds
from kadi.denial_letter.reason_rank import MIN_LEAD, MIN_SCORE, ranked_sentences

__all__ = ["clause_cited", "read_reason_and_clause", "reason_kinds", "stated_reason"]


def stated_reason(original: str) -> LetterFact:
    ranked = ranked_sentences(original)
    good = [s for s in ranked if s.gives_reason and s.score >= MIN_SCORE]
    if not good:
        # Sentences that only cite a clause or point at a list: which one is the reason would be a guess.
        citing = list(dict.fromkeys(s.text[:MAX_QUOTE_CHARS] for s in ranked if not s.gives_reason))
        return LetterFact.unclear(citing[:3]) if len(citing) > 1 else LetterFact.not_found()
    if len(good) == 1 or good[0].score - good[1].score >= MIN_LEAD:
        quote = original[good[0].start : good[0].end].strip()[:MAX_QUOTE_CHARS]
        return LetterFact.found(" ".join(quote.split()), quote)
    texts = list(dict.fromkeys(s.text[:MAX_QUOTE_CHARS] for s in good))
    if len(texts) == 1:
        quote = original[good[0].start : good[0].end].strip()[:MAX_QUOTE_CHARS]
        return LetterFact.found(texts[0], quote)
    return LetterFact.unclear(texts[:3])


def read_reason_and_clause(letter_text: str) -> Dict[str, LetterFact]:
    return {
        "stated_reason": stated_reason(letter_text),
        "clause_cited": clause_cited(normalise_digits(letter_text), letter_text),
    }
