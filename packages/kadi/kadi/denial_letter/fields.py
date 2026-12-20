"""
Rule-based reading of the identifying facts in a rejection letter (ADR-038, week plan task 2.1):
policy number, claim number, letter date, and the claimed, paid and denied amounts.

Everything here is deterministic text matching. It returns ``LetterFact`` objects:

  * ``found``     only when a label or amount-context rule matched, with the exact quote;
  * ``unclear``   when the letter gives two or more different readings for one fact;
  * ``not_found`` otherwise. A fact is never derived (the denied amount is not
    "claimed minus paid"), and an amount written in Hindi or Marathi words is read only
    when every word is in the number-word table (``number_words``); one unknown word and it is ``not_found``.

Devanagari digits are matched as ASCII digits (the mapping is one character to one
character, so quote offsets are those of the original text); the fact value is
canonical (ISO date, plain-digit amount) and the quote is the letter's own words.
Common OCR confusions (``O`` for ``0``, ``l`` or ``I`` for ``1``) are repaired only
inside tokens that already contain a real digit.
"""

import re
from datetime import date
from typing import Dict, List, Optional, Tuple

from kadi.denial_letter.amount_units import UNIT_AHEAD, apply_unit
from kadi.denial_letter.number_words import words_before_rupees
from kadi.denial_letter.models import MAX_QUOTE_CHARS, DenialLetterFacts, LetterFact

_DEVANAGARI_DIGITS = str.maketrans("०१२३४५६७८९", "0123456789")
_OCR_DIGITS = str.maketrans({"O": "0", "o": "0", "l": "1", "I": "1"})


def normalise_digits(text: str) -> str:
    """Devanagari digits to ASCII, one character for one character (offsets are kept)."""
    return text.translate(_DEVANAGARI_DIGITS)


def _repair_digits(token: str) -> Optional[str]:
    """Fix O/l/I inside a token that already has a real digit; otherwise refuse."""
    if not re.search(r"[0-9]", token):
        return None
    return token.translate(_OCR_DIGITS)


def _quote(original: str, start: int, end: int) -> str:
    return original[start:end].strip()[:MAX_QUOTE_CHARS]


def _fact_from(candidates: List[Tuple[str, str]]) -> LetterFact:
    """(value, quote) readings in order of appearance -> found / unclear / not_found."""
    seen: Dict[str, str] = {}
    for value, quote in candidates:
        seen.setdefault(value, quote)
    if not seen:
        return LetterFact.not_found()
    if len(seen) == 1:
        value, quote = next(iter(seen.items()))
        return LetterFact.found(value, quote)
    return LetterFact.unclear(list(seen))


# --------------------------------------------------------------------------- identifiers

_POLICY_LABEL = re.compile(
    r"(?<![A-Za-z])Policy\s*(?P<kind>(?:Number|N[o0O](?![A-Za-z])\.?|Ref(?:erence)?\.?(?:\s*N[o0O](?![A-Za-z])\.?)?))?"
    r"|पॉलिसी\s*(?P<kind_hi>(?:क़?|क़)(?:्र|र)?मा[ंँ]?क|क्र\.?|नं?बर|सं?ख्या|नं\.?|न0|सं\.?)?"
    r"|विमा\s*पत्र\s*(?P<kind_hi2>(?:क़?|क़)(?:्र|र)?मा[ंँ]?क|क्र\.?|नं?बर|सं?ख्या)",
    re.IGNORECASE,
)
_CLAIM_LABEL = re.compile(
    r"(?<![A-Za-z])C[l1iI]a[l1iI]m\s*(?P<kind>(?:Number|N[o0O](?![A-Za-z])\.?|Ref(?:erence)?\.?(?:\s*N[o0O](?![A-Za-z])\.?)?))?"
    r"|(?:दावा|क्लेम)\s*(?P<kind_hi>(?:क़?|क़)(?:्र|र)?मा[ंँ]?क|क्र\.?|नं?बर|सं?ख्या|नं\.?|न0|सं\.?)",
    re.IGNORECASE,
)
_ID_TOKEN = re.compile(r"^[A-Z0-9/\-]+$")


