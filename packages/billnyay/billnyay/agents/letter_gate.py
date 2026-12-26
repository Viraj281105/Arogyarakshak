"""
BillNyay: the gate on an AI-drafted letter.

Every checkable detail in the letter (an amount, number, date, period, law, court case, clinician's
opinion or concession) must appear in what the letter was drafted from: the facts read from the person's
document, and the statutes marked "verified". Anything else is returned as unsupported, and the judge then
refuses to approve the letter.

Any other number must also be in a source, whatever stands around it. The numbering of a list is not a figure.

It checks that a detail has a source. It does not judge whether the argument is right, and it cannot see an
invented statement that carries no checkable detail ("the patient was on a ventilator").
"""

import re
from typing import Any, Dict, List, Optional, Set, Tuple

from kadi.letter_claims import extract_claims, normalise_digits, numbers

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
    # Nothing is attached to a drafted letter. The real model wrote "annexed hereto as Annexure A" (2026-12-26).
    ("attachment", re.compile(
        r"\b(?:annexed|annexures?(?:\s+(?:\d+|[A-Z]\b|[IVX]+\b))?|(?-i:Annex)\s+\w+|attached|attachments?|enclosed|enclosures?)\b",
        re.IGNORECASE)),
    ("attachment", re.compile(r"संलग्न(?!\s+कर)\S*|सोबत\s+(?:जोडल\S*|जोडत\S*)|परिशिष्ट\S*|अनुलग्नक\S*")),
    # An unnamed study or guideline cannot be checked by anyone. IRDAI's own guidelines are named, and checked above.
    ("unnamed study", re.compile(
        r"\b(?:peer[\s-]?reviewed|meta-?analys[ie]s|randomi[sz]ed|(?:clinical|comparative|medical|recent|published|several|numerous)\s+"
        r"(?:studies|trials|analyses|research|literature)|(?:studies|trials|research)\s+(?:\w+\s+){0,5}"
        r"(?:shows?|demonstrates?|reveals?|confirms?|indicates?|suggests?|finds?|have|has))\b", re.IGNORECASE)),
    ("unnamed guideline", re.compile(
        r"\b(?:clinical|surgical|medical|treatment|practice|stroke|national|international|current|contemporary|established|"
        r"recogni[sz]ed|specialist)\s+(?:and\s+)?(?:\w+\s+)?(?:guidelines?|protocols?)\b", re.IGNORECASE)),
    ("unnamed study", re.compile(r"\S*(?:अध्ययनों|अध्ययन|शोधों|प्रोटोकॉल|अभ्यासानुसार|अभ्यासांनुसार|संशोधनानुसार)\S*")),
    # "Must not be clear and unspecified": the model turned "specific and unambiguous" into its opposite in both languages.
    ("rule stated backwards", re.compile(
        r"स्पष्ट\S*\s+(?:एवं|व|और|आणि|तथा)\s+(?:अनिर्दिष्ट|अस्पष्ट|संदिग्ध)\S*\s+न\S*")),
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
    "denial", "rejection", "reference",  # "Denial Code DEN-7702" is no law; the code itself is checked above
}
_PERIOD = re.compile(r"\b(\w+)(?:\s*\(\d+\))?\s*-?\s*(hour|day|night|week|month|year)s?\b", re.IGNORECASE)


# "कम से कम एक रात": a period in Hindi or Marathi words. The words that numbers of days and hours are usually given in.
_WORDS_DEV = {
    "एक": "1", "दो": "2", "दोन": "2", "तीन": "3", "चार": "4", "पांच": "5", "पाँच": "5", "पाच": "5", "छह": "6", "छः": "6", "सहा": "6",
    "सात": "7", "आठ": "8", "नौ": "9", "नऊ": "9", "दस": "10", "दहा": "10", "बारह": "12", "बारा": "12", "पंद्रह": "15", "पंधरा": "15",
    "चौबीस": "24", "चोवीस": "24", "तीस": "30", "अड़तालीस": "48", "अठ्ठेचाळीस": "48", "बहत्तर": "72", "बहात्तर": "72",
}
_PERIOD_DEV = re.compile(
    rf"(?<![\u0900-\u097f])(?P<n>{'|'.join(sorted(_WORDS_DEV, key=len, reverse=True))})\s+(?:\(\d+\)\s+)?"
    r"(?:घंट|घण्ट|तास|दिन|दिवस|रात|सप्ताह|हफ्त|हफ़्त|आठवड|महीन|महिन|वर्ष|साल)[\u0900-\u097f]*")

_LIST_NUMBER = re.compile(r"(?m)^\W*\d{1,2}[.)]\s")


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


def _periods(text: str) -> Set[Tuple[str, str]]:
    """"24-hour", "24 hours" and "24 hour" are one period."""
    return {(m.group(1).lower(), m.group(2).lower()) for m in _PERIOD.finditer(normalise_digits(text))}


def find_unsupported_claims(letter: str, denial: Any, regulatory: Optional[Dict[str, Any]] = None) -> List[str]:
    """Descriptions of every checkable detail in ``letter`` that none of its sources contains."""
    sources = _source_texts(denial, regulatory)
    allowed = {c for s in sources for c in extract_claims(s) if c[0] != "clinician"}
    blob = " ".join(_plain(s) for s in sources)
    periods = _periods("\n".join(sources))
    years: Set[str] = set(re.findall(r"\b(?:19|20)\d{2}\b", blob))
    text = normalise_digits(letter or "")
    found: List[str] = []

    for kind, value in extract_claims(text):
        if _is_checkable(kind, value) and (kind, value) not in allowed:
            found.append(f"{kind}: {value}")
    for kind, pattern in _TEXT_KINDS:
        for m in pattern.finditer(text):
            value = m.group("v") if "v" in pattern.groupindex else m.group(0)
            if kind == "period" and _periods(value) and _periods(value) <= periods:
                continue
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
    given = numbers("\n".join(sources))
    for m in _PERIOD_DEV.finditer(text):
        if _WORDS_DEV[m.group("n")] not in given:
            found.append(f"period: {' '.join(m.group(0).split())}")
    named = numbers(" ".join(found))
    for value in sorted(numbers(_LIST_NUMBER.sub(" ", text)) - given - named):
        found.append(f"number: {value}")
    return list(dict.fromkeys(found))
