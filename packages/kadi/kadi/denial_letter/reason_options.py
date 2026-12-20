"""
The sentences a rejection letter might be giving as its reason, best first, for the person to pick from.

``stated_reason`` names one sentence and only when its reason words point clearly. Often they do not: the sentence
before "therefore" holds the reason, or the insurer uses words the lexicon lacks ("the original bills were never
submitted"). This ranks every sentence instead, adding cues that work for any reason (because, therefore, refusal
words, what the records show), and offers up to three. It asserts nothing: the person chooses.

Every option is the insurer's own sentence, word for word. The Hindi and Marathi cues are machine-assembled and
unreviewed. Figures: docs/evaluation/denial-letters.md.
"""

import re
from typing import List, Tuple

from kadi.denial_letter import reason as _reason
from kadi.denial_letter.models import MAX_QUOTE_CHARS

MAX_OPTIONS = 3
_MIN_CHARS = 12
_MIN_SCORE = 0.5

_CAUSE = re.compile(
    r"\b(?:because|since|due\s+to|owing\s+to|on\s+account\s+of|on\s+the\s+grounds?|as\s+(?:the|you|it|no|they|there))\b"
    r"|कारण|क्योंकि|चूँकि|चूंकि|मुळे|म्हणून|इसलिए|अतः",
    re.IGNORECASE,
)
# A sentence that draws a conclusion: the one before it usually holds the reason.
_CONCLUDES = re.compile(
    r"\b(?:therefore|hence)\b|^\W*(?:accordingly|consequently|as\s+a\s+result|for\s+this\s+reason|in\s+view\s+of"
    r"|इसलिए|अतः|अत:|इस\s*कारण|त्यामुळे|म्हणून|यामुळे|सबब)",
    re.IGNORECASE,
)
_REFUSES = re.compile(
    _reason._REFUSES.pattern
    + r"|\bunable\s+to\b|\bnot\s+able\s+to\b|\bdeduct|\bdisallow|\bdisqualif|\bclos(?:ed|ing)\b|\bdeni(?:ed|al)\b"
    r"|\bnot\s+(?:been\s+)?(?:paid|submitted|provided|received|given|declared|disclosed)\b"
    r"|कटौती|काटी|काटे|नहीं\s*(?:किया|दी|दिया|हो|है|थी)|अधूर|बाद\s+प्राप्त|असमर्थ|लंबित"
    r"|कपात|स्वीकारता\s+येत\s+नाही|देय\s+नस|समाविष्ट\s+नाही|वगळ|न\s+(?:केल्या|दिल्या|दाखव|कळव)|नव्हत|प्रलंबित",
    re.IGNORECASE,
)
# What happened, or what the papers show: "34 days after discharge", "our records show".
_EVENT = re.compile(
    r"\b\d+\s+(?:days?|hours?|months?)\b|\b(?:two|three|four|five|six|seven|eight|nine|ten|twelve)\s+days\b"
    r"|reported|first\s+(?:intimation|informed)|records?\s+(?:show|say|indicate)|documents?"
    r"|\d+\s*(?:दिन|दिवस|घंट|तास|माह|महिन)|नोंदीत|नोंदी|रिकॉर्ड|अर्जात|प्रस्ताव|कळव|सूचना|दस्तावेज|दस्तऐवज|कागदपत्र",
    re.IGNORECASE,
)
_DEVANAGARI = re.compile(r"[\u0900-\u097F]")
# The rest of a letter: greeting, heading, thanks, contact details, reservation of rights.
_NOT_A_REASON = re.compile(
    r"^\W*(?:dear|yours|regards|to\s*,|ref|date|policy\s+no|claim\s+no|प्रिय|महोदय|भवदीय|दिनांक|प्रति)\b"
    r"|(?:computer|system)[\s-]+generated|\bsignature\b"
    r"|waive|without\s+prejudice|reserve|toll|helpline|e-?mail|@|www\."
    r"|reference\s+to\s+your\s+claim|thank\s+you|we\s+have\s+(?:examined|reviewed|received)"
    r"|अधिकार\s+सुरक्षित|हेल्पलाइन|मदत\s+कक्ष",
    re.IGNORECASE,
)


def _score(sentence: str, following: str) -> float:
    strength, _ = _reason._strength(sentence)
    cause, refuses = bool(_CAUSE.search(sentence)), bool(_REFUSES.search(sentence))
    event = bool(_EVENT.search(sentence))
    score = 2.0 * min(strength, 3)
    score += 2 if cause and refuses else 1 if cause else 0
    if refuses:  # "Your claim is rejected." on its own says nothing about why
        score += 1 if strength or cause or event else 0.3
    score += 1 if _CONCLUDES.search(following) else 0
    score += 0.5 if _reason._is_about_the_person(sentence) else 0
    score += 0.5 if event else 0
    score -= 2 if _reason._mentions_only(sentence) else 0
    score -= 1.5 if _reason._recites_claim(sentence) else 0
    return score


def reason_options(original: str) -> List[str]:
    """Up to three sentences of the letter that may state the insurer's reason, most likely first."""
    spans = _reason._sentences(original or "")
    ruled_out = _reason._disclaimed_kinds(original or "", spans)
    sentences = [re.sub(r"\s+", " ", original[a:b]).strip()[:MAX_QUOTE_CHARS] for a, b in spans]
    scored: List[Tuple[float, int, str]] = []
    for i, sentence in enumerate(sentences):
        if len(sentence) < _MIN_CHARS or _reason._ADVICE.search(sentence) or _NOT_A_REASON.search(sentence):
            continue
        if _reason._DISCLAIMS_GROUND.search(sentence) or _reason._strength(sentence)[1] in (ruled_out - {""}):
            continue
        if sentence.isupper() and not _DEVANAGARI.search(sentence) and not (_CAUSE.search(sentence) or _REFUSES.search(sentence)):
            continue  # a heading or footer, not a sentence
        score = _score(sentence, sentences[i + 1] if i + 1 < len(sentences) else "")
        if score >= _MIN_SCORE:
            scored.append((-score, i, sentence))
    return list(dict.fromkeys(s for _, _, s in sorted(scored)))[:MAX_OPTIONS]