def _identifier(text: str, original: str, label: "re.Pattern[str]") -> LetterFact:
    found: List[Tuple[str, str]] = []
    for m in label.finditer(text):
        explicit = any(v for k, v in m.groupdict().items() if k.startswith("kind") and v)
        pos = m.end()
        sep = re.match(r"[ \t]*([:：\-–.]?)[ \t]*", text[pos:])
        colon = bool(sep and sep.group(1) == ":")
        value_start = pos + (sep.end() if sep else 0)
        line_end = text.find("\n", value_start)
        rest = text[value_start : line_end if line_end >= 0 else len(text)].strip()
        if not rest or not (explicit or colon or len(rest.split()[0]) >= 6):
            continue
        tokens = rest.split()
        # Whole rest of line when it is made only of uppercase / digit parts ("SBH 2025 00 45213").
        if len(tokens) > 1 and len(rest) <= 40 and all(_ID_TOKEN.match(t.rstrip(".,;")) for t in tokens):
            value = rest.rstrip(".,;")
        else:
            value = tokens[0].rstrip(".,;)।")
        if not re.search(r"[0-9]", value) or len(value) < 3:
            continue
        if not explicit and not colon and not re.search(r"[A-Za-z/\-]", value):
            continue
        # Without "Number" or a colon, only something shaped like an identifier counts: a word with a single
        # digit in it ("Of4icer" for "Officer") is a misread word, not a policy number.
        if not explicit and not colon and len(re.findall(r"[0-9]", value)) < 4:
            continue
        end = value_start + rest.find(value) + len(value)
        original_value = original[value_start + rest.find(value) : end]
        found.append((original_value, _quote(original, m.start(), end)))
    return _fact_from(found)


# --------------------------------------------------------------------------- dates

_MONTHS: Dict[str, int] = {}
for _n, _names in enumerate(
    [
        ["january", "jan", "जनवरी", "जानेवारी"],
        ["february", "feb", "फ़रवरी", "फरवरी", "फेब्रुवारी"],
        ["march", "mar", "मार्च"],
        ["april", "apr", "अप्रैल", "एप्रिल"],
        ["may", "मई", "मे"],
        ["june", "jun", "जून"],
        ["july", "jul", "जुलाई", "जुलै"],
        ["august", "aug", "अगस्त", "ऑगस्ट"],
        ["september", "sept", "sep", "सितंबर", "सितम्बर", "सप्टेंबर"],
        ["october", "oct", "अक्टूबर", "ऑक्टोबर"],
        ["november", "nov", "नवंबर", "नवम्बर", "नोव्हेंबर"],
        ["december", "dec", "दिसंबर", "दिसम्बर", "डिसेंबर"],
    ],
    start=1,
):
    for _name in _names:
        _MONTHS[_name] = _n
_MONTH_RE = "|".join(sorted((re.escape(k) for k in _MONTHS), key=len, reverse=True))
_D = r"[0-9OolI]"
_DAY = rf"({_D}{{1,2}})(?:st|nd|rd|th)?"
_YEAR = rf"({_D}{{4}})"
_DATE_PATTERNS = [
    ("dmy_name", re.compile(rf"{_DAY}(?:\s+(?:of\s+)?|[ \t]*[\-/.][ \t]*)({_MONTH_RE})\.?[,\-/]?\s*{_YEAR}(?![0-9])", re.IGNORECASE)),
    ("mdy_name", re.compile(rf"({_MONTH_RE})\.?\s+{_DAY},?\s+{_YEAR}(?![0-9])", re.IGNORECASE)),
    # A photographed "07.06.2026" can lose its first dot ("07 06.2026"); a space is taken as that dot only when
    # the second separator is a real one.
    ("dmy_num", re.compile(rf"({_D}{{1,2}})(?:[ \t]*[./\-][ \t]*|[ \t]+)({_D}{{1,2}})[ \t]*[./\-][ \t]*{_YEAR}(?![0-9])")),
    # ... or the second one ("25-08 2026"); two bare spaces are not a date.
    ("dmy_num", re.compile(rf"({_D}{{1,2}})[ \t]*[./\-][ \t]*({_D}{{1,2}})[ \t]+{_YEAR}(?![0-9])")),
    ("ymd_num", re.compile(rf"{_YEAR}-({_D}{{2}})-({_D}{{2}})(?![0-9])")),
]
_DATE_LABEL = re.compile(
    r"(?<![A-Za-z])(?:Dispatch\s+date|Date\s+of\s+(?:this\s+)?(?:letter|notice|issue|communication|dispatch)|Date[d]?)"
    r"(?![A-Za-z])|दिनांक|तारीख|तारिख",
    re.IGNORECASE,
)
# A date label that belongs to an event or another document, not to this letter: "Admission Date", "भर्ती दिनांक",
# "your claim intimation dated".
_OTHER_DATE = re.compile(
    r"(?:admission|admitted|discharge|intimation|birth|accident|injury|loss|commencement|inception|start|expiry"
    r"|renewal|receipt|received|submission|surgery|treatment|भर्ती|भरती|डिस्चार्ज|सूचना|जन्म|प्रवेश|दाखल(?:ा)?|सुट्टी)"
    r"(?:[ \t]+(?:की|चा|ची|का))?[ \t]*$"
    r"|(?<![A-Za-z])your(?![A-Za-z])[^.\n:|]*$",
    re.IGNORECASE,
)
# "Pune, 12 November 2026": a place of one to three words, a comma, then the date alone.
_PLACE = re.compile(r"(?:[^\W\d_][\w\u0900-\u097F.]*[ \t]+){0,2}[^\W\d_][\w\u0900-\u097F.]*[ \t]*,[ \t]*")


