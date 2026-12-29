"""
A discharge summary: where, from when to when, and the diagnosis, the procedure and the doctor as written (ADR-077).

Medical words are copied, never explained, shortened to a code or judged. A provisional diagnosis is not taken for the diagnosis.
"""

import re
from typing import Dict, List, Optional, Pattern, Tuple

from kadi.case_documents import values as v
from kadi.case_documents.models import PrintedLine
from kadi.case_documents.places import HOSPITAL, doctors_after, is_a_place, only_doctor, place_name
from kadi.case_documents.slots import Row, Slot, rows, slots
from kadi.denial_letter.models import LetterFact, fact_from, quote_from

_DATE_HI = r"(?:तिथि|तारीख|दिनांक)"

LABELS: Dict[str, "Pattern[str]"] = {
    "stay": v.label(
        r"(?:Date of )?Admission(?: Date)? ?(?:\/|&|and|to|-) ?(?:Date of )?Discharge(?: Dates?)?", r"(?:Period|Duration|Dates) of (?:Stay|Hospitali[sz]ation|Admission)", r"DOA ?(?:\/|&|-) ?DOD",
        r"(?:भर्ती|दाखल) ?(?:\/|व|और|आणि) ?(?:छुट्टी|डिस्चार्ज)(?: की| चा)?(?: (?:तिथि|दिनांक))?"),
    "admission": v.label(
        r"(?:Date|Time|Date (?:&|and|\/) Time) of (?:Admission|Adm\.?)", r"Admission Date(?: ?(?:&|and|\/) ?Time)?", r"Admission(?= ?[:：])", r"Admitted(?: on)?", r"Date of Adm(?:n|it)\.?", r"Adm\.? (?:Date|Dt\.?)", r"D\.?O\.?A\.?",
        rf"(?:भर्ती|प्रवेश|दाखिला)(?: होने)?(?: की)? {_DATE_HI}", rf"(?:दाखल|प्रवेश|भरती)(?: केल्याचा| झाल्याचा| केल्याची| झाल्याची| होण्याचा)? {_DATE_HI}"),
    "discharge": v.label(
        r"(?:Date|Time|Date (?:&|and|\/) Time) of Discharge", r"Discharge Date(?: ?(?:&|and|\/) ?Time)?", r"Discharge(?= ?[:：])", r"Discharged(?: on)?", r"Date of Disch\.?", r"Disch\.? (?:Date|Dt\.?)", r"D\.?O\.?D\.?",
        rf"(?:छुट्टी|डिस्चार्ज)(?: होने| मिलने)?(?: की)? {_DATE_HI}", rf"(?:डिस्चार्ज|सुट्टी|(?:घरी )?सोडल्याचा|(?:घरी )?सोडल्याची)(?: दिल्याचा| दिल्याची|चा|ची)? {_DATE_HI}"),
    "final_diagnosis": v.label(
        r"(?:Final|Principal|Primary|Main|Discharge|Confirmed) (?:Diagnos[ie]s|Dx)", r"Diagnos[ie]s (?:at|on) Discharge", r"(?:अंतिम|मुख्य) निदान"),
    "diagnosis": v.label(r"Diagnos[ie]s", "Dx", "निदान", "(?:रोग|रोग का|रोगाचे|आजाराचे) निदान"),
    "procedure": v.label(
        r"(?:Operative )?(?:Procedures?|Operations?|Surger(?:y|ies))(?: ?\/ ?(?:Procedures?|Operations?|Surger(?:y|ies)))?(?: (?:Performed|Done|Undertaken|Details))?", r"(?:Name|Details) of (?:the )?(?:Procedure|Operation|Surgery)(?: ?\/ ?(?:Procedure|Operation|Surgery))?(?: Performed| Done)?",
        r"Surgical Procedures?(?: Performed| Done)?", r"(?:की गई |की गयी )?(?:प्रक्रिया|सर्जरी|शल्यक्रिया|शल्य क्रिया|ऑपरेशन)", r"(?:केलेली |केलेले )?(?:शस्त्रक्रिया|प्रक्रिया|ऑपरेशन)"),
    "doctor": v.label(
        r"(?:Treating|Attending|Admitting|Primary) (?:Doctor|Consultant|Physician|Surgeon)(?:'s Name| Name)?", r"Consultant(?: ?(?:In-?[ ]?charge|Name|Doctor|Surgeon|Physician))?", r"(?:Doctor|Dr\.?|Physician)(?: |-)In-?[ ]?charge", r"Under (?:the )?Care of", r"Doctor(?: Name|'s Name)?",
        r"(?:उपचार करने वाले |इलाज करने वाले |उपचारक |प्रभारी )?(?:डॉक्टर|चिकित्सक)(?: का नाम)?", r"(?:उपचार करणारे |उपचार करणाऱ्या |तज्ज्ञ |प्रभारी )(?:डॉक्टर|डॉक्टरांचे|चिकित्सक)(?: नाव)?", "डॉक्टरांचे नाव"),
    "surgeon": v.label(r"(?:Operating |Chief )?Surgeon(?:'s Name| Name)?", r"सर्जन(?: का नाम|चे नाव)?", "शल्यचिकित्सक"),
}
# Headings and rows that end the text above them.
_OTHERS = v.label(
    r"(?:Patient|Name|Age|Sex|Gender|Address|Ward|Bed|Room|UHID|MRN|MRD|IP|IPD|Reg(?:istration)?|History|Chief|Presenting|Complaints?|Past|Clinical|Course|Hospital Course|Treatment|Investigations?|Condition|Advice|Medicines?|Medications?|Drugs?|Follow|Review|"
    r"Allerg(?:y|ies)|Examination|Vitals?|Secondary|Associated|Co-?morbidit(?:y|ies)|Provisional|Differential|Admitting|Department|Speciality|Specialty|Referred|Result|Signature|Date of (?:Surgery|Procedure|Operation|Birth)|Anaesthe(?:sia|tist)|Surgeon|Summary|Findings|Indication|Discharge (?:Advice|Medications?|Summary)|Diet|Insurance|Policy|TPA)[A-Za-z\x20/&]{0,30}",
    r"(?:मरीज|रोगी|रुग्ण|नाम|नाव|आयु|उम्र|वय|लिंग|पता|पत्ता|वार्ड|वॉर्ड|इतिहास|पूर्व|उपचार|दवा|दवाएँ|दवाइयाँ|औषधे|सलाह|सल्ला|स्थिति|स्थिती|जाँच|तपासणी|जटिलता|हस्ताक्षर|स्वाक्षरी|अस्थायी|तात्पुरते|संभावित)[\u0900-\u097F\x20]{0,30}")
