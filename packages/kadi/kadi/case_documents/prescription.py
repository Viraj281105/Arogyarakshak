"""
A printed prescription: each medicine line with its name, strength, form and instruction as printed (ADR-077).

Nothing is explained or corrected here. Every line of the medicine part is either read as a medicine or given back as ``unread``, and so
is a line outside that part that names a strength or a form. A medicine to stop or to avoid is always ``unread``: it must not look
prescribed. Handwriting is not read.
"""

import re
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

from kadi.case_documents import values as v
from kadi.case_documents.models import PrintedLine
from kadi.case_documents.places import doctor_at_the_top, doctors_after
from kadi.case_documents.slots import Row, cells, rows
from kadi.denial_letter.fields import normalise_digits
from kadi.denial_letter.letter_date import date_at, letter_date
from kadi.denial_letter.models import FactState, LetterFact, fact_from

_DOCTOR = v.label(r"(?:Doctor|Consultant|Physician|Prescribed by|Prescriber)(?:'s Name| Name)?", r"(?:डॉक्टर|चिकित्सक)(?: का नाम|ांचे नाव)?")
_VISIT = v.label(r"(?:Visit|Prescription|Consultation|OPD) Date", r"Date of (?:Visit|Prescription|Consultation)")
_EVERY_LABEL = v.union([_DOCTOR, _VISIT, v.label(r"(?:Patient|Name|Age|Sex|Gender|Date|Reg|Address|Weight|Diagnosis|नाम|नाव|आयु|उम्र|वय|दिनांक|पता)[A-Za-z\x20]{0,20}")])

_NOT_A_LETTER = r"(?![A-Za-z\u0900-\u097F])"
_FORM = (
    r"(?:Tab(?:let)?s?|Cap(?:sule)?s?|Syrups?|Syp|Syr|Inj(?:ection)?s?|Susp(?:ension)?|(?:Eye|Ear|Nasal|Oral)[ \t]+(?:Drops?|Ointment)|E/[DO]|Drops?|Ointment|Oint|Cream|Gel|Lotion|"
    r"(?:Metered[ \t]+Dose[ \t]+)?Inhaler|Rotacaps?|Respules?|Sachets?|Powder|Pdr|Spray|Suppository|Solution|Soln|Patch|Vial|Amp(?:oule)?|"
    r"टैबलेट|टेबलेट|गोली|गोलियाँ|कैप्सूल|सिरप|इंजेक्शन|मरहम|क्रीम|टॅबलेट|गोळी|गोळ्या|कॅप्सूल|मलम|थेंब|ड्रॉप्स|इनहेलर)" + _NOT_A_LETTER)
_NUMBER = r"[0-9]+(?:[.,][0-9]+)*"
_UNIT = r"(?:mcg|µg|ug|mg|gms?|g|ml|I\.?U\.?|units?|%(?:[ \t]*w/[wv])?|meq|mmol|मि\.?ग्रा\.?|मिग्रा|एमजी|मिली|मि\.?ली\.?|ग्राम|युनिट)"
_STRENGTH = re.compile(
    rf"(?<![0-9A-Za-z./]){_NUMBER}[ \t]*(?:{_UNIT})?(?:[ \t]*[+/][ \t]*{_NUMBER}[ \t]*(?:{_UNIT})?){{0,3}}(?<=[A-Za-z.%\u0900-\u097F])(?:[ \t]*/[ \t]*(?:{_NUMBER}[ \t]*)?(?:ml|vial|tab|dose|puff|actuation|hr)s?)?{_NOT_A_LETTER}(?![0-9])", re.IGNORECASE)
