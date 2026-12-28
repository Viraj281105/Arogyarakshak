"""
Kadi: finding record numbers (policy, claim, bill, UHID, file references) so they can be masked.

Two ways: a label that says so ("पॉलिसी सं. : UHB-2026-30915"), or the shape of the number itself
("the claim KG/HC/90218"). A shape counts only when no date, amount, medicine strength or public reference
(IRDAI circular, product UIN, GST number, item code) is written that way.
"""

import re
from typing import List, Tuple

_SP = r"[^\S\n]"
_DEV = "\u0900-\u0963\u0970-\u097F"  # Devanagari letters and signs; \w alone leaves out the vowel signs
_W = rf"[\w{_DEV}]"

_WHAT = (
    r"(?:policy|polcy|bill|invoice|receipt|rcpt|claim|ciaim|admission|admn|registration|reg|regn|membership|member|ip|op|"
    r"ipd|opd|patient|pt|hospital|pre[ \-]?auth(?:ori[sz]ation)?|auth(?:ori[sz]ation)?|approval|al|tpa|card|"
    r"health[ ]card|employee|emp|staff|pmjay|beneficiary|lab|sample|specimen|accession|barcode|report|voter|epic|passport|"
    r"file|case|certificate|cert|intimation|ccn|token|order|request|transaction|txn|utr|neft|rtgs|cheque|chq|dd|"
    r"account|a/?c|acct|loan|folio|cr|mr|mrd|visit|episode|encounter|discharge|document|doc|inward|outward|despatch|"
    r"dispatch|letter|service[ ]request|grievance|complaint|ticket)"
)
_NO = r"(?:no|nos|num|number|id|ref|reference)\b\.?|#"
_WHAT_DEV = (
    r"(?:पॉलिसी|पालिसी|पॉलीसी|बिल|देयक|बीजक|दावा|दाव्याचा|क्लेम|क्लेम्स|भर्ती|दाखल|प्रवेश|रसीद|पावती|पंजीकरण|पंजीयन|नोंदणी|सदस्य|"
    r"सदस्यता|मरीज|रोगी|रुग्ण|संदर्भ|सन्दर्भ|पत्र|फाइल|फाईल|नस्ती|प्रकरण|खाता|खाते|कार्ड|नमुना|नमूना|सैंपल|सॅम्पल|लैब|लॅब|"
    r"आईपी|आयपी|आईपीडी|आयपीडी|ओपीडी|यूएचआईडी|युएचआयडी|एमआरडी|अनुरोध|विनंती|प्री-?ऑथ|पूर्व-?मंजुरी|पूर्व-?स्वीकृति|व्यवहार|लेन-?देन|"
    r"जावक|आवक|जा\.?|प्रमाणपत्र|तक्रार|शिकायत|कर्मचारी|टोकन)"
)
_NO_DEV = r"(?:क्रमांक|क्रमाक|क्र|संख्या|सं|नंबर|नम्बर|नं|न०|आईडी|आयडी|संदर्भ)"
_LABEL = rf"(?<!{_W})(?:{_WHAT}{_SP}*(?:{_WHAT}{_SP}*)?(?:{_NO})|{_WHAT_DEV}{_SP}*(?:{_NO_DEV})(?!{_W})|(?:agent|employee|emp|अभिकर्ता|एजेंट|एजंट){_SP}*(?:code|कोड)|(?:पत्रांक|जावकांक)|(?:policy|claim|पॉलिसी|दावा|क्लेम)(?={_SP}*:{_SP}*(?!\d[\d,.]*(?:/-)?(?:\s|$))(?:[A-Z]{{2,5}}{_SP})?[^\s]*(?:\d[ ./\-]?){{5}})|(?:uhid|mrn|ccn|urn|utr)|ref(?:erence)?\b\.?{_SP}*(?:(?:no|number)\b)?|संदर्भ|सन्दर्भ)"
_VALUE = rf"(?:(?-i:[A-Z]{{2,5}}){_SP}(?=\d)|(?=[^\s,;|]*\d)){_W}+(?:[/\-.]+{_W}+)*(?:{_SP}\d{{2,}}(?![\w/.,\-])(?!{_SP}*(?:days?|months?|years?|yrs?|दिन|दिवस|महीने|महिने|वर्ष)))*"
_LABELLED = re.compile(rf"(?P<label>{_LABEL}{_SP}*(?:[.:#|\-–]+{_SP}*)*)(?P<value>{_VALUE})", re.IGNORECASE)

# "Your claim 2608-33145": figures in two groups are a number only beside one of these words.
_NEAR = re.compile(
    rf"(?<!{_W})(?:policy|claim|ref|reference|auth|member|file|case|पॉलिसी|दावा|क्लेम|संदर्भ|सन्दर्भ)(?!{_W})[^\d\n]{{0,25}}"
    r"(?<![\w/\-])(?P<value>\d{2,}(?:[\-/]\d{2,})+)(?![\w/\-])",
    re.IGNORECASE,
)

