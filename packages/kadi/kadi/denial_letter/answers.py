"""
Answers a rejection letter gives to the questions the denial rules ask (ADR-059): which waiting period, which policy limit and
its size, whether the missing papers are the hospital's, whether fraud is alleged.

Each is a proposal with the sentence it was read from, for the person to confirm. When sentences disagree, or a sentence only
gives advice, recites a rule or denies the point, nothing is proposed. "No" is never proposed: not finding something in a letter
does not show it is absent. An accident is not read, because letters recite the policy's accident exception.

The Hindi and Marathi words are machine-assembled and unreviewed.
"""

import re
from typing import Dict, List, Set, Tuple

from kadi.denial_letter import reason_lexicon as _reason
from kadi.denial_letter.amount_units import apply_unit
from kadi.denial_letter.fields import _AMOUNT_RE, canonical_amount, normalise_digits
from kadi.denial_letter.models import MAX_QUOTE_CHARS, LetterAnswers, LetterFact

_CODES = {"1": "PRE_EXISTING", "2": "SPECIFIC_DISEASE", "3": "INITIAL"}
_CODE = re.compile(r"(?<![A-Za-z])Excl[ \t\-]*0([1-3])(?!\d)", re.IGNORECASE)
_WAITING_WORDS = {
    "INITIAL": re.compile(
        r"\binitial\s+(?:\S+\s+){0,2}?waiting|\b(?:30|thirty)[\s-]*days?\b|30\s*(?:दिन|दिवस)|(?:प्रारंभिक|शुरुआती|सुरुवातीच\S*)\s+प्रतीक्षा", re.IGNORECASE),
    "SPECIFIC_DISEASE": re.compile(
        r"\b(?:specific|specified|listed)\s+(?:disease|illness|ailment|condition|procedure|surger)"
        r"|(?:विशिष्ट|निर्दिष्ट|विनिर्दिष्ट|सूचीबद्ध)\s+(?:बीमार|रोग|आजार)", re.IGNORECASE),
    "PRE_EXISTING": re.compile(r"\bpre-?\s?existing|पहले\s*से\s*मौजूद|पूर्व-?\s?(?:मौजूद|विद्यमान)|(?:आधी|पूर्वी)पासून\s*असलेल", re.IGNORECASE),
}
# "A waiting period of 24 months for cataract": the period's own length in months or years and a named treatment, with no
# other kind named.
_LONG_WAIT = re.compile(
    r"\bwaiting\s+period\s+(?:of|is)\s+(?:\S+\s+){1,2}?(?:months?|years?)\b|[\s-](?:months?|years?)['’]?\s+waiting\s+period"
    r"|(?:माह|महीन\S*|महिन\S*|वर्ष\S*)\s+(?:की\s+)?प्रतीक्षा", re.IGNORECASE)
_TREATMENT = re.compile(
    r"\bsurger(?:y|ies)\b|\boperations?\b|\breplacements?\b|\bcataracts?\b|\bhernia\b"
    r"|मोतिया|मोतीबिंदू|हर्निया|ऑपरेशन|शस्त्रक्रिय|शल्य|प्रत्यारोपण", re.IGNORECASE)

_SUB_LIMIT = r"(?:\bsub-?\s?limits?\b|उप-?\s?सीमा|उप-?\s?मर्यादा?)"
_CO_PAY = r"(?:\bco-?\s?pay(?:ments?)?\b|सह-?\s?भुगतान|सह-?\s?पेमेंट|को-?\s?पे(?:मेंट)?(?![ऀ-ॿ]))"
_LIMIT_WORDS = {"SUB_LIMIT": re.compile(_SUB_LIMIT, re.IGNORECASE), "CO_PAYMENT": re.compile(_CO_PAY, re.IGNORECASE)}
_PERCENT = r"(\d{1,3}(?:\.\d{1,2})?)\s*(?:%|per\s?cent\b|प्रतिशत|टक्के)"
# The size must be joined to the limit's own name; "Rs. 20,000 was deducted because of the sub-limit" is not the limit.
_JOIN_AFTER = r"(?:\s+(?:for|on)\s+(?:[^\W\d]+\s+){1,5}?)?\s*(?:of|is|at|:|=)\s*"
_PERCENT_BEFORE = re.compile(_PERCENT + r"\s*(?:(?:का|की|के|चे|ची|चा)\s+)?" + _CO_PAY, re.IGNORECASE)
_PERCENT_AFTER = re.compile(_CO_PAY + _JOIN_AFTER + _PERCENT, re.IGNORECASE)
_ANY_PERCENT = re.compile(_PERCENT, re.IGNORECASE)
_LIMIT_THEN = re.compile(_SUB_LIMIT + r"(?:" + _JOIN_AFTER + r"|\s+(?=₹|रु))$", re.IGNORECASE)
_THEN_LIMIT = re.compile(r"\s*(?:(?:का|की|के|चे|ची|चा)\s+)?" + _SUB_LIMIT, re.IGNORECASE)
_IF_ANY = re.compile(r"\bif\s+any\b|\bif\s+applicable\b|यदि\s+कोई|असल्यास", re.IGNORECASE)

# The two lists the question on the form gives as examples.
_HOSPITAL_PAPERS = re.compile(
    r"\bdischarge\s+(?:summary|card)|\bindoor\s+case|\bcase\s+(?:papers?|sheets?|records?)|\boperation\s+(?:theatre\s+)?notes?"
    r"|\b(?:test|lab\w*|investigation|pathology|radiology)\s+reports?|\b(?:itemi[sz]ed|final|hospital|break-?up)\s+bill"
    r"|डिस्चार्ज|इनडोर|आंतररुग्ण|जाँच\s+रिपोर्ट|तपासणी\s+अहवाल", re.IGNORECASE)
