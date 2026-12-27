"""
Rule-based reading of the insurer's name (ADR-038; forms widened in plan item K3).

Looked for in this order: a row that names the insurer ("Insurer : ..."), words that say for whom a TPA writes ("on behalf
of ..."), the letterhead, and the signature. The name is returned as written, without address or registration number. A TPA, the
Ombudsman, the regulator and the policyholder are never the insurer. When the letterhead holds two different company names the
field is ``unclear`` rather than a pick.
"""

import re
from typing import List, Optional

from kadi.denial_letter.models import LetterFact

_OPENING_LINES = 8
_CLOSING_LINES = 8
_MAX_WORDS = 12
_MAX_CHARS = 100

_INSURANCE_WORD = re.compile(
    r"[il1|]nsurance|assurance|बीमा|विमा|[इए]़?(?:न्|ं)[शस](?:्य)?[ोुूॉ]?र(?:े|ॅ)?(?:न्|ं)स|[एअऍॲ]ॅ?श्(?:य)?[ोुू]?र(?:े|ॅ)?(?:न्|ं)स", re.IGNORECASE
)
_LIMITED = r"(?:Ltd\.?|Limited|लिमिटेड|लि\.|लि[०॰]|लि(?![\u0900-\u097F])|मर्यादित)"
_COMPANY = re.compile(rf"(?<![A-Za-z])(?:{_LIMITED}|Co\.|Company|Corporation)(?![A-Za-z])|{_LIMITED}|कंपनी|कम्पनी|कं\.|क[०॰]|निगम|महामंडळ", re.IGNORECASE)
_SOMEONE_ELSE = re.compile(
    r"(?<![A-Za-z])(?:TPA|T\.P\.A|Third\s+Party|Ombudsman|Regulatory|Authority|IRDAI?|Broking|Brokers?|Hospital|Policy\s*holder|Insured|Proposer)(?![A-Za-z])"
    r"|टी\.?\s?पी\.?\s?ए|थर्ड\s*पार्टी|लोकपाल|प्राधिकरण|विनियामक|ब्रोक|विमाधारक|बीमाधारक|बीमित|विमित|पॉलिसीधारक|रुग्णालय|अस्पताल",
    re.IGNORECASE,
)
_NOT_A_NAME = re.compile(
    r"(^re\s*:|^subject|^विषय|^dear\b|^प्रिय|^माननीय|^regards|^sincerely|^भवदीय|^आपला|^आपके|^your\b|registered office"
    r"|^for\s|[:：]|\d{3,}|@|https?://)",
    re.IGNORECASE,
)
# A heading of the letter, not a company, unless it also says "Company" or "Ltd.".
_HEADING = re.compile(r"claim|notice|letter|settlement|decision|department|scheme|दाव|क्लेम|सूचना|पत्र|विभाग|योजना|निर्णय", re.IGNORECASE)
_GAP = re.compile(r"\s{3,}|\t|\|")
_ROW = re.compile(
    r"[ \t]*(?:(?:Name\s+of\s+(?:the\s+)?)?(?:Insurer|Insurance\s+Company|Insurance\s+Co\.?)(?:\s+Name|'s\s+Name)?|From"
    r"|(?:बीमाकर्ता|बीमा\s+(?:कंपनी|कम्पनी)|विमाकर्ता|विमा\s+कंपनी|प्रेषक)(?:\s+का\s+नाम|चे\s+नाव)?)[ \t]*[:：][ \t]*(?P<name>[^\n]{3,140})",
    re.IGNORECASE,
)
_BEHALF = re.compile(
    r"(?:on\s+behalf\s+of|administrators?\s+(?:for|of)|greetings\s+from|TPA\s+for)\s+(?:the\s+|M/s\.?\s*)?(?P<name>[^\n)!]{3,140})", re.IGNORECASE
)
_BEHALF_DEV = re.compile(r"^[ \t(]*(?P<name>[^\n():]{3,100}?)[ \t]*(?:यांच्या\s*वतीने|च्या\s*वतीने|की\s+ओर\s+से|के\s+लिए|तर्फे|कडून)")
_SIGNS_FOR = re.compile(r"^(?:for(?:\s+and\s+on\s+behalf\s+of)?|कृते|करिता|वास्ते)[ \t]+(?:M/s\.?[ \t]*)?", re.IGNORECASE)
# An insurer named in a sentence, looked for last: "on behalf of your insurer, X Ltd.", "issued by X Ltd.", "insured with X Ltd.".
_IN_A_SENTENCE = re.compile(
    r"(?i:insurer|insured\s+with|issued\s+by|insurance\s+company)[,:]?\s+(?:M/s\.?\s*)?"
    rf"(?P<name>(?:[A-Z][\w&.'\-]*\s+|(?:and|of|&)\s+){{1,7}}(?:Company\s+|Co\.?\s+|Corporation\s+)?{_LIMITED})(?![A-Za-z])"
)
_REST_OF_A_NAME = re.compile(rf"\s*(?:(?:Company|Co\.|Corporation|कंपनी|कम्पनी|निगम)\s*)?(?:{_LIMITED})?\s*", re.IGNORECASE)
_ENDS_AT_COMPANY = re.compile(
    rf"^(.{{3,}}?{_LIMITED}|.{{3,}}?(?:Company|Corporation|कंपनी|निगम)(?=\s*[,(\[|–—]))(?![A-Za-z\u0900-\u097F])", re.IGNORECASE
)


