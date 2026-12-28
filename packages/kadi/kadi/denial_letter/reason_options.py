"""
The sentences a rejection letter might be giving as its reason, best first, for the person to pick from.

``stated_reason`` names one sentence and only when it is clearly ahead. This offers up to three from the same ranking
(``reason_rank``). It asserts nothing: the person chooses, and every option is the insurer's own sentence, word for word.
Figures: docs/evaluation/denial-letters.md.
"""

from typing import List

from kadi.denial_letter.models import MAX_QUOTE_CHARS
from kadi.denial_letter.reason_rank import ranked_sentences

MAX_OPTIONS = 3


def reason_options(original: str) -> List[str]:
    """Up to three sentences of the letter that may state the insurer's reason, most likely first."""
    return list(dict.fromkeys(s.text[:MAX_QUOTE_CHARS] for s in ranked_sentences(original or "")))[:MAX_OPTIONS]
