"""
The policy clause an insurer relies on, as the letter writes it: "Clause 2.21", "अपवर्जन खंड ७.४ (दंत उपचार)", "Cl. 3.2(b)" (ADR-038;
forms widened in plan item K3).

A provision of a law, a clause that only explains how to appeal, and a part of a form are not the clause relied on. An
annexure counts only when the letter names no clause. Two different clauses stay a choice for the person.
"""

import re
from typing import Dict, List, Tuple

from kadi.denial_letter.models import LetterFact

_NUM = r"(?:(?-i:[A-Z]{1,2})[.\-]?)?\d{1,3}(?:[.\-]\d{1,3})*(?:[A-Za-z](?![A-Za-z]))?(?:\.[a-z]{1,4}(?![A-Za-z]))*(?![A-Za-z0-9]|/\d)"
_ROMAN = r"(?-i:[IVX]{1,5})(?![A-Za-z])"
_SUB = r"(?:[ \t]?\(\s*[A-Za-z0-9\u0900-\u097F]{1,4}\s*\))"
_NAME = r"(?:[ \t]*\n?[ \t]*\((?!(?:see|refer|copy|enclosed|attached|देखें|पाहा)\b)(?=[^()]{3,60}\))[^()\n]+(?:\n[^()\n]+)?\))?"
# "Clause No. 4.2", "खंड क्रमांक 4.2", "कलम क्र. 4.2".
_NUMBERED = r"(?:\s*(?:No\.?|Number|क्रमांक|क्र[ \t]?\.|क्र|संख्या|सं\.?|नं\.?)(?:\s*[:：])?)"
_DECIMAL_OR_SUB = rf"(?=\d+(?:\.\d|{_SUB}))"
_PART = rf"(?:(?:Section|Part|Chapter|Annexure|Schedule|भाग|परिशिष्ट|अनुलग्नक)\s+(?:{_ROMAN}|(?-i:[A-H])(?![A-Za-z])|\d{{1,3}}(?:\.\d{{1,3}})*)\s*[,:\-–]\s*)"

CLAUSE = re.compile(
    rf"{_PART}?(?:"
    rf"(?<![A-Za-z])(?:Exclusion\s+)?(?:C[l1I]ause|Article|Para(?:graph)?|Section|Sec\.|Exclusion|Excl\.|(?-i:[Cc]l)\.?(?=[ \t]*\d)|(?-i:Condition))(?![A-Za-z]){_NUMBERED}?\s*{_NUM}{_SUB}*{_NAME}"
    rf"|(?<![A-Za-z])Condition(?:{_NUMBERED}\s*|\s+{_DECIMAL_OR_SUB}){_NUM}{_SUB}*{_NAME}"
    rf"|(?<![A-Za-z])Section\s+{_ROMAN}{_SUB}+{_NAME}"
    rf"|(?:Exclusion\s+)?Code[ \t:\-–]*Excl[ \t\-]?\d{{2}}"  # IRDAI's standard exclusion codes, "Code Excl01"
    rf"|(?<![A-Za-z])Excl[ \t\-]?\d{{2}}(?![0-9.])"
    rf"|(?:अपवर्जन|वगळणूक|बहिष्करण|अपवाद){_NUMBERED}?\s*(?:कोड\s*)?Excl[ \t\-]?\d{{2}}"
    rf"|(?:अपवर्जन\s+|वगळणूक\s+)?(?:खंड|खण्ड|धारा|कलम|परिच्छेद|अनुच्छेद|पैरा|क्लॉ?ज|क्लॉझ|सेक्शन){_NUMBERED}?\s*{_NUM}{_SUB}*{_NAME}"
    rf"|(?:अपवर्जन|वगळणूक|बहिष्करण|अपवाद){_NUMBERED}?\s*{_NUM}{_SUB}*{_NAME}"
    rf"|(?<![\u0900-\u097F])(?:शर्त|अट)(?:{_NUMBERED}\s*|\s+{_DECIMAL_OR_SUB}){_NUM}{_SUB}*{_NAME}"
    rf")",
    re.IGNORECASE,
)
_ANNEXURE = re.compile(
    rf"(?:(?<![A-Za-z])Annexure|परिशिष्ट|अनुलग्नक)[ \t]*[\-–]?[ \t]*(?:{_ROMAN}|\d{{1,2}}(?![0-9./]))(?:[ \t]*\([^()\n]{{3,60}}\))?"
    r"(?:,?\s+(?:मधील\s+)?(?:item(?:[ \t]+No\.?)?|S(?:r|l)\.?[ \t]*No\.?|अनुक्रमांक|अ\.[ \t]*क्र\.?|क्रमांक|क्रम[ \t]+संख्या)[ \t]*\d{1,3})?", re.IGNORECASE
)
_ENCLOSURE = re.compile(r"enclos|attach|संलग्न(?!क)|सोबत|साथ\s+भेज|cop(?:y|ies)", re.IGNORECASE)