def _clean(text: str) -> str:
    """The name alone: without an address or registration number after it, or the same name in a second script."""
    name = _GAP.split(text.strip())[0].strip(" -_*|()")
    halves = re.split(r"\s+/\s+", name)
    if len(halves) == 2 and all(_INSURANCE_WORD.search(h) for h in halves) and _is_latin(halves[0]) != _is_latin(halves[1]):
        name = halves[0]
    cut = _ENDS_AT_COMPANY.match(name)
    return cut.group(1).strip() if cut else name


def _is_latin(name: str) -> bool:
    return not re.search(r"[\u0900-\u097F]", name)


def _is_company(name: str) -> bool:
    fits = 0 < len(name) <= _MAX_CHARS and len(name.split()) <= _MAX_WORDS
    return bool(fits and _INSURANCE_WORD.search(name) and not _SOMEONE_ELSE.search(name) and not _NOT_A_NAME.search(name))


def _distinct(names: List[str]) -> List[str]:
    seen = {}
    for name in names:
        seen.setdefault(" ".join(name.split()).casefold(), name)
    return list(seen.values())


def _joined(lines: List[str]) -> List[str]:
    """A letterhead name broken over two lines ("SPECIMEN GENERAL INSURANCE" / "COMPANY LIMITED") as one line."""
    out: List[str] = []
    for line in lines:
        if out and _REST_OF_A_NAME.fullmatch(line) and _INSURANCE_WORD.search(out[-1]) and not _COMPANY.search(out[-1]):
            out[-1] = f"{out[-1].strip()} {line.strip()}"
        else:
            out.append(line)
    return out


def _named_rows(lines: List[str]) -> List[str]:
    rows = (_ROW.match(line) for line in lines)
    return [n for n in (_clean(m.group("name")) for m in rows if m) if _is_company(n)]


def _acts_for(lines: List[str]) -> List[str]:
    found = []
    for line in lines:
        m = _BEHALF.search(line) or _BEHALF_DEV.match(line)
        name = _clean(m.group("name")).rstrip(" ,;") if m else ""
        if _is_company(name):
            found.append(name)
    return found


def _letterhead(lines: List[str]) -> List[str]:
    found = []
    for line in lines:
        name = _clean(line)
        if name.endswith((".", "।")) and len(name.split()) > 8 or not _is_company(name):
            continue
        if _COMPANY.search(name) or not _HEADING.search(name):
            found.append(name)
    found = _distinct(found)
    companies = [n for n in found if _COMPANY.search(n)]
    if companies:
        found = companies
    if len(found) == 2 and _is_latin(found[0]) != _is_latin(found[1]):
        found = found[:1]  # the same letterhead in two scripts
    return found


def _signature(lines: List[str]) -> List[str]:
    found = []
    for line in lines:
        text = line.strip()
        name = _clean(_SIGNS_FOR.sub("", text))
        rest = text[text.find(name) + len(name) :].strip(" .)")
        if _is_company(name) and _COMPANY.search(name) and (not rest or rest[0] in ",(|"):
            found.append(name)
    return found


def _fact(names: List[str]) -> Optional[LetterFact]:
    names = _distinct(names)
    if not names:
        return None
    return LetterFact.found(names[0], names[0]) if len(names) == 1 else LetterFact.unclear(names[:3])


def read_insurer_name(letter_text: str) -> LetterFact:
    lines = [ln[:400] for ln in (letter_text or "").splitlines() if ln.strip()]
    opening, closing = lines[:_OPENING_LINES], lines[_OPENING_LINES:][-_CLOSING_LINES:]
    return (
        _fact(_named_rows(lines))
        or _fact(_acts_for(opening))
        or _fact(_letterhead(_joined(opening)))
        or _fact(_acts_for(closing))
        or _fact(_signature(closing))
        or _fact([n for n in (_clean(m.group("name")) for ln in lines for m in _IN_A_SENTENCE.finditer(ln)) if _is_company(n)])
        or LetterFact.not_found()
    )
