"""
The schedule of a health policy: who insures, the number, the period, the sum insured and the limits as printed (ADR-077).

The schedule is one or two pages of a long file. Its pages are found by the labels they carry, so that a sentence of the policy wording
("a waiting period of 36 months applies") does not become a value of the person's schedule. Details of an earlier policy are left out.
"""

import re
from dataclasses import replace
from datetime import date
from typing import Dict, List, Pattern, Sequence, Tuple

from kadi.case_documents import values as v
from kadi.case_documents.models import PrintedLine
from kadi.case_documents.slots import Slot, cells, rows, slots, whole_cell
from kadi.denial_letter.fields import read_fields
from kadi.denial_letter.insurer import read_insurer_name
from kadi.denial_letter.models import FactState, LetterFact, fact_from

_NO = r"(?:No\.?|Number|Nos?\.?|#|क्रमांक|क्र\.?|संख्या|नंबर|नं\.?)"
_DATE_HI = r"(?:तिथि|तारीख|दिनांक)"

LABELS: Dict[str, "Pattern[str]"] = {
    "policy_number": v.label(rf"Policy(?: Schedule| Certificate)? ?{_NO}", rf"Certificate {_NO}", rf"पॉलिसी ?{_NO}", rf"(?:विमा|बीमा) ?(?:पत्र|पॉलिसी) ?{_NO}"),
    "period": v.label(
        r"(?:Policy|Insurance|Cover(?:age)?) Period", r"Period of (?:Insurance|Cover(?:age)?|Policy)", r"Policy (?:Term|Validity|Valid)", r"Validity(?: Period)?",
        r"Risk Period", r"(?:बीमा|पॉलिसी|कवर)(?: की)? अवधि", r"(?:विमा|विम्या|पॉलिसी)(?:चा|ची)? (?:कालावधी|मुदत)"),
    "period_start": v.label(
        r"(?:Policy |Cover(?:age)? |Risk |Period )?(?:Start(?:ing)?|Commencement|Effective) Date", r"Date of Commencement(?: of (?:Policy|Risk|Cover))?",
        r"(?:Policy |Insurance )?Period (?:From|Start)", r"(?:Policy )?(?:Valid|Effective|Cover(?:age)?) From", "From", rf"(?:पॉलिसी |बीमा )?(?:प्रारंभ|आरंभ|शुरू होने)(?: की)? {_DATE_HI}",
        rf"(?:पॉलिसी |विमा )?(?:सुरुवात|प्रारंभ|सुरू|सुरू होण्याची|सुरू होण्याचा)(?:ीची|ीचा)? {_DATE_HI}"),
    "period_end": v.label(
        r"(?:Policy |Cover(?:age)? |Risk |Period )?(?:End|Expiry|Expiration) Date", r"Date of Expiry(?: of (?:Policy|Risk|Cover))?",
        r"(?:Policy |Insurance )?Period (?:To|End)", r"(?:Policy )?(?:Valid|Cover(?:age)?) (?:Up ?to|Till|Until|To)", "To", rf"(?:पॉलिसी |बीमा )?(?:समाप्ति|समाप्त होने)(?: की)? {_DATE_HI}",
        rf"(?:पॉलिसी |विमा )?(?:समाप्ती|संपण्याची|संपण्याचा)(?:ची|चा)? {_DATE_HI}"),
    "first_inception": v.label(
        r"(?:Date of )?First (?:Policy )?(?:Inception|Enrol+ment|Commencement|Start)(?: Date)?(?: of (?:the )?(?:First )?Policy)?", r"Date of (?:First )?Inception of (?:the )?First Policy",
        r"(?:Continuously )?(?:Insured|Covered|Member)(?: with us)? Since", r"Continuous Cover(?:age)? Since", r"Date of (?:First )?Enrol+ment",
        rf"(?:पहली|प्रथम) पॉलिसी(?: की)?(?: आरंभ| प्रारंभ)?(?: की)? {_DATE_HI}", rf"पहिल्या पॉलिसी(?:चा|ची)(?: सुरुवातीचा| सुरुवातीची)? {_DATE_HI}"),
    "inception": v.label(r"(?:Policy )?Inception Date", r"Date of Inception(?: of (?:the )?Policy)?"),
    "years": v.label(
        r"(?:No\.? of |Number of |Completed )?Years of (?:Continuous |Unbroken )?(?:Cover(?:age)?|Insurance)(?: Completed)?", r"Continuous Cover(?:age)?(?: Years| \(Years\))?",
        r"Continuous Years(?: of (?:Cover(?:age)?|Insurance))?", r"Continuously (?:Insured|Covered) for", r"(?:निरंतर|लगातार) (?:कवर|बीमा)(?: के)?(?: पूर्ण)? वर्ष",
        r"(?:सलग|अखंड) (?:विमा|संरक्षण)(?:ाची)?(?: पूर्ण)? वर्षे?"),
    "sum_insured": v.label(
        r"(?:Basic |Base |Total |Annual |Policy |Individual |Floater |Family Floater )?Sum (?:Insured|Assured)(?: per (?:person|member|family)| opted)?", r"SI(?= ?[:：])",
        r"(?:कुल |मूल )?(?:बीमा|बीमित|बीमाकृत) (?:राशि|रकम|धन)", r"(?:एकूण |मूळ )?(?:विमा|विम्याची|विमित|विमाकृत) (?:रक्कम|राशी)"),
    "room": v.label(
        r"Room Rent (?:is )?(?:restricted|limited|capped) (?:to|at)",
        r"Room Rent(?:,? ?(?:\/|and|&)? ?Boarding(?: ?(?:,|and|&) ?Nursing)?)?(?: (?:Limits?|Cap(?:ping)?|Eligibility|Entitlement|Sub-?limit))?(?: per day)?",
        r"Room (?:Category|Type|Eligibility|Entitlement)", r"(?:Eligible|Entitled) Room(?: Category| Type)?", r"(?:कमरा|कमरे का|रूम) किराया(?: की)?(?: सीमा)?", r"(?:खोली|खोलीचे|रूम) भाडे(?: मर्यादा)?"),
    "co_payment": v.label(
        r"(?:Voluntary |Compulsory |Mandatory |Zonal |Zone(?:-wise)? |Age(?:-based)? )?Co-?[ ]?pay(?:ment)?s?(?: Percentage| Applicable)?", r"सह-?[ ]?भुगतान", r"सह-?[ ]?(?:पेमेंट|देय|भरणा)", r"को-?[ ]?पे(?:मेंट)?"),
    "waiting_initial": v.label(
        r"(?:Initial|General|First 30 Days?|30(?:-| )Days?) Waiting Period", r"Waiting Period ?(?:[-–:(]|for)? ?(?:Initial|General)\)?", r"(?:प्रारंभिक|शुरुआती) प्रतीक्षा अवधि", r"(?:प्रारंभिक|सुरुवातीचा) प्रतीक्षा (?:कालावधी|काळ)"),
    "waiting_specific": v.label(
        r"(?:Specific|Specified|Named|Listed) (?:Diseases?|Illness(?:es)?|Ailments?|Conditions?|Procedures?)(?: ?(?:\/|and|&) ?(?:Procedures?|Surger(?:y|ies)|Treatments?))? Waiting Period",
        r"Waiting Period ?(?:[-–:(]|for)? ?(?:the )?(?:Specific|Specified|Named|Listed) (?:Diseases?|Illness(?:es)?|Ailments?|Conditions?|Procedures?)(?: ?(?:\/|and|&) ?(?:Procedures?|Surger(?:y|ies)|Treatments?))?\)?",
        r"(?:विशिष्ट|निर्दिष्ट|सूचीबद्ध) (?:बीमारी|बीमारियों|रोग|रोगों)(?: की| के लिए)? प्रतीक्षा अवधि", r"(?:विशिष्ट|निर्दिष्ट) (?:आजार|आजारांसाठी|आजारांचा|रोग) प्रतीक्षा (?:कालावधी|काळ)"),
    "waiting_pre_existing": v.label(
        r"(?:Pre-?[ ]?existing (?:Diseases?|Conditions?|Illness(?:es)?)|PED)(?: \(PED\))? Waiting(?: Period)?", r"Waiting Period ?(?:[-–:(]|for)? ?(?:Pre-?[ ]?existing (?:Diseases?|Conditions?|Illness(?:es)?)|PED)\)?",
        r"Pre-?[ ]?existing (?:Diseases?|Conditions?|Illness(?:es)?)", "PED", r"(?:पहले से मौजूद|पूर्व-?[ ]?विद्यमान|पूर्व-?[ ]?मौजूद) (?:बीमारी|बीमारियों|रोग|रोगों)(?: की| के लिए)?(?: प्रतीक्षा अवधि)?",
        r"(?:आधीपासून असलेल्या|पूर्वीपासून असलेल्या|पूर्व-?[ ]?विद्यमान) (?:आजार|आजारांचा|आजारांसाठी|आजाराचा)(?: प्रतीक्षा (?:कालावधी|काळ))?"),
}
_OTHERS = v.label(
    r"(?:Policy ?holder|Insured|Proposer|Nominee|Member|Customer|Agent|Branch|Relation(?:ship)?|Age|Gender|Sex|Date of Birth|DOB|Premium|GST|Plan|Product|Address|Name|Cumulative Bonus|No Claim Bonus|Grievance)[A-Za-z\x20]{0,25}",
    r"(?:बीमाधारक|विमाधारक|नामित|आयु|उम्र|वय|प्रीमियम|हप्ता|योजना|पता|पत्ता|नाम|नाव)[\u0900-\u097F\x20]{0,20}")