_LAW = r"(?:(?-i:Act|Rules|Regulations|Circular)(?![A-Za-z])|अधिनियम|कायद[ाय]|विनियम|नियमावली|परिपत्र)"
_LAW_AFTER = re.compile(rf"[ \t]*,?\s+of\s+(?:the\s+)?(?:(?![Pp][Oo][Ll][Ii][Cc])[^.\n;]){{0,60}}?(?<![A-Za-z]){_LAW}")
_LAW_BEFORE = re.compile(rf"{_LAW}(?:(?![Pp]olic|पॉलिसी)[^.;।]){{0,30}}$")
_OTHER_PAPER_AFTER = re.compile(r"\s+of\s+(?:the\s+|your\s+)?(?:claim\s+|proposal\s+)?(?:form|ward|letter|hospital|building|discharge)(?![A-Za-z])", re.IGNORECASE)
_APPEAL = re.compile(
    r"grievance|ombudsman|\bappeal|escalat|disagree|not\s+satisfied|represent(?:ation)?\b|लोकपाल|तक्रार|शिकायत|अपील|असहमत|असमाधान", re.IGNORECASE
)
_REFUSES = re.compile(
    r"reject|repudiat|declin|denied|not\s+(?:payable|admissible|covered)|exclu|नामंजूर|नाकार|अस्वीक|अमान्य|देय\s+न(?:ाही|हीं)", re.IGNORECASE
)
_SENTENCE_END = re.compile(r"(?<!\bNo)(?<!\bCl)(?<!Sec)(?<!Excl)(?<!क्र)(?<!सं)(?<!नं)[.।!?](?=\s|$)|\n\s*\n")
_WINDOW = 300


def _sentence_around(text: str, start: int, end: int) -> Tuple[str, str]:
    """(the sentence up to ``start``, the whole sentence), looking at most 300 characters each way."""
    before = text[max(0, start - _WINDOW) : start]
    ends = list(_SENTENCE_END.finditer(before))
    before = before[ends[-1].end() :] if ends else before
    after = _SENTENCE_END.search(text, end, end + _WINDOW)
    return before, before + text[start : after.start() if after else end + _WINDOW]


def _relied_on(text: str, m: "re.Match[str]") -> bool:
    if _LAW_AFTER.match(text, m.end()) or _OTHER_PAPER_AFTER.match(text, m.end()):
        return False
    before, sentence = _sentence_around(text, m.start(), m.end())
    if _LAW_BEFORE.search(before):
        return False
    return not (_APPEAL.search(sentence) and not _REFUSES.search(sentence))


def _number(ref: str) -> str:
    """What identifies the clause: its last number with any sub-letters, without title or spaces."""
    numbers = re.findall(rf"(?:{_NUM}|{_ROMAN}){_SUB}*", re.sub(r"\([^()]{5,}\)", "", ref), re.IGNORECASE)
    return re.sub(r"\s", "", numbers[-1]).casefold() if numbers else ref.casefold()


def clause_cited(text: str, original: str) -> LetterFact:
    """References exactly as written; ``text`` is the digit-normalised twin of ``original``."""
    spans = [m.span() for m in CLAUSE.finditer(text) if _relied_on(text, m)]
    if not spans:
        for m in _ANNEXURE.finditer(text):
            if not _ENCLOSURE.search(_sentence_around(text, m.start(), m.end())[1]):
                spans.append(m.span())
    # "Clause 5.3" and "Section 5, Clause 5.3 (Room Rent Capping)" are one reference: keep the longest way it is written.
    kept: Dict[str, Tuple[str, str]] = {}
    for start, end in spans:
        quote = original[start:end].strip()
        value = re.sub(r"\s+", " ", quote)
        key = _number(text[start:end])
        if key not in kept or (len(value) > len(kept[key][0]) and kept[key][0].casefold() in value.casefold()):
            kept[key] = (value, quote)
    values: List[Tuple[str, str]] = list(kept.values())
    if not values:
        return LetterFact.not_found()
    if len(values) == 1:
        return LetterFact.found(*values[0])
    return LetterFact.unclear([v for v, _ in values])
