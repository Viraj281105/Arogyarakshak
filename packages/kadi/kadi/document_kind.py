"""
Kadi: telling an insurer's letter from a bill.

Both carry amounts, so a rejection letter used to be read as bill lines and its "Amount denied" was added to the
case total. A document is taken as an insurer's letter when it is laid out as a letter and is about an insurance
claim, or is titled as a claim decision, and has none of the headings a bill has. What the letter decides does not
matter: an approval's amounts are not bill lines either. When unsure, the document is treated as before.
"""

import re

_LETTER_FORM = re.compile(
    r"^\s*(?:dear\b|(?:sub|subject|re|ref)\s*[:.\-]|to\s*,\s*$|प्रिय|आदरणीय|माननीय|महोदय|विषय|प्रति\s*[:,])|"
    r"\bwe\s+(?:regret|have|are|write|acknowledge)\b|\byour\s+(?:\w+\s+)?claim\b|"  # it speaks to the reader
    r"आपका|आपके|आपकी|आपला|आपल्या|आपण|नमस्कार|"
    r"\byours\s+(?:faithfully|sincerely|truly)\b|भवदीय|आपला\s+(?:नम्र|विश्वासू)",
    re.IGNORECASE | re.MULTILINE,
)
_CLAIM = re.compile(r"\bclaims?\b|दाव[ाेो]|दाव्य|क्लेम", re.IGNORECASE)
_INSURER = re.compile(r"\b(?:insurance|insurer|assurance|tpa|policy|policyholder)\b|बीमा|विमा|पॉलिसी", re.IGNORECASE)
_DECISION_TITLE = re.compile(
    r"\b(?:claim|cashless)\s+(?:rejection|repudiation|denial|settlement|decision)\b|"
    r"\b(?:rejection|repudiation|denial|settlement)\s+(?:letter|advice|intimation|of\s+claim)\b|"
    r"दावा\s+(?:अस्वीकृति|नामंजुरी|नामंजूर|नाकार|निपटान|निर्णय|सूचना|मंजुरी)",
    re.IGNORECASE,
)
_BILL = re.compile(
    r"\b(?:tax\s+invoice|invoice\s*(?:no|number|date)|(?:final|interim|itemi[sz]ed|inpatient|ipd|opd|hospital)\s+bill\s*no|"
    r"^\s*(?:final|interim|itemi[sz]ed|inpatient|ipd|opd|hospital)\s+bill\s*$|"
    r"bill\s+of\s+supply|cash\s+memo|receipt\s*(?:no|number)|grand\s+total)\b",
    re.IGNORECASE | re.MULTILINE,
)


def is_insurer_letter(text: str) -> bool:
    """True when ``text`` reads as a letter about an insurance claim rather than a bill."""
    text = text or ""
    if _BILL.search(text):
        return False
    if not _CLAIM.search(text):
        return False
    return bool(_DECISION_TITLE.search(text) or (_LETTER_FORM.search(text) and _INSURER.search(text)))