EVERY_LABEL = v.union([*LABELS.values(), HOSPITAL, _OTHERS])

_EARLIER_STAY = re.compile(r"previous|earlier|last|past|prior|history|again|planned|पहले|पिछल|पूर्वी|मागील", re.IGNORECASE)
_ADMITTED_ON = re.compile(r"(?<![A-Za-z])admitted[ \t]+(?:to[ \t]+[^.\n]{1,40}?[ \t]+)?on[ \t]+", re.IGNORECASE)
_DISCHARGED_ON = re.compile(r"(?<![A-Za-z])discharged[ \t]+(?:[^.\n]{1,40}?[ \t]+)?on[ \t]+", re.IGNORECASE)
_ADMITTED_FROM = re.compile(r"(?<![A-Za-z])(?:admitted|hospitali[sz]ed)[ \t]+(?:(?:to|in|at)[ \t]+(?P<place>[^.\n]{3,60}?)[ \t]+)?from[ \t]+", re.IGNORECASE)
_ITEM = re.compile(r"^[ \t]*(?:\(?[0-9]{1,2}[.)]|[-•*·▪●►])[ \t]*")
_GOES_ON = re.compile(r"(?:[,&/+(\-–]|(?<![A-Za-z])(?:and|with|of|the|due|to|in|on|for|by|without|secondary|left|right)|और|एवं|तथा|के साथ|व|आणि|सह)$", re.IGNORECASE)
_MAX_ITEMS = 6
_MAX_TEXT = 300


def _in_a_sentence(text: str, original: str, words: "Pattern[str]") -> List[v.Reading]:
    """"She was admitted on 12 March 2026 ...", looked at only when no label gives the date. An earlier stay is left out."""
    found = []
    for m in words.finditer(text):
        got = v.date_from(text, m.end())
        if got and not _is_earlier(text, m.start()):
            found.append((got[0], quote_from(original, m.start(), got[1])))
    return found


def _is_earlier(text: str, at: int) -> bool:
    return bool(_EARLIER_STAY.search(text[max(0, at - 60) : at].rsplit(".", 1)[-1]))