_DOSE = re.compile(
    rf"(?<![0-9A-Za-z./]) (?:"
    rf"[0-9½¼](?:/[0-9])?[ \t]*[-–—][ \t]*[0-9½¼](?:/[0-9])?(?:[ \t]*[-–—][ \t]*[0-9½¼](?:/[0-9])?){{1,2}}(?![0-9])"
    rf"|(?:[1-4½][ \t]+)?(?:O\.?D|B\.?I?\.?D|T\.?D\.?S|T\.?I\.?D|Q\.?I\.?D|Q\.?D\.?S|H\.?S|S\.?O\.?S|P\.?R\.?N|STAT|q[ \t]?[0-9]{{1,2}}[ \t]?h(?:rly|ourly)?)\.?{_NOT_A_LETTER}"
    rf"|(?:once|twice|thrice|daily|weekly|every|at[ \t]+(?:bed[ \t]?time|night)|before|after|with[ \t]+(?:food|meals?)|as[ \t]+(?:needed|required|directed)|when[ \t]+(?:needed|required)|if[ \t]+(?:needed|pain|fever)|apply|take|instil+|inhale|in[ \t]+the[ \t]+(?:morning|evening|night)|morning|night|for|to|till|until|continue|S/C|I/?M|I/?V|L/A){_NOT_A_LETTER}"
    rf"|(?:one|two|half|[0-9½]{{1,2}}(?:\.[0-9]{{1,2}})?)[ \t]+(?:tab(?:let)?s?|cap(?:sule)?s?|puffs?|drops?|tsp|teaspoons?|times?|ml|मिली|मि\.ली\.?|sachets?|गोली|गोलियाँ|गोळी|गोळ्या|बूँद|थेंब|चम्मच|चमचा|चमचे|बार|वेळा){_NOT_A_LETTER}"
    rf"|[x×][ \t]*[0-9]{{1,3}}|[0-9]{{1,3}}[ \t]*(?:days?|weeks?|months?|दिन|दिवस|हफ़्ते|हफ्ते|आठवडे|महीने|महिने)(?![A-Za-z])"
    rf"|(?:दिन[ \t]+में|दिवसातून|रोज|रोज़|सुबह|शाम|रात|सकाळी|दुपारी|संध्याकाळी|रात्री|दोपहर|एक|दो|दोन|तीन|खाने|जेवण\S*|भोजन|ज़रूरत|जरूरत|गरज\S*|आवश्यकता|सोते|झोपताना)(?![\u0900-\u097F])"
    r")".replace(" (?:", "(?:", 1), re.IGNORECASE)

_START = re.compile(
    r"^\W*(?:(?-i:R[xX]|R/)|℞|Medicines?(?:[ \t]+(?:prescribed|advised))?|Medications?|Prescription|Drugs?|Treatment(?:[ \t]+advised)?|Rx|दवाएँ|दवाइयाँ|दवाएं|दवाइयां|दवा|औषधे|औषध[ \t]*योजना)[ \t]*[:：\-]?\W*$", re.IGNORECASE)
_RX_FIRST = re.compile(r"^[ \t]*(?:(?-i:R[xX])|℞)[ \t]*[:：.\-]?[ \t]+")
_HEADING_CELL = re.compile(
    r"^(?:S(?:r|l)?\.?[ \t]*(?:No\.?)?|No\.?|#|(?:Name[ \t]+of[ \t]+(?:the[ \t]+)?)?(?:Medicines?|Drugs?|Medication|Item)(?:[ \t]*(?:Name|/[ \t]*Strength))?|Strength|Form|Type|Dos(?:e|age)|Frequency|Instructions?|Directions?|Duration|Days|Qty|Quantity|Timing|When|Route|Remarks?|"
    r"दवा(?:[ \t]*का[ \t]*नाम)?|औषध(?:ाचे[ \t]*नाव)?|मात्रा|क्षमता|प्रकार|रूप|खुराक|डोस|अवधि|कालावधी|कब|केव्हा|निर्देश|सूचना|क्र\.?|क्रम|दिन|दिवस)$", re.IGNORECASE)