_PERSONAL_PAPERS = re.compile(
    r"\bKYC\b|\bidentity|\bID\s+proof|\baddress\s+proof|\bAadhaar|\bPAN\b|\bche?que|\bbank|\bpassbook|\bNEFT\b|\bclaim\s+form|\bphoto(?:graph)?s?\b"
    r"|पहचान|आधार\s+कार्ड|ओळख|बैंक|बँक|चेक|धनादेश|दावा\s+(?:फॉर्म|प्रपत्र|अर्ज)", re.IGNORECASE)
_MISSING = _reason._COMPILED["missing_documents"] + [re.compile(r"\bnot\s+(?:yet\s+|been\s+)*(?:submitted|received|provided|furnished|produced|sent)\b", re.IGNORECASE)]

_FRAUD = re.compile(r"\bfraud(?:ulent(?:ly)?)?\b|धोखाधड़ी|कपटपूर्ण|फसवणूक", re.IGNORECASE)
_NOT_ALLEGED = re.compile(
    r"\b(?:no|not|without|never|unless|if|any|may|shall|will|would|report|helpline|anti|prevent\w*|department|cell|unit)\b|नहीं|नाही|नव्ह|यदि|अगर|जर\b|हेल्पलाइन", re.IGNORECASE)

_Sentence = Tuple[str, str]  # (as written, with ordinary digits)


def _quoted(sentence: str) -> str:
    return re.sub(r"\s+", " ", sentence).strip()[:MAX_QUOTE_CHARS]


def _only(readings: List[Tuple[str, str]]) -> LetterFact:
    """The one value every reading agrees on, with the first sentence that gives it."""
    return LetterFact.found(readings[0][0], _quoted(readings[0][1])) if len({value for value, _ in readings}) == 1 else LetterFact.not_found()


def _waiting_period(sentences: List[_Sentence]) -> LetterFact:
    readings: List[Tuple[str, str]] = []
    for original, text in sentences:
        kinds: Set[str] = {_CODES[c] for c in _CODE.findall(text)}
        if _reason._WAITING.search(text):
            kinds |= {kind for kind, words in _WAITING_WORDS.items() if words.search(text)}
            if not kinds and _LONG_WAIT.search(text) and _TREATMENT.search(text):
                kinds = {"SPECIFIC_DISEASE"}
        readings += [(kind, original) for kind in sorted(kinds)]
    return _only(readings)


def _sub_limit_sizes(text: str) -> List[str]:
    sizes = []
    for m in _AMOUNT_RE.finditer(text):
        value = canonical_amount(m.group(1))
        sized = apply_unit(text, m.end(), value, m.group(1)) if value else None
        if sized and (_LIMIT_THEN.search(text[max(0, m.start() - 120): m.start()]) or _THEN_LIMIT.match(text, sized[1])):
            sizes.append(sized[0])
    return sizes


def _co_payment_sizes(text: str) -> List[str]:
    sizes = _PERCENT_BEFORE.findall(text) + _PERCENT_AFTER.findall(text)
    return [] if not sizes else _ANY_PERCENT.findall(text)  # "10% or 20%": both, so neither is proposed


def _limit(sentences: List[_Sentence]) -> Dict[str, LetterFact]:
    named = [(kind, s) for s in sentences for kind, words in _LIMIT_WORDS.items()
             if words.search(s[1]) and not _IF_ANY.search(s[1]) and not (kind == "SUB_LIMIT" and _reason._ROOM_SUB_LIMIT.search(s[1]))]
    kind = _only([(k, original) for k, (original, _) in named])
    if not kind.value:
        return {}
    read = _co_payment_sizes if kind.value == "CO_PAYMENT" else _sub_limit_sizes
    size = _only([(value, original) for _, (original, text) in named for value in read(text)])
    possible = bool(size.value) and 0 < float(size.value) <= (100 if kind.value == "CO_PAYMENT" else 1_000_000_000)
    return {"policy_limit_kind": kind, **({"policy_limit_value": size} if possible else {})}


def _missing_papers(letter: str) -> LetterFact:
    """Read from whole sentences, "Label: value" lines included, because the papers are often listed after a label. A paper only
    the person has, anywhere in the letter, ends it: the list may run over lines this cannot join up."""
    if _PERSONAL_PAPERS.search(letter):
        return LetterFact.not_found()
    parts = [p for block in re.split(r"\n[ \t]*\n", letter) for p in _reason._SENTENCE_END.split(block)]
    return _only([("YES", p) for p in parts if _HOSPITAL_PAPERS.search(p) and any(m.search(p) for m in _MISSING)])


def _fraud(sentences: List[_Sentence]) -> LetterFact:
    return _only([("YES", original) for original, text in sentences if _FRAUD.search(text) and not _NOT_ALLEGED.search(text)])


def read_answers(letter_text: str) -> LetterAnswers:
    text = normalise_digits(letter_text)
    sentences = [
        (letter_text[a:b], text[a:b]) for a, b in _reason._sentences(letter_text)
        if not (_reason._ADVICE.search(letter_text[a:b]) or _reason._DISCLAIMS_GROUND.search(letter_text[a:b]))
    ]
    return LetterAnswers(
        waiting_period_kind=_waiting_period(sentences), missing_papers_from_hospital=_missing_papers(letter_text),
        fraud_alleged=_fraud(sentences), **_limit(sentences))