EVERY_LABEL = v.union([*LABELS.values(), _OTHERS])

_EARLIER = re.compile(
    r"(?:Previous|Prev\.?|Expiring|Prior|Earlier|Last Year'?s?|Old|Ported|Portability|पिछली|पूर्व|मागील|आधीची)[ \t]+(?:Policy|Policies|Insurer|Insurance|Period|Sum|Details|पॉलिसी|बीमा|विमा)", re.IGNORECASE)
_ID = re.compile(r"[A-Z0-9][A-Z0-9/\-. ]{2,39}")
_ONE_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9/\-.]{2,39}")
_DURATION = r"(?<![0-9])[0-9]{1,3}[ \t]*(?:days?|months?|years?|yrs?|दिन|दिवस|माह|महीने|महिने|वर्षे?|साल)(?![A-Za-z\u0900-\u097F])"
_NONE = r"^\W*(?:nil|none|no\b|not applicable|n\.?a\.?|waived|शून्य|नहीं|नाही|लागू नहीं|लागू नाही)"
_LIMIT_WORDS = (r"[0-9]", _NONE, r"actuals?|unlimited|any room|single|private|shar(?:ed|ing)|twin|general|deluxe|कोई सीमा नहीं|मर्यादा नाही|वास्तविक|निजी|खाजगी|सामान्य")
_SHORT_VALUE = re.compile(rf"{_DURATION}|[0-9]{{1,3}}[ \t]*%|No|Nil|None|(?:Single|Twin|Shared|General|Private|Any)(?:[ \t]+[A-Za-z/]+){{0,4}}", re.IGNORECASE)
_NIL = re.compile(r"^\W*nil", re.IGNORECASE)
_TITLE = re.compile(r"schedule|certificate|wording|policy|proposal|अनुसूची|प्रमाणपत्र|पॉलिसी|परिशिष्ट|योजना", re.IGNORECASE)
_COMPANY = re.compile(r"Ltd|Limited|Compan|Corporation|लिमिटेड|लि\.|कंपनी|कम्पनी|निगम|मर्यादित", re.IGNORECASE)