_END = re.compile(
    r"^\W*(?:Advice|Advised|Review|Follow|Next[ \t]+visit|Signature|Sign\b|Signed|Tests?\b|Investigations?|Lab\b|Diet|Note|Notes|Dr\b|Doctor|Regn?\b|Stamp|Valid|Substitut|Generic|Dispense|Refill|Come[ \t]+back|Revisit|Drink|Avoid|Rest\b|Emergency|Thank|Print|This[ \t]|"
    r"सलाह|सल्ला|पुनः|पुन्हा|फिर|हस्ताक्षर|स्वाक्षरी|सही|जाँच|जांच|तपासणी|अगली|पुढील|डॉ|परहेज|आराम|टीप|नोट)", re.IGNORECASE)
_RULE = re.compile(r"^[\W_]+$")
_NUMBERED = re.compile(r"^[ \t]*(?:\(?[0-9]{1,2}[.):]|[0-9]{1,2}(?=[ \t]{2,})|[-•*·▪●►])[ \t]*")
_NAME = re.compile(r"[A-Za-z\u0900-\u097F][A-Za-z\u0900-\u097F'’.\-]*(?:(?<=[A-Za-z\-])[0-9]{1,4}(?![0-9A-Za-z]))?(?:[ \t+/&]+(?:[A-Za-z\u0900-\u097F][A-Za-z\u0900-\u097F'’.\-]*[0-9]{0,3}|[0-9]{1,4}(?![0-9A-Za-z.,])|\([A-Za-z\u0900-\u097F \t+]{2,60}\)))*")
_BROKEN_WORD = re.compile(r"[A-Za-z][0-9@$|!~^{}\[\]_]+[A-Za-z]|[@$|!~^{}\[\]_<>]")
_LEADING_FORM = re.compile(rf"[ \t]*(?:(?P<form>{_FORM}|(?-i:[TC])(?=\.[ \t]*(?-i:[A-Z][a-z])))\.?)[ \t]*[-:]?[ \t]*", re.IGNORECASE)
_ONLY_A_VOLUME = re.compile(rf"{_NUMBER}[ \t]*(?:ml|मिली|मि\.?ली\.?)", re.IGNORECASE)
_ONLY_A_NUMBER = re.compile(r"^[ \t]*\(?[0-9]{1,2}[.):]?[ \t]*$")
_JOINED = re.compile(r"[ \t]*(?:[+&]|and(?![a-z])|और|एवं|आणि|व(?![\u0900-\u097F]))[ \t]*(?=[^\W\d_])", re.IGNORECASE)
_STOP = re.compile(
    r"(?<![A-Za-z])(?:stop(?:ped)?|discontinue[ds]?|do[ \t]+not|don'?t|avoid|withh[eo]ld|(?:on[ \t]+)?hold|omit|allerg(?:y|ic|ies)|not[ \t]+to[ \t]+(?:be|take)|contra-?indicated)(?![A-Za-z])"
    r"|(?<![\u0900-\u097F])(?:बंद|न[ \t]+लें|मत|ना[ \t]+लें|नका|टाळा|थांबवा|एलर्जी|ॲलर्जी|अॅलर्जी)(?![\u0900-\u097F])", re.IGNORECASE)
# Without a form, a strength or a number before it, a line is a medicine only when it says how often: "Repeat X-ray after 5 days" does not.
_HOW_OFTEN = re.compile(
    r"[0-9½¼][ \t]*[-–—][ \t]*[0-9½¼]|(?<![A-Za-z])(?:O\.?D|B\.?I?\.?D|T\.?D\.?S|T\.?I\.?D|Q\.?I\.?D|H\.?S|S\.?O\.?S|P\.?R\.?N|once|twice|thrice|daily|weekly|times)(?![A-Za-z])"
    r"|दिन[ \t]+में|दिवसातून|रोज|सुबह|शाम|रात|सकाळी|संध्याकाळी|रात्री", re.IGNORECASE)
_MAX_CONTINUED = 3
_OPENING_ROWS = 8
_MAX_LINE = 300


@dataclass
class _Parts:
    name: str
    strength: Optional[str]
    form: Optional[str]
    dose: Optional[str]
    combined: bool = False  # the name holds several medicines, each with its strength


def _tidy(words: Optional[str]) -> Optional[str]:
    cleaned = " ".join((words or "").split()).strip(" ,;:|-–—")
    return cleaned or None