def _to_int(token: str) -> Optional[int]:
    repaired = _repair_digits(token)
    return int(repaired) if repaired is not None else None


def _date_at(text: str, pos: int) -> Optional[Tuple[str, int]]:
    """A date starting exactly at ``pos``: (ISO string, end offset)."""
    for kind, pattern in _DATE_PATTERNS:
        m = pattern.match(text, pos)
        if not m:
            continue
        g = m.groups()
        try:
            if kind == "dmy_name":
                d, mo, y = _to_int(g[0]), _MONTHS[g[1].lower()], _to_int(g[2])
            elif kind == "mdy_name":
                mo, d, y = _MONTHS[g[0].lower()], _to_int(g[1]), _to_int(g[2])
            elif kind == "dmy_num":
                d, mo, y = _to_int(g[0]), _to_int(g[1]), _to_int(g[2])
            else:
                y, mo, d = _to_int(g[0]), _to_int(g[1]), _to_int(g[2])
            if d is None or mo is None or y is None or not 1990 <= y <= 2100:
                continue
            return date(y, mo, d).isoformat(), m.end()
        except (KeyError, ValueError):
            continue
    return None


def letter_date(text: str, original: str) -> LetterFact:
    """The date the letter is written, from a "Date:" style label or a date standing alone near the top."""
    found: List[Tuple[str, str]] = []
    for m in _DATE_LABEL.finditer(text):
        before = text[text.rfind("\n", 0, m.start()) + 1 : m.start()]
        if _OTHER_DATE.search(before):
            continue
        sep = re.match(r"[ \t]*[:：\-–.]*[ \t]*", text[m.end():])
        pos = m.end() + (sep.end() if sep else 0)
        hit = _date_at(text, pos)
        if hit:
            found.append((hit[0], _quote(original, m.start(), hit[1])))
    if found:
        return _fact_from(found)
    offset = 0
    seen_lines = 0
    for line in text.split("\n"):
        stripped = line.strip().rstrip(".")
        if stripped:
            seen_lines += 1
            if seen_lines > 12:
                break
            lead = len(line) - len(line.lstrip())
            hit = _date_at(text, offset + lead)
            place = _PLACE.match(stripped) if hit is None else None
            if place:
                hit = _date_at(text, offset + lead + place.end())
            if hit and offset + lead + len(stripped) <= hit[1] + 1:
                found.append((hit[0], _quote(original, offset + lead, hit[1])))
        offset += len(line) + 1
    return _fact_from(found)


# --------------------------------------------------------------------------- amounts

