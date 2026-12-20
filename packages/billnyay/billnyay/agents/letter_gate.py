"""
BillNyay: the gate on an AI-drafted letter.

Every checkable detail in the letter (an amount, number, date, period, law, court case, clinician's
opinion or concession) must appear in what the letter was drafted from: the facts read from the person's
document, and the statutes marked "verified". Anything else is returned as unsupported, and the judge then
refuses to approve the letter.

It checks that a detail has a source. It does not judge whether the argument is right, and it cannot see an
invented statement that carries no checkable detail ("the patient was on a ventilator").
"""

import re
from typing import Any, Dict, List, Optional, Set, Tuple

from kadi.letter_claims import extract_claims, normalise_digits

# References a letter may always use. Read by this project from the source named:
# Master Circular, irdai.gov.in, 2026-11-25 (ADR-033); Ombudsman Rules, cioins.co.in PDF, 2026-12-20.
# Thirty days is the reply period the insured asks for, never presented as a legal limit (REG-02).
STANDARD_REFERENCES = (
    "IRDAI Master Circular on Health Insurance Business, IRDAI/HLT/CIR/PRO/84/5/2024 (29 May 2024), "
    "paragraph 17(a), paragraph 17(b)",
    "Insurance Ombudsman Rules, 2017",
    "30 days",
)

_NUMBER_WORD = (
    r"(?:one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|fifteen|twenty|forty|fifty|sixty|"
    r"seventy|eighty|ninety|hundred)"
)
# Kinds compared as text: the wording must appear in a source. (label, pattern)
_TEXT_KINDS: Tuple[Tuple[str, "re.Pattern[str]"], ...] = (
    ("amount", re.compile(rf"\b{_NUMBER_WORD}\s+(?:thousand|lakhs?|crores?|hundred)\b", re.IGNORECASE)),
    ("amount", re.compile(r"\d[\d,.]*\s*(?:lakhs?|crores?|thousand|rupees)\b", re.IGNORECASE)),
    ("amount", re.compile(r"\S+\s+(?:लाख|करोड़|करोड|कोटी|हज़ार|हजार|रुपये|रुपए)")),
    ("amount", re.compile(r"रु\.?\s*\d[\d,.]*")),
    ("percent", re.compile(r"\b\d+(?:\.\d+)?\s*per\s?cent\b", re.IGNORECASE)),
    ("reference number", re.compile(
        r"(?:policy|claim|member|certificate|customer|complaint)\s*(?:no|number|id|ref(?:erence)?)\.?\s*[:.#-]?\s*"
        r"(?P<v>[A-Za-z0-9/\-]*\d[A-Za-z0-9/\-]*)", re.IGNORECASE)),
    ("reference number", re.compile(
        r"(?:पॉलिसी|दावा)\s*(?:संख्या|क्रमांक|क्र\.?)\s*[:.]?\s*(?P<v>[A-Za-z0-9/\-]*\d[A-Za-z0-9/\-]*)")),
    ("denial code", re.compile(r"\bDEN-[A-Z0-9]+\b", re.IGNORECASE)),
    ("date", re.compile(  # not the tail of a circular number such as PRO/84/5/2024
        r"(?<![\w/.-])(?:\d{1,2}[/.-]\d{1,2}[/.-]\d{2,4}|\d{4}-\d{2}-\d{2})(?![\w/-])")),
    ("date", re.compile(r"\b\d{1,2}(?:st|nd|rd|th)\s+(?:of\s+)?[A-Z][a-z]{2,8}\b(?:,?\s+\d{4})?")),
    ("period", re.compile(r"\b\d+\s*-?\s*(?:hours?|nights?|weeks?|months?|years?)\b", re.IGNORECASE)),
    ("period", re.compile(rf"\b{_NUMBER_WORD}\s+(?:\(\d+\)\s+)?(?:hours?|days?|nights?|weeks?|months?|years?)\b", re.IGNORECASE)),
    ("circular", re.compile(r"\bIRDA[I]?/[A-Za-z0-9&/.]*\d")),
    ("law", re.compile(r"(?:\b[A-Z][\w'’()&-]*,?\s+(?:(?:of|and|the|for|in)\s+)*)+Act\b")),
    ("law", re.compile(r"\S+\s+(?:अधिनियम|कायदा|कायद्या\S*)(?:,?\s*\d{4})?")),
    ("law", re.compile(r"\b(?:Article|Schedule)\s+(?:\d+|[IVX]+)\b")),
    ("court case", re.compile(
        r"\b(?:supreme\s+court|high\s+court|ncdrc|(?:revision|writ|special\s+leave)\s+petition)\b", re.IGNORECASE)),
    ("court case", re.compile(r"\b[A-Z]\w+\s+(?:v\.?|vs\.?|versus)\s+[A-Z]\w+")),
    ("clinician's opinion", re.compile(
        r"(?:चिकित्सक|डॉक्टर)\S*\s+(?:ने\s+)?[^।.\n]{0,40}(?:प्रमाणित|पुष्टि|पुष्टी)")),
    ("clinician's opinion", re.compile(
        r"\b(?:doctor|physician|surgeon|specialist|consultant|clinician|hospital)s?\s+(?:(?:has|have|had)\s+)?(?:\w+ly\s+)?"
        r"(?:certifi|confirm|opine|advise|recommend|declare|stated)\w*", re.IGNORECASE)),
    ("concession", re.compile(
        r"\b(?:insured|policyholder|complainant|I|we)\s+(?:(?:hereby|fully|now)\s+)?"
        r"(?:withdraws?|accepts?|waives?|concedes?|agrees?\s+with)\b", re.IGNORECASE)),
)
# A named or dated instrument: "IRDAI (Health Insurance) Regulations, 2016". "IRDAI regulations" is not one.
_INSTRUMENT = re.compile(
    r"(?P<name>(?:[A-Z(][\w'’()&-]*,?\s+(?:(?:of|and|the|for|in|on)\s+)*)*)"
    r"(?P<type>Regulations?|Rules|Order|Code|Guidelines|Circular)\b(?:,?\s*(?:of\s+)?(?P<year>(?:19|20)\d{2}))?"
)
_INSTRUMENT_DEV = re.compile(r"(?:विनियम|नियम)[^\s,]*,?\s+(?P<year>(?:19|20)\d{2})")
_GENERIC_NAME_WORDS = {
    "irdai", "irda", "the", "applicable", "relevant", "current", "under", "these", "this", "said", "statutory",
    "regulatory", "insurance", "master", "and", "of", "in", "for", "as", "per", "by", "with",
}