def _stay(text: str, original: str) -> Dict[str, LetterFact]:
    came, left = [], []
    for slot in slots(text, LABELS["stay"], EVERY_LABEL):
        pair = v.two_dates(text, slot) or _dates_with_a_slash(text, slot)
        if pair and pair[0] <= pair[1]:
            words = v.quote(original, slot, pair[2])
            came.append((pair[0], words))
            left.append((pair[1], words))
    if not came:
        for m in _ADMITTED_FROM.finditer(text):  # "was admitted in ... from 08/07/2026 to 12/07/2026"
            first = v.date_from(text, m.end())
            second = v.second_date(text, first[1]) if first else None
            if first and second and first[0] <= second[0] and not _is_earlier(text, m.start()):
                came.append((first[0], quote_from(original, m.start(), second[1])))
                left.append((second[0], quote_from(original, m.start(), second[1])))
    came = came or v.read_slots(text, original, LABELS["admission"], EVERY_LABEL, v.one_date) or _in_a_sentence(text, original, _ADMITTED_ON)
    left = left or v.read_slots(text, original, LABELS["discharge"], EVERY_LABEL, v.one_date) or _in_a_sentence(text, original, _DISCHARGED_ON)
    return {"admission_date": fact_from(came), "discharge_date": fact_from(left)}


def _is_under(text: str, slot: Slot, row: Row, line: str) -> bool:
    """A second line of a cell: it starts where the value above it starts, and nothing stands before it."""
    column = slot.start - (text.rfind("\n", 0, slot.start) + 1)
    return column >= 8 and abs(len(line) - len(line.lstrip()) - column) <= 2


def _dates_with_a_slash(text: str, slot: Slot) -> Optional[Tuple[str, str, int]]:
    """"12-03-2026 / 15-03-2026" and "12/03/2026  15/03/2026"."""
    first = v.date_from(text, slot.start)
    gap = re.compile(r"[ \t]*(?:/|&|,|\||and|व|और|आणि)?[ \t]*").match(text, first[1]) if first else None
    second = v.date_from(text, gap.end()) if gap else None
    return (first[0], second[0], second[1]) if first and second else None


def printed_text(text: str, original: str, wanted: "Pattern[str]") -> LetterFact:
    """The words after a label or under a heading, with lines that go on and with a numbered list."""
    found = []
    lines = rows(text)
    for slot in slots(text, wanted, EVERY_LABEL):
        if not slot.marked and slot.label.isalpha() and slot.label[:1].islower():
            continue  # a sentence, not a heading
        index = next(k for k, row in enumerate(lines) if row.start <= slot.start < row.end)
        listed = bool(_ITEM.match(text[lines[index].start : lines[index].end])) and lines[index].start + 6 > slot.start - 6
        under = "\n" in text[slot.label_start : slot.start]  # a heading with its lines below
        parts, end = [original[slot.start : slot.end].strip()], slot.end
        if not re.search(r"[^\W\d_]{2}|[\u0900-\u097F]{2}", parts[0]):
            continue
        for before, row in zip(lines[index:], lines[index + 1 :]):
            line = text[row.start : row.end]
            words = line.strip()
            blank_between = text.count("\n", before.end, row.start) > 1
            if blank_between or EVERY_LABEL.match(_ITEM.sub("", words)) or re.match(r"[^:：]{1,40}[:：]", words) or len(parts) > _MAX_ITEMS or sum(map(len, parts)) > _MAX_TEXT:
                break
            item = _ITEM.match(line)
            goes_on = _GOES_ON.search(parts[-1]) or words[:1].islower()
            if goes_on and not item:
                parts[-1] = f"{parts[-1]} {original[row.start : row.end].strip()}"
            elif (item and listed) or (not item and (under or _is_under(text, slot, row, line))):
                parts.append(original[row.start : row.end].strip())
            else:
                break
            end = row.end
        value = "; ".join(_ITEM.sub("", part).strip() for part in parts)[:_MAX_TEXT].rstrip(" .;,")
        found.append((value, v.quote(original, slot, end)))
    return v.written(found)


def read_discharge_summary(text: str, original: str) -> Tuple[Dict[str, LetterFact], List[PrintedLine]]:
    doctor = doctors_after(text, original, LABELS["doctor"], EVERY_LABEL)
    final = printed_text(text, original, LABELS["final_diagnosis"])
    if doctor.state == "not_found":
        doctor = doctors_after(text, original, LABELS["surgeon"], EVERY_LABEL)
    if doctor.state == "not_found":
        doctor = only_doctor(text, original)
    place = place_name(text, original, EVERY_LABEL)
    if place.state == "not_found":
        place = v.written([
            (name, m.group("place")) for m in _ADMITTED_FROM.finditer(original)
            if m.group("place") and is_a_place(name := m.group("place").split(",")[0].strip()) and not _is_earlier(original, m.start())])
    return {
        "hospital_name": place,
        **_stay(text, original),
        "diagnosis": final if final.state != "not_found" else printed_text(text, original, LABELS["diagnosis"]),
        "procedure": printed_text(text, original, LABELS["procedure"]),
        "treating_doctor": doctor,
    }, []