def _is_a_name(words: Optional[str]) -> bool:
    return bool(
        words and _NAME.fullmatch(words) and not _BROKEN_WORD.search(words)
        and len(re.findall(r"[A-Za-z]|[\u0900-\u097F]", words)) >= 3 and len(words.split()) <= 8)


def _strength_at(body: str, at: int) -> Optional["re.Match[str]"]:
    """The first strength. A volume alone ("15 ml") is what to take, not how strong it is."""
    return next((m for m in _STRENGTH.finditer(body, at) if not _ONLY_A_VOLUME.fullmatch(m.group())), None)


def _whole_combination(body: str, at: int, strength: "re.Match[str]") -> Optional[int]:
    """Where "Metformin 500 mg + Glimepiride 2 mg" ends. Its first part alone would be another medicine."""
    end = strength.end()
    while joined := _JOINED.match(body, end):
        following = _strength_at(body, joined.end())
        if following is None or not _is_a_name(_tidy(body[joined.end() : following.start()])):
            return None if end == strength.end() else end
        end = following.end()
    if end == strength.end() and not re.search(r"[0-9][ \t]*(?:[+&]|and(?![a-z]))", body[at : strength.start()], re.IGNORECASE):
        return None
    return end


def _from_a_line(line: str, printed: Optional[str] = None) -> Optional[_Parts]:
    """The parts of "1. Tab. Paracetamol 650 mg  1-0-1  x 5 days", cut out of ``printed`` (the same line in its own digits). None when
    the line does not say which medicine it is."""
    skipped = _NUMBERED.match(line).end() if _NUMBERED.match(line) else 0
    body, original = line[skipped:], (printed or line)[skipped:]
    lead = _LEADING_FORM.match(body)
    at = lead.end() if lead else 0
    form = lead.group("form") if lead else None
    strength, dose = _strength_at(body, at), _DOSE.search(body, at)
    while strength and dose and strength.start() < dose.start() < strength.end():
        dose = _DOSE.search(body, strength.end())
    if strength and dose and strength.start() > dose.start():  # "take 5 mg": part of the instruction
        strength = None
    whole = _whole_combination(body, at, strength) if strength else None
    if whole:
        name, after = _tidy(original[at:whole]), whole
        if _BROKEN_WORD.search(re.sub(r"[ \t]*[+/&][ \t]*", " ", name or "")) or not _NAME.match(name or ""):
            return None
        strength, dose = None, _DOSE.search(body, whole)
    else:
        name_end = min([m.start() for m in (strength, dose) if m], default=len(body))
        words = body[at:name_end]
        if not form:  # "Paracetamol tablet 650 mg", "Paracetamol 650 mg tablet 1-0-1"
            inside = re.search(rf"(?<=[ \t(])({_FORM})\)?[ \t.:\-–]*$", words, re.IGNORECASE)
            if inside:
                form, words = inside.group(1), words[: inside.start()].rstrip(" (")
        name = _tidy(original[at : at + len(words)])
        if not _is_a_name(_tidy(words)):
            return None
        after = strength.end() if strength else name_end
    between = body[after : dose.start()] if dose else body[after:]
    if not form:
        beside = re.match(rf"[ \t(]*({_FORM})[).]?", between, re.IGNORECASE)
        if beside:
            form = beside.group(1)
            after += beside.end()
    if not (form or strength or whole or skipped) and not (dose and _HOW_OFTEN.search(body)):
        return None
    rest = _tidy(original[after:])
    if rest and not dose and not re.search(r"[0-9]", rest) and len(rest) < 3:
        rest = None
    return _Parts(name or "", _tidy(original[strength.start() : strength.end()]) if strength else None, form, rest, bool(whole))