def _plain(text: str) -> str:
    return " ".join(re.sub(r"[^\w\s/]", " ", normalise_digits(text).lower()).split())


def _source_texts(denial: Any, regulatory: Optional[Dict[str, Any]]) -> List[str]:
    def get(name: str) -> Any:
        value = getattr(denial, name, None)
        return denial.get(name) if value is None and isinstance(denial, dict) else value

    texts = [str(get(f) or "") for f in
             ("denial_code", "insurer_reason_snippet", "policy_clause_text", "procedure_denied")]
    texts += [str(chunk) for chunk in (get("raw_evidence_chunks") or [])]
    for point in (regulatory or {}).get("legal_points", []):
        texts += [str(point.get("statute", "")), str(point.get("summary", ""))]
    return texts + list(STANDARD_REFERENCES)


def _is_checkable(kind: str, value: Any) -> bool:
    if kind == "policy_no":  # "Policy No. as stated" names no number
        return any(ch.isdigit() for ch in str(value))
    if kind == "clinician":  # "डॉक्टरांच्या नोंदी" (the doctor's records) names no doctor
        return not re.match(r"डॉ[^.\s]", str(value))
    return True


def find_unsupported_claims(letter: str, denial: Any, regulatory: Optional[Dict[str, Any]] = None) -> List[str]:
    """Descriptions of every checkable detail in ``letter`` that none of its sources contains."""
    sources = _source_texts(denial, regulatory)
    allowed = {c for s in sources for c in extract_claims(s) if c[0] != "clinician"}
    blob = " ".join(_plain(s) for s in sources)
    years: Set[str] = set(re.findall(r"\b(?:19|20)\d{2}\b", blob))
    text = normalise_digits(letter or "")
    found: List[str] = []

    for kind, value in extract_claims(text):
        if _is_checkable(kind, value) and (kind, value) not in allowed:
            found.append(f"{kind}: {value}")
    for kind, pattern in _TEXT_KINDS:
        for m in pattern.finditer(text):
            value = m.group("v") if "v" in pattern.groupindex else m.group(0)
            if f" {_plain(value)} " not in f" {blob} ":
                found.append(f"{kind}: {' '.join(value.split())}")
    for m in _INSTRUMENT.finditer(text):
        name = [w for w in _plain(m.group("name")).split() if w not in _GENERIC_NAME_WORDS]
        named = m.group("type") in ("Regulation", "Regulations", "Rules", "Order", "Code") and len(name) > 0
        if (named and _plain(f"{m.group('name')} {m.group('type')}") not in blob) or (
            m.group("year") and m.group("year") not in years
        ):
            found.append(f"law: {' '.join(m.group(0).split())}")
    for m in _INSTRUMENT_DEV.finditer(text):
        if m.group("year") not in years:
            found.append(f"law: {m.group(0)}")
    return list(dict.fromkeys(found))