_TOKEN = re.compile(rf"(?<![\w{_DEV}/\-.,₹]){_W}+(?:[/\-]{_W}+)*")
_MONTH = (
    r"(?:jan|feb|mar|apr|may|jun|jul|aug|sep|sept|oct|nov|dec|january|february|march|april|june|july|august|september|"
    rf"october|november|december|[{_DEV}]+)"
)
_D = r"[0-9OolI०-९]"
_DATE = re.compile(
    rf"(?<!\w)(?:{_D}{{1,2}}[/\-.](?:{_D}{{1,2}}|{_MONTH})[/\-.](?:(?:19|20)\d\d|२०[०-९]{{2}}|[2O][0O]{_D}{{2}})|"
    rf"(?:19|20)\d\d[/\-]\d{{1,2}}[/\-]\d{{1,2}})(?!\w)",
    re.IGNORECASE,
)
_SHORT_DATE = re.compile(rf"{_D}{{1,2}}[/\-](?:{_D}{{1,2}}|{_MONTH})[/\-]{_D}{{2}}", re.IGNORECASE)
_YEARS = re.compile(r"(?:fy)?(?:19|20|२०)\d\d(?:[/\-]\d{2,4})?", re.IGNORECASE)
_MEASURE = re.compile(r"\d(?:mg|mcg|ml|gm|g|kg|iu|units?|mmhg|bpm|cm|mm|hrs?|days?|x\d)(?![a-z])", re.IGNORECASE)
_MONEY = re.compile(r"(?:rs|inr|रु|रू|रुपये)", re.IGNORECASE)
_PUBLIC = re.compile(
    r"irda|DEN-\d{2,5}$|[A-Z]{3,}\d{4,5}V\d{6}|[LU]\d{5}[A-Z]{2}\d{4}[A-Z]{3}\d{6}|\d{2}[A-Z]{5}\d{4}[A-Z]\w{3}|(?:1800|1860)[\-\d]+",
    re.IGNORECASE,
)
_PUBLIC_BEFORE = re.compile(
    rf"(?<!{_W})(?:circular|notification|regulations?|guidelines?|gazette|act|section|rule|irdai?|uin|gst(?:in)?|cin|hsn|sac|"
    r"icd|cpt|code|batch|lot|rohini|nabh|nabl|licen[cs]e|toll[ \-]?free|helpline|परिपत्रक|परिपत्र|अधिसूचना|राजपत्र|धारा|कलम|अधिनियम|"
    rf"यूआईएन|युआयएन|जीएसटी|कोड|बैच|बॅच)(?!{_W})[^\n\d]{{0,20}}$",
    re.IGNORECASE,
)


def _is_public(text: str, start: int, value: str) -> bool:
    return bool(_PUBLIC.match(value) or _PUBLIC_BEFORE.search(text[max(0, start - 60):start]))


def _is_date(token: str) -> bool:
    return bool(_DATE.fullmatch(token) or _SHORT_DATE.fullmatch(token) or _YEARS.fullmatch(token))


def _looks_like_a_record(token: str) -> bool:
    if _is_date(token) or _MEASURE.search(token) or _MONEY.match(token):
        return False
    rest = _DATE.sub("", token)
    digits = sum(c.isdigit() for c in rest)
    if any(c.isalpha() for c in rest):
        return digits >= 5
    groups = len([g for g in re.split(r"[/\-]", rest) if g])
    return digits >= 8 and groups >= 3 or digits >= 9 and groups == 1


def find_record_numbers(text: str) -> List[Tuple[int, int]]:
    """(start, end) of every record number in ``text``."""
    found: List[Tuple[int, int]] = []
    seen = set()
    for m in _LABELLED.finditer(text):
        value = m.group("value")
        if _is_date(value) or _PUBLIC.match(value) or _PUBLIC_BEFORE.search(text[max(0, m.start() - 30):m.start()]):
            continue
        found.append(m.span("value"))
        if sum(c.isdigit() for c in value) >= 4 and len(value) >= 6:
            seen.add(value)
    for m in _NEAR.finditer(text):
        value = m.group("value")
        if not _is_date(value) and not _DATE.search(value) and sum(c.isdigit() for c in value) >= 7:
            found.append(m.span("value"))
            seen.add(value)
    for m in _TOKEN.finditer(text):
        if _looks_like_a_record(m.group()) and not _is_public(text, m.start(), m.group()):
            found.append(m.span())
    for value in seen:  # once found beside a label, masked wherever it stands
        found += [m.span() for m in re.finditer(rf"(?<!{_W}){re.escape(value)}(?!{_W})", text)]
    return found


def mask_record_numbers(text: str, mark: str) -> str:
    out, position = [], 0
    for start, end in sorted(find_record_numbers(text)):
        if start >= position:
            out += [text[position:start], mark]
        elif end <= position:
            continue
        position = max(position, end)
    return "".join(out) + text[position:]