def _medicines_on(line: str) -> List[int]:
    """Where each medicine of "Tab A 500 mg OD  Tab B 10 mg HS" starts. Two on one line must not become one."""
    starts = [0]
    for m in re.compile(rf"(?<=[ \t,;]){_FORM}\.?[ \t]+(?=[^\W\d_])").finditer(line):  # as printed: "Tab", not "1 tab"
        before, rest = line[starts[-1] : m.start()], line[m.start() :]
        if re.search(r"[0-9½¼][ \t]*$", before) or _DOSE.match(line, m.end()) or not (_strength_at(before, 0) or _DOSE.search(before)):
            continue
        parts = _from_a_line(rest)
        if parts and (parts.strength or parts.combined or parts.dose):
            starts.append(m.start())
    return starts


def _is_a_heading(text: str, row: Row) -> bool:
    parts = [text[a:b].strip(" .:|") for a, b in cells(text, row)]
    return len(parts) >= 2 and sum(bool(_HEADING_CELL.match(p)) for p in parts) >= max(2, len(parts) - 1)


def _columns(text: str, row: Row) -> List[str]:
    """What each column of a table of medicines holds."""
    kinds = []
    for a, b in cells(text, row):
        words = text[a:b].strip(" .:|").casefold()
        if re.search(r"medicine|drug|medication|item|दवा|औषध", words):
            kinds.append("name")
        elif re.search(r"strength|क्षमता", words):
            kinds.append("strength")
        elif re.search(r"^(?:form|type|प्रकार|रूप)$", words):
            kinds.append("form")
        elif re.search(r"^(?:s(?:r|l)?\.?[ \t]*(?:no\.?)?|no\.?|#|क्र\.?|क्रम|qty|quantity)$", words):
            kinds.append("skip")
        else:
            kinds.append("dose")
    return kinds


def _from_columns(text: str, original: str, row: Row, columns: List[str]) -> Optional[_Parts]:
    found = cells(text, row)
    if len(found) != len(columns) or "name" not in columns:
        return None
    held: Dict[str, List[str]] = {"name": [], "strength": [], "form": [], "dose": [], "skip": []}
    for (a, b), kind in zip(found, columns):
        held[kind].append(original[a:b].strip())
    first = " ".join(held["name"])
    parts = _from_a_line(normalise_digits(first), first) or (_Parts(first, None, None, None) if _is_a_name(first) else None)
    if parts is None:
        return None
    if held["strength"]:
        parts.strength = " ".join(held["strength"])
    if held["form"]:
        parts.form = " ".join(held["form"])
    dose = " ".join(w for w in held["dose"] if w.strip(" -–"))
    parts.dose = _tidy(" ".join(w for w in (parts.dose, dose) if w))
    return parts


def _goes_with(last: PrintedLine, line: str, printed: str) -> Optional[PrintedLine]:
    """The medicine above, with the strength or the instruction printed on the line below it."""
    words = line.strip(" \t-–•*(")
    if last.kind != "medicine" or last.text.count("\n") >= _MAX_CONTINUED or re.match(_FORM, words, re.IGNORECASE):
        return None
    strength = _strength_at(words, 0)
    if strength and strength.start() == 0 and not last.strength and not last.dose:
        rest = printed.strip(" \t-–•*(")
        return last.model_copy(update={
            "text": f"{last.text}\n{printed}", "strength": _tidy(rest[: strength.end()]), "dose": _tidy(rest[strength.end() :])})
    if _DOSE.match(words):
        return last.model_copy(update={"text": f"{last.text}\n{printed}", "dose": _tidy(f"{last.dose or ''} {printed}")})
    return None


