"""
Checkable claims in a drafted letter: amounts, policy numbers, clauses, percentages, periods, dates and
statements attributed to a clinician, in English, Hindi and Marathi.

Shared by the grounding evaluation (``app.evaluation.grounding``) and by the gate that runs on every
AI-drafted letter before a patient sees it (``billnyay.agents.letter_gate``).
"""

import re
from typing import Hashable, List, Optional, Set, Tuple

Claim = Tuple[str, Hashable]  # (kind, normalised value)

_DIGITS = str.maketrans("०१२३४५६७८९", "0123456789")
_MARKS = {"बी": "b", "ए": "a", "सी": "c", "डी": "d"}

_MONTHS = {
    **{m: i for i, m in enumerate(
        ["january", "february", "march", "april", "may", "june", "july", "august",
         "september", "october", "november", "december"], 1)},
    **{m: i for i, m in enumerate(
        ["जनवरी", "फरवरी", "मार्च", "अप्रैल", "मई", "जून", "जुलाई", "अगस्त",
         "सितंबर", "अक्टूबर", "नवंबर", "दिसंबर"], 1)},
    **{m: i for i, m in enumerate(
        ["जानेवारी", "फेब्रुवारी", "मार्च", "एप्रिल", "मे", "जून", "जुलै", "ऑगस्ट",
         "सप्टेंबर", "ऑक्टोबर", "नोव्हेंबर", "डिसेंबर"], 1)},
}
_MONTH_ALT = "|".join(sorted(_MONTHS, key=len, reverse=True))

_AMOUNT = re.compile(r"(?:₹|\b(?:INR|Rs)\.?)\s*([0-9][0-9,]*(?:\.[0-9]+)?)", re.IGNORECASE)
_POLICY = re.compile(
    r"(?:Policy\s*(?:No\.?|Number)|पॉलिसी\s*(?:संख्या|क्र\.?|क्रमांक))\s*[:.]?\s*([A-Za-z0-9][A-Za-z0-9\-/]*)",
    re.IGNORECASE,
)
_CLAUSE_EN = re.compile(
    r"\b(Clause|Section|Regulation|Rule|Paragraph|Para)\.?\s+(\d+(?:\([^)\s]{1,3}\))*)", re.IGNORECASE
)
_CLAUSE_DEV = re.compile(r"(?:नियम|कलम|धारा|खंड)\s+(\d+(?:\([^)\s]{1,3}\))*)")
# Paragraph citations in Hindi/Marathi ("पैरा 17(b)", "परिच्छेद 19"), kept apart from rules.
_PARA_DEV = re.compile(r"(?:पैरा|परिच्छेद|अनुच्छेद)\s+(\d+(?:\([^)\s]{1,3}\))*)")
_PERCENT = re.compile(r"(\d+(?:\.\d+)?)\s*%")
_DAYS = re.compile(r"\b(\d+)\s*-?\s*(?:days?|दिन|दिवस)", re.IGNORECASE)
_DATE_MDY = re.compile(rf"\b({_MONTH_ALT})\s+(\d{{1,2}}),?\s+(\d{{4}})", re.IGNORECASE)
_DATE_DMY = re.compile(rf"\b(\d{{1,2}})\s+({_MONTH_ALT})\s+(\d{{4}})", re.IGNORECASE)
_CLINICIAN = re.compile(
    r"\b(?:Dr\.?|Doctor)\s+(?-i:[A-Z])[\w.]*"
    r"|डॉ\.?\s*\S+"
    r"|\b(?:treating|attending)\s+(?:physician|doctor)\b[^.\n]{0,40}?"
    r"\b(?:certif\w*|opin\w*|review\w*|confirm\w*|stat\w*)\b",
    re.IGNORECASE,
)


def normalise_digits(text: str) -> str:
    """``text`` with Devanagari digits written as 0-9."""
    return text.translate(_DIGITS)


_NUMBER = re.compile(r"\d+(?:[,.]\d+)*")
_GROUPED = re.compile(r"\d{1,3}(?:,\d{2,3})+(?:\.\d+)?")


def numbers(text: str) -> Set[str]:
    """Every number in ``text``, whatever stands around it, written one way: "1,48,650.00", "१४८६५०" and "148650" are
    the same. The zero of a clause number is kept: "2.10" is not "2.1"."""
    found = set()
    for m in _NUMBER.finditer(normalise_digits(text)):
        for part in [m.group(0)] if _GROUPED.fullmatch(m.group(0)) else m.group(0).split(","):
            whole, dot, rest = part.replace(",", "").partition(".")
            if dot and "." not in rest and (len(whole) > 2 or not rest.strip("0")):
                rest = rest.rstrip("0")
            found.add((whole.lstrip("0") or "0") + (f".{rest}" if rest else ""))
    return found


def _norm(text: str) -> str:
    text = normalise_digits(text)
    for dev, lat in _MARKS.items():
        text = text.replace(f"({dev})", f"({lat})")
    return text


def _date(day: str, month: str, year: str) -> Optional[str]:
    m = _MONTHS.get(month.lower()) or _MONTHS.get(month)
    return f"{int(year):04d}-{m:02d}-{int(day):02d}" if m else None


def extract_claims(text: str) -> List[Claim]:
    """Every checkable claim in ``text`` (duplicates kept: each occurrence is a claim)."""
    t = _norm(text)
    out: List[Claim] = []
    for m in _AMOUNT.finditer(t):
        out.append(("amount", round(float(m.group(1).replace(",", "").rstrip(".")), 2)))
    for m in _POLICY.finditer(t):
        out.append(("policy_no", m.group(1).upper()))
    for m in _CLAUSE_EN.finditer(t):
        kind = "paragraph" if m.group(1).lower() in ("paragraph", "para") else m.group(1).lower()
        out.append(("clause", f"{kind}{m.group(2).lower()}"))
    for m in _PARA_DEV.finditer(t):
        out.append(("clause", f"paragraph{m.group(1).lower()}"))
    for m in _CLAUSE_DEV.finditer(t):
        out.append(("clause", f"rule{m.group(1).lower()}"))
    for m in _PERCENT.finditer(t):
        out.append(("percent", float(m.group(1))))
    for m in _DAYS.finditer(t):
        out.append(("days", int(m.group(1))))
    for m in _DATE_MDY.finditer(t):
        d = _date(m.group(2), m.group(1), m.group(3))
        if d:
            out.append(("date", d))
    for m in _DATE_DMY.finditer(t):
        d = _date(m.group(1), m.group(2), m.group(3))
        if d:
            out.append(("date", d))
    for m in _CLINICIAN.finditer(t):
        out.append(("clinician", " ".join(m.group(0).lower().split())))
    return out
