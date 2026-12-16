"""REG-02: the 30-day period in a drafted letter is the policyholder's own request, not an IRDAI mandate.

The 30-day rule rests on IRDAI (Health Insurance) Regulations 2016, regulation 27, which were repealed
in 2024, and the Master Circular may give 15 days for some claims. Until a practitioner has checked
it, no offline letter and no drafting prompt may say the insurer is bound to 30 days by IRDAI.
"""

import re

from app.services import billnyay_llm
from billnyay.agents import barrister

LETTERS = {
    "en": billnyay_llm._FALLBACK_APPEAL_LETTER,
    "hi": billnyay_llm._FALLBACK_APPEAL_LETTER_HI,
    "mr": billnyay_llm._FALLBACK_APPEAL_LETTER_MR,
}
MANDATE = re.compile(r"mandate[d]?\s+by\s+IRDAI|IRDAI\s+(?:द्वारा\s+)?अनिवार्य|IRDAI\s+ने\s+अनिवार्य|30-day IRDAI mandate", re.IGNORECASE)


def test_offline_letters_do_not_call_the_thirty_days_an_irdai_mandate():
    for lang, letter in LETTERS.items():
        flat = " ".join(letter.split())
        assert not MANDATE.search(flat), lang
        assert "30" in flat, f"{lang}: the requested period is still stated"


def test_drafting_prompt_does_not_tell_the_model_to_cite_a_thirty_day_mandate():
    source = open(barrister.__file__, encoding="utf-8").read()
    assert not MANDATE.search(source)