def medicine_lines(text: str, original: str) -> List[PrintedLine]:
    """The medicines in order, and an ``unread`` line for each one that is not understood."""
    lines = rows(text)
    first = next((k for k, row in enumerate(lines) if _opens(text, row)), None)
    if first is None:
        first = next((k for k, row in enumerate(lines) if _looks_like_a_medicine(text, row)), len(lines))
    out: List[PrintedLine] = []
    columns: Optional[List[str]] = None
    started, inside, number = False, False, ""

    def unread(printed: str) -> None:
        out.append(PrintedLine(kind="unread", text=printed))

    for k, row in enumerate(lines):
        if k == first:
            started = inside = True
        line = text[row.start : min(row.end, row.start + _MAX_LINE)]
        rx = _RX_FIRST.match(line) if inside else None
        start = row.start + (rx.end() if rx else 0)
        line, printed = text[start : row.end], original[start : row.end].strip()
        names_one = _names_a_medicine(line)
        if not printed or _RULE.match(printed) or _START.match(line):
            continue
        if _STOP.search(line) and (names_one or (inside and not _END.match(line))):
            unread(printed)
            continue
        if inside and _is_a_heading(text, row):
            columns = _columns(text, row)
            continue
        if _END.match(line) and not _looks_like_a_medicine(text, row):
            inside = False
        if not inside:
            if started and _looks_like_a_medicine(text, row):
                inside = True  # the advice was between two medicines
            else:
                if names_one:
                    unread(printed)
                continue
        if rx and not _looks_like_a_medicine(text, Row(start, row.end)):
            continue  # "Rx   Patient: ...   Date: ..."
        if _ONLY_A_NUMBER.match(line):
            if number:
                unread(number)
            number = printed
            continue
        number = ""
        in_columns = _from_columns(text, original, row, columns) if columns else None
        if in_columns:
            out.append(_medicine(printed, in_columns))
            continue
        added = _goes_with(out[-1], line, printed) if out else None
        if added:
            out[-1] = added
            continue
        cuts = [*_medicines_on(line), len(line)]
        for a, b in zip(cuts, cuts[1:]):
            piece = original[start + a : start + b]
            parts = _from_a_line(line[a:b].rstrip(" ,;"), piece)
            if parts:
                out.append(_medicine(piece.strip(" ,;"), parts))
            else:
                unread(piece.strip())
    if number:
        unread(number)
    return out


def _medicine(printed: str, parts: _Parts) -> PrintedLine:
    return PrintedLine(kind="medicine", text=printed, name=parts.name, strength=parts.strength, form=parts.form, dose=parts.dose)


def _names_a_medicine(line: str) -> bool:
    """Whether a line outside the medicine part may still be about one: it has a strength, or it starts with a form."""
    return bool(_strength_at(line, 0) or re.match(rf"\W*(?:[0-9]{{1,2}}[.)][ \t]*)?{_FORM}\.?[ \t]+[^\W\d_]", line, re.IGNORECASE))


def _opens(text: str, row: Row) -> bool:
    line = text[row.start : row.end]
    return bool(_START.match(line) or _RX_FIRST.match(line) or _is_a_heading(text, row))


def _looks_like_a_medicine(text: str, row: Row) -> bool:
    line = text[row.start : min(row.end, row.start + _MAX_LINE)]
    numbered = _NUMBERED.match(line)
    body = line[numbered.end() if numbered else 0 :]
    if re.match(rf"[ \t]*{_FORM}", body, re.IGNORECASE):
        return bool(_from_a_line(line))
    parts = _from_a_line(line)
    return bool(parts and (parts.strength or parts.combined) and (parts.dose or numbered))


def _date_at_the_top(text: str, original: str) -> LetterFact:
    """"OPD  24.09.2026   Name": a date that is a cell of its own in the head."""
    found = []
    for row in rows(text)[:_OPENING_ROWS]:
        for a, b in cells(text, row):
            got = date_at(text, a)
            if got and got[1] >= b:
                found.append((got[0], original[a:b]))
    return fact_from(found)


def read_prescription(text: str, original: str) -> Tuple[Dict[str, LetterFact], List[PrintedLine]]:
    dated = fact_from(v.read_slots(text, original, _VISIT, _EVERY_LABEL, v.one_date))
    if dated.state is FactState.NOT_FOUND:
        dated = letter_date(text, original)
    labelled = doctors_after(text, original, _DOCTOR, _EVERY_LABEL)
    return {
        "prescription_date": dated if dated.state is not FactState.NOT_FOUND else _date_at_the_top(text, original),
        "prescriber": labelled if labelled.state is not FactState.NOT_FOUND else doctor_at_the_top(text, original),
    }, medicine_lines(text, original)