_ISSUED_BY = re.compile(r"^(?:(?:issued|underwritten|insured|provided)[ \t]+(?:by|with)|thank[ \t]+you[ \t]+for[ \t]+(?:choosing|insuring[ \t]+with)|welcome[ \t]+to|(?:for[ \t]+and[ \t]+)?on[ \t]+behalf[ \t]+of|insurer|insurance company)[ \t]*[:：\-]?[ \t]+", re.IGNORECASE)

_SUB_LIMIT = r"Sub-?[ ]?limits?|उप-?[ ]?सीमा(?:एँ|एं)?|उप-?[ ]?मर्यादा"
_SUB_LIMIT_HEADING = re.compile(rf"\W*(?:[0-9A-Za-z]{{1,3}}[.)][ \t]*)?(?:(?:Disease|Treatment|Procedure|Illness)[ \-]?(?:wise)?[ \t]+)?(?:{_SUB_LIMIT})(?:[ \t]*\([^()\n]{{0,60}}\)|[ \t]+(?:applicable|under the policy|on treatments?|लागू))?[ \t]*[:：]?\W*", re.IGNORECASE)
_TREATMENT = r"(?:Cataract|Hernia|Hysterectomy|(?:Joint|Knee|Hip)[ \t]+Replacement|Maternity|Dialysis|Chemotherapy|Angioplasty|(?:Kidney|Gall[ ]?bladder)[ ]Stones?|Piles|AYUSH|Modern[ \t]+Treatments?|Ambulance)"
_NAMED_SUB_LIMIT = re.compile(rf"(?:^(?:\W*[0-9A-Za-z]{{1,2}}[.)])?\W*{_TREATMENT}\b[^:：|\n]{{0,40}}[ \t](?:limit|capping|cap)|(?:{_SUB_LIMIT})[ \t]*(?:for|on|[-–:(]|के लिए)[ \t]*[^:：|\n]{{3,60}}|[^:：|\n]{{3,60}}?[ \t]+(?:{_SUB_LIMIT}))$", re.IGNORECASE)
_BULLET = re.compile(r"^(?:\(?[0-9A-Za-z]{1,2}[.)]|[-•*·▪●►])[ \t]*")
_MAX_LINES = 30