# A photographed "95,000" often comes back as "95 , 000". A group after a spaced comma is joined only when it
# is a full group of three digits, or a two-digit Indian group followed by another spaced comma group, so the
# list "Rs 5, 25 and 30" is not read as 525.
_SPACED_GROUP = (
    rf"[ \t]*,[ \t]*{_D}{{3}}(?!{_D})"
    rf"|[ \t]*,[ \t]*{_D}{{2}}(?=[ \t]*,[ \t]*{_D}{{2,3}}(?!{_D}))"
    rf"|[ \t]+[0-9]{{3}}(?!{_D})"  # the comma lost altogether: "95 000" (real digits only)
    rf"|[ \t]+\.[ \t]+{_D}{{3}}(?!{_D})"  # a comma read as a dot, spaced on both sides: "95 . 000"
)
# What is left after a number that stopped at a comma: a group of three characters with a digit in it
# ("32,BO0" for "32,800"). The number was cut short, so it is not read at all.
_CUT_SHORT = re.compile(r"[ \t]*,[ \t]*(?=[A-Za-z0-9]*[0-9])[A-Za-z0-9]{3}(?![A-Za-z0-9])")
_NUM = rf"({_D}+(?:,{_D}+|{_SPACED_GROUP})*(?:\.[0-9]+)?)(?:(?![A-Za-z0-9])(?!\.[0-9])|{UNIT_AHEAD})"
_CURRENCY = r"(?:(?<![A-Za-z])(?:Rs|INR)\.?|₹|रु(?:पये|पए)|रु\.?|रू\.?|(?<![\u0900-\u097F])र[ेै]?(?![\u0900-\u097F]))[ \t]*"
_AMOUNT_RE = re.compile(_CURRENCY + _NUM)
# The rupee sign is often lost or misread. A number straight after an amount label is still an amount when it is
# of a real size (a comma or space group, or four digits or more); "Claim 12345" and "3 items" are not.
_AMOUNT_LABEL_THEN_NUMBER = re.compile(
    rf"(?:amount(?:[ \t]+[A-Za-z]+)?|राशि|रक्कम)[ \t:：\-–ः]*{_NUM}", re.IGNORECASE
)
_NIL_RE = re.compile(r"(?<![A-Za-z])(?:Nil|NIL|nil)(?![A-Za-z])|शून्य")
_WORDS_RE = re.compile(r"(?<![A-Za-z])Rupees[ \t]*\n?[ \t]*((?:[A-Za-z]+[ \t\-]+){0,12}[A-Za-z]+)", re.IGNORECASE)