def _number(text: str, slot: Slot):
    cell = (whole_cell(text, slot) or "").rstrip(".,;")
    m = _ID.fullmatch(cell) or _ONE_ID.match(cell)
    value = m.group().rstrip(".,;- ") if m else ""
    return (value, slot.start + len(value)) if sum(c.isdigit() for c in value) >= 3 else None


def without_earlier_policies(text: str) -> str:
    """The text without rows and tables about the policy before this one. A table ends at an empty line."""
    spans, lines = [], text.split("\n")
    at, inside = 0, False
    for line in lines:
        m = _EARLIER.search(line[:300])
        if not line.strip():
            inside = False
        elif m:
            before = line[: m.start()]
            alone = not re.search(r"[:：|]|[ \t]{2,}", line[m.end() :].rstrip()) and not re.search(r"[0-9]{3}", line)
            inside = inside or (alone and not before.strip(" \t0-9.)-•*"))
            spans.append((at + m.start(), at + len(line)))
        elif inside:
            spans.append((at, at + len(line)))
        at += len(line) + 1
    return v.blanked(text, spans)


def labels_on(text: str) -> int:
    """How many different things of a schedule have a value on this page."""
    return sum(any(True for _ in slots(text, pattern, EVERY_LABEL)) for name, pattern in LABELS.items() if name not in ("period_start", "period_end", "inception"))


def _dates(text: str, original: str) -> Dict[str, LetterFact]:
    starts, ends = [], []
    for slot in slots(text, LABELS["period"], EVERY_LABEL):
        pair = v.two_dates(text, slot)
        if pair and pair[0] < pair[1]:
            words = v.quote(original, slot, pair[2])
            starts.append((pair[0], words))
            ends.append((pair[1], words))
    if not starts:
        for slot in slots(text, LABELS["period_start"], EVERY_LABEL):
            pair = v.two_dates(text, slot) if slot.label.casefold().endswith("from") else None
            first = (pair[0], v.quote(original, slot, pair[2])) if pair and pair[0] < pair[1] else None
            got = v.one_date(text, slot)
            if first:
                starts.append(first)
                ends.append((pair[1], first[1]))
            elif got:
                starts.append((got[0], v.quote(original, slot, got[1])))
        ends = ends or v.read_slots(text, original, LABELS["period_end"], EVERY_LABEL, v.one_date)
    start, end = fact_from(starts), fact_from(ends)
    if start.value and end.value and start.value >= end.value:
        start = end = LetterFact.not_found()  # one of them was misread, and nothing says which
    first = fact_from(v.read_slots(text, original, LABELS["first_inception"], EVERY_LABEL, v.one_date))
    if first.state is FactState.NOT_FOUND and start.value:
        # "Inception date" alone may mean this year's policy. It is the first one only when it lies a policy year or more before.
        plain = [r for r in v.read_slots(text, original, LABELS["inception"], EVERY_LABEL, v.one_date) if _days(r[0], start.value) >= 360]
        first = fact_from(plain)
    if first.value and start.value and first.value > start.value:
        first = LetterFact.not_found()
    return {"period_start": start, "period_end": end, "first_inception_date": first}


def _days(first: str, second: str) -> int:
    return (date.fromisoformat(second) - date.fromisoformat(first)).days


def _policy_number(text: str, original: str) -> LetterFact:
    readings = [(original[a : a + len(value)], words) for value, words, a in _numbers(text, original)]
    return fact_from(readings) if readings else read_fields(original if text == original else _merged(text, original)).policy_number


def _numbers(text: str, original: str) -> List[Tuple[str, str, int]]:
    out = []
    for slot in slots(text, LABELS["policy_number"], EVERY_LABEL):
        got = _number(text, slot)
        if got:
            out.append((got[0], v.quote(original, slot, got[1]), slot.start))
    return out


def _merged(text: str, original: str) -> str:
    """The original with the parts empty that are empty in ``text``."""
    return "".join(o if t != " " else " " for t, o in zip(text, original))


def _insurer(original: str) -> LetterFact:
    lines = [ln for ln in original.split("\n") if not _TITLE.search(ln) or _COMPANY.search(ln)]
    fact = read_insurer_name("\n".join(lines).replace("|", "\n"))
    name = _ISSUED_BY.sub("", fact.value or "")
    return LetterFact.found(name, fact.quote) if name and fact.quote else fact


def _starts_its_line(text: str, slot: Slot) -> bool:
    return not text[text.rfind("\n", 0, slot.label_start) + 1 : slot.label_start].strip(" \t-•*|")


def _sub_limits(text: str, original: str) -> List[PrintedLine]:
    out: List[PrintedLine] = []
    under_heading = False
    for row in rows(text):
        parts = cells(text, row)
        line = text[row.start : row.end].strip()
        printed = original[row.start : row.end].strip()
        if len(out) >= _MAX_LINES:
            break
        if _SUB_LIMIT_HEADING.fullmatch(line):
            under_heading = True
            continue
        name, limit = _name_and_limit(text, original, parts)
        if name and _NAMED_SUB_LIMIT.search(name):
            out.append(PrintedLine(kind="sub_limit", text=printed, name=_BULLET.sub("", name), limit=limit))
        elif under_heading and (EVERY_LABEL.match(_BULLET.sub("", line)) or len(line) > 160):
            under_heading = False
        elif under_heading and name and re.search(r"[0-9]", limit):
            out.append(PrintedLine(kind="sub_limit", text=printed, name=_BULLET.sub("", name), limit=limit))
        elif under_heading and re.search(r"[0-9]", line):
            out.append(PrintedLine(kind="sub_limit", text=printed))
        elif under_heading and not re.search(r"particulars|limit|treatment|procedure|सीमा|मर्यादा", line, re.IGNORECASE):
            under_heading = False
    return out


def _name_and_limit(text: str, original: str, parts: Sequence[Tuple[int, int]]) -> Tuple[str, str]:
    if not parts:
        return "", ""
    first = original[parts[0][0] : parts[0][1]]
    if re.fullmatch(r"\W*[0-9]{1,2}\W*", first) and len(parts) > 2:  # a column of serial numbers
        parts = parts[1:]
        first = original[parts[0][0] : parts[0][1]]
    m = re.match(r"([^:：]{3,80}?)[ \t]*(?:[:：]|[ \t][\-–][ \t]|\.{3,})[ \t]*(\S.*)$", first)
    if m:
        return m.group(1), original[parts[0][0] + m.start(2) : parts[-1][1]]
    return (first, original[parts[1][0] : parts[-1][1]].lstrip(":：-– ")) if len(parts) > 1 else ("", "")


def read_policy_schedule(text: str, original: str) -> Tuple[Dict[str, LetterFact], List[PrintedLine]]:
    """The schedule's values. ``text`` is the digit-normalised twin of ``original``."""
    text = without_earlier_policies(text)
    original = _merged(text, original)

    def printed(name: str, *needed: str) -> LetterFact:
        got = []
        for slot in slots(text, LABELS[name], EVERY_LABEL):
            limited = re.search(r"(?:to|at)$", slot.label, re.IGNORECASE)  # "Room rent restricted to Rs. 4,000 per day"
            # "Co-payment No" with one space between is a row of a form; "Co-payment of 20% applies when ..." is a sentence.
            short = _starts_its_line(text, slot) and _SHORT_VALUE.fullmatch(text[slot.start : slot.end].strip())
            value = v.text_that(*needed)(text, replace(slot, marked=True) if limited or short else slot)
            if value and name == "waiting_pre_existing" and _NIL.match(value[0]) and not re.search("waiting|प्रतीक्षा", slot.label, re.IGNORECASE):
                continue  # a column of the diseases each person has, not of the time to wait
            if value:
                got.append((original[slot.start : value[1]].strip(" \t|:"), v.quote(original, slot, value[1])))
        return v.written(got)

    return {
        "insurer_name": _insurer(original),
        "policy_number": _policy_number(text, original),
        **_dates(text, original),
        "continuous_cover_years": fact_from(v.read_slots(text, original, LABELS["years"], EVERY_LABEL, v.whole_years)),
        "sum_insured": fact_from(v.read_slots(text, original, LABELS["sum_insured"], EVERY_LABEL, v.one_amount)),
        "room_rent_limit": printed("room", *_LIMIT_WORDS),
        "co_payment": printed("co_payment", r"[0-9][ \t]*(?:%|per ?cent|प्रतिशत|टक्के)", _NONE),
        "waiting_initial": printed("waiting_initial", _DURATION, _NONE),
        "waiting_specific": printed("waiting_specific", _DURATION, _NONE),
        "waiting_pre_existing": printed("waiting_pre_existing", _DURATION, r"^\W*(?:nil|waived|no waiting|covered from)"),
    }, _sub_limits(text, original)