_UNITS = {
    "zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8,
    "nine": 9, "ten": 10, "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14, "fifteen": 15,
    "sixteen": 16, "seventeen": 17, "eighteen": 18, "nineteen": 19,
}
_TENS = {"twenty": 20, "thirty": 30, "forty": 40, "fifty": 50, "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90}
_SCALES = {"thousand": 1_000, "lakh": 100_000, "lakhs": 100_000, "lac": 100_000, "lacs": 100_000,
           "crore": 10_000_000, "crores": 10_000_000}


def parse_english_amount_words(words: str) -> Optional[Tuple[int, int]]:
    """"Seventy-Two Thousand Five Hundred only" -> (72500, number of leading words used). None if not a number."""
    tokens = [t for t in re.split(r"[\s\-]+", words.lower()) if t]
    total = current = used = 0
    seen_number = False
    for i, tok in enumerate(tokens):
        if tok == "and":
            continue
        if tok in _UNITS:
            current += _UNITS[tok]
        elif tok in _TENS:
            current += _TENS[tok]
        elif tok == "hundred":
            current = max(current, 1) * 100
        elif tok in _SCALES:
            total += max(current, 1) * _SCALES[tok]
            current = 0
        else:
            break
        seen_number = True
        used = i + 1
    if not seen_number:
        return None
    return total + current, used


def canonical_amount(token: str) -> Optional[str]:
    """"1,20,OOO" -> "120000"; "48,300.00" -> "48300.00". Digits as written; commas removed."""
    token = re.sub(r"[ \t]+\.[ \t]+(?=[0-9OolI]{3}(?![0-9OolI]))", "", token)  # "95 . 000": a comma read as a dot
    repaired = _repair_digits(token)
    if repaired is None:
        return None
    plain = re.sub(r"[\s,]", "", repaired)
    if not re.fullmatch(r"[0-9]+(?:\.[0-9]+)?", plain):
        return None
    whole, _, frac = plain.partition(".")
    whole = whole.lstrip("0") or "0"
    return f"{whole}.{frac}" if frac else whole


_PAID_BEFORE = [
    r"amount\s+(?:paid|payable|settled|admitted|approved|sanctioned|released)",
    r"(?:paid|payable|settled|approved|sanctioned|admissible)\s+amount",
    r"(?<!अ)स्वीकृत\s*राशि", r"भुगतान\s*की\s*(?:गई|जाने\s*वाली)\s*राशि", r"भुगतान\s*योग्य\s*राशि", r"अदा\s*की\s*गई\s*राशि", r"भुगतान\s*राशि", r"देय\s*राशि",
    r"(?<!ना)मं?जू?र\s*रक्कम", r"दिलेली\s*रक्कम", r"देय\s*रक्कम", r"अदा\s*केलेली\s*रक्कम",
    r"स्वीकृत\s*भुगतान", r"खाते\s*में\s*भेजी\s*गई\s*राशि", r"amount\s+approved\s+and\s+paid",
    r"amount\s+payable(?:\s+under\s+(?:the\s+)?(?:claim|policy))?(?:\s+is)?",
]
_DENIED_BEFORE = [
    r"(?:amount\s+)?denied", r"amount\s+(?:deducted|disallowed|rejected|repudiated|declined)",
    r"(?:deducted|disallowed|rejected|repudiated|declined|non-?payable)\s+amount", r"deductions?",
    r"अस्वीकृत\s*राशि", r"काटी\s*गई\s*राशि", r"कटौती\s*(?:की\s*गई)?\s*राशि", r"नामंजूर\s*रक्कम", r"वजा\s*(?:केलेली)?\s*रक्कम",
    r"कपात\s*(?:केलेली)?\s*रक्कम", r"नाकारलेली\s*रक्कम",
    r"(?:कुल\s*)?कटौती", r"(?:कुल\s*)?वजावट", r"(?:कुल\s*)?कपात",
]
_CLAIMED_BEFORE = [
    r"(?:claim(?:ed)?|bills?|reimbursement|invoice)\s*(?:amount)?\s*(?:for|of|:)?\s*(?:a\s+sum\s+of\s*)?",
    r"submitted\s+for\s*",
    r"दावा\s*(?:की\s*गई[ंँ]?)?\s*राशि", r"क्लेम\s*राशि", r"दावा\s*रक्कम", r"दाव्याची\s*रक्कम", r"बिल\s*राशि",
    r"दावे\s*की\s*(?:रकम|राशि|रक्कम)", r"दावा\s*केलेली\s*रक्कम", r"अनुरोधित\s*राशि",
    r"claimed\s+(?:was|is)", r"claim(?:ed)?\s+as\s+per\s+(?:the\s+)?(?:claim\s+)?form", r"reimbursement\s+of\s+expenses\s+of",
]
_PAID_AFTER = [
    r"(?:is|are|was|has\s+been|will\s+be)\s+(?:paid|settled|released|approved|sanctioned)",
    r"(?:मान्य|मंजूर|स्वीकृत)\s*(?:करण्यात\s*आल[ेा]|केल[ेा]|किया\s*गया|की\s*गई)",
]
_DENIED_AFTER = [
    r"(?:is|are|was|stands|has\s+been|have\s+been|being)?\s*(?:hereby\s+)?(?:not\s+payable|denied|disallowed|deducted|rejected|repudiated|not\s+admissible|not\s+admitted|non-?payable)",
    r"(?:की|का|चा|ची)\s*कटौती",
    r"claimed\s+is\s+(?:hereby\s+)?(?:repudiated|rejected|denied|not\s+payable)",
    r"(?:देता\s*येणार\s*नाही|देय\s*नाही|देय\s*नहीं|भुगतान\s*नहीं)",
]
_CLAIMED_AFTER = [r"(?:के|का|की|चा|ची|चे)\s*(?:आपका|आपकी|आपके|आपला|आपली|आपले|तुमचा|तुमची)?\s*(?:भुगतान\s*का\s*)?(?:संशोधित\s*|सुधारित\s*)?(?:दावा|दावे|क्लेम|बिल|बिले)",
    r"(?:की|का)\s*(?:राशि|रक्कम)\s*(?:का|चा)\s*(?:दावा|क्लेम)",
    r"च्या\s*(?:खर्चाच्या\s*)?प्रतिपूर्ती",
    r"(?:या\s*)?रकमे(?:च्या|चा|ची)\s*(?:दावा|दाव्या)",
]


def _roles_tail(before: str, patterns: List[str]) -> Optional[int]:
    """Start offset of a label that ends right where the amount begins, e.g. 'Amount paid: '."""
    tail = before[-60:]
    for p in patterns:
        m = re.search(rf"(?:{p})[ \t:：\-–ः]*$", tail, re.IGNORECASE)
        if m:
            return len(before) - len(tail) + m.start()
    return None


def _roles_head(after: str, patterns: List[str]) -> Optional[int]:
    head = after[:50]
    for p in patterns:
        m = re.match(rf"[ \t]*(?:/-)?[ \t]*(?:{p})", head, re.IGNORECASE)
        if m:
            return m.end()
    return None


def _classify(text: str, start: int, end: int, prev_end: int, next_start: int) -> Optional[Tuple[str, int, int]]:
    """Which amount this is (claimed / paid / denied) and the quote span, or None if the context is not clear."""
    before = text[max(prev_end, start - 80) : start].replace("\n", " ")
    base = start - len(before)
    after = text[end : min(next_start, end + 60)].split("\n")[0]
    hits: List[Tuple[str, int, int]] = []
    for role, bp, ap in (
        ("paid", _PAID_BEFORE, _PAID_AFTER),
        ("denied", _DENIED_BEFORE, _DENIED_AFTER),
        ("claimed", _CLAIMED_BEFORE, _CLAIMED_AFTER),
    ):
        b = _roles_tail(before, bp)
        if b is not None:
            hits.append((role, base + b, end))
            continue
        a = _roles_head(after, ap)
        if a is not None:
            hits.append((role, start, end + a))
    if not hits and re.match(r"[ \t]*(?:/-)?[ \t]*(?:का|के|की|चा|चे|ची)\s*(?:है|हैं|आहे)", after):
        if re.search(r"दावा|दावे|क्लेम|claim", text[max(prev_end, start - 160) : start], re.IGNORECASE):
            hits.append(("claimed", start, end + re.match(r"[ \t]*(?:/-)?[ \t]*\S+\s*\S+", after).end()))
    if len(hits) != 1:
        return None  # no clear reading, or two roles claim it: leave it unassigned
    return hits[0]


def amounts(text: str, original: str) -> Dict[str, LetterFact]:
    """claimed_amount / paid_amount / denied_amount facts."""
    mentions: List[Tuple[int, int, str]] = []  # start, end, value
    for m in _AMOUNT_RE.finditer(text):
        value = canonical_amount(m.group(1))
        if value is None or _CUT_SHORT.match(text, m.end()):
            continue
        scaled = apply_unit(text, m.end(), value, m.group(1))
        if scaled is not None:
            mentions.append((m.start(), scaled[1], scaled[0]))
    taken = [(a, b) for a, b, _ in mentions]
    for m in _AMOUNT_LABEL_THEN_NUMBER.finditer(text):
        start, end = m.start(1), m.end(1)
        value = canonical_amount(m.group(1))
        scaled = apply_unit(text, end, value, m.group(1)) if value is not None else None
        if scaled is None:
            continue
        value, end = scaled
        sized = len(value.split(".")[0]) >= 4 or re.search(r"[, \t]", m.group(1))
        if sized and not any(a <= start < b for a, b in taken):
            mentions.append((start, end, value))
    for m in _NIL_RE.finditer(text):
        mentions.append((m.start(), m.end(), "0"))
    for m in _WORDS_RE.finditer(text):
        parsed = parse_english_amount_words(m.group(1))
        if parsed is None:
            continue
        value, used = parsed
        end = m.start(1) + len(re.match(rf"(?:[A-Za-z]+[ \t\-]+){{0,{used - 1}}}[A-Za-z]+", m.group(1)).group(0))
        tail = re.match(r"[ \t]+only", text[end:], re.IGNORECASE)
        mentions.append((m.start(), end + (tail.end() if tail else 0), str(value)))
    for w_start, w_end, w_value in words_before_rupees(text):
        mentions.append((w_start, w_end, str(w_value)))
    mentions.sort()
    by_role: Dict[str, List[Tuple[str, str]]] = {"claimed": [], "paid": [], "denied": []}
    for i, (start, end, value) in enumerate(mentions):
        prev_end = mentions[i - 1][1] if i else 0
        next_start = mentions[i + 1][0] if i + 1 < len(mentions) else len(text)
        verdict = _classify(text, start, end, prev_end, next_start)
        if verdict is None:
            continue
        role, q_start, q_end = verdict
        is_nil = bool(_NIL_RE.fullmatch(text[start:end]))
        if is_nil and role == "claimed":
            continue
        by_role[role].append((value, _quote(original, q_start, q_end)))
    return {
        "claimed_amount": _fact_from(by_role["claimed"]),
        "paid_amount": _fact_from(by_role["paid"]),
        "denied_amount": _fact_from(by_role["denied"]),
    }


# --------------------------------------------------------------------------- entry point


def read_fields(letter_text: str) -> DenialLetterFacts:
    """Read the six identifying and money facts. The reason and clause (task 2.2) are left ``not_found``."""
    text = normalise_digits(letter_text)
    facts = DenialLetterFacts(
        policy_number=_identifier(text, letter_text, _POLICY_LABEL),
        claim_number=_identifier(text, letter_text, _CLAIM_LABEL),
        letter_date=letter_date(text, letter_text),
        **amounts(text, letter_text),
    )
    return facts
