"""The names of a hospital or clinic and of a doctor, as a paper prints them (ADR-077)."""

import re
from typing import List, Pattern

from kadi.case_documents import values as v
from kadi.case_documents.slots import cells, rows, slots
from kadi.denial_letter.models import LetterFact

_OPENING_ROWS = 8
_MAX_WORDS = 12
_MAX_NAME = 120

HOSPITAL = v.label(
    r"(?:Name of (?:the )?)?(?:Hospital|Clinic|Nursing Home)(?: Name)?", r"(?:अस्पताल|चिकित्सालय|हॉस्पिटल)(?: का नाम)?", r"(?:रुग्णालय|रुग्णालयाचे|हॉस्पिटल|हॉस्पिटलचे|दवाखाना|दवाखान्याचे)(?: नाव)?")
_PLACE = re.compile(
    r"(?<![A-Za-z])(?:hospitals?|nursing[ \t]+home|clinic|polyclinic|medical[ \t]+(?:cent(?:re|er)|college)|health[ \t]?care|institute|maternity[ \t]+home|(?<!call )(?<!service )cent(?:re|er))(?![A-Za-z])"
    r"|अस्पताल|चिकित्सालय|रुग्णालय|हॉस्पिटल|नर्सिंग[ \t]+होम|क्लिनिक|दवाखाना", re.IGNORECASE)
_NOT_A_PLACE = re.compile(
    r"\bunit of\b|\bLLP\b|summary|discharge|course|stay|history|department|referred|\bbill\b|charges|report|insurance|prescription|\bto\b|\bthis\b|\bwas\b|सारांश|बीमा|विमा|डिस्चार्ज|[:：]|@|www\.|[0-9]{3,}", re.IGNORECASE)

_DR = r"(?:(?-i:(?:Dr|DR|dr)(?![a-z]))\.?|डॉ\.?|डॉक्टर)"
_NAME_WORD = r"(?:[^\W\d_]|[\u0900-\u097F]|['’\-])+\.?"
DOCTOR_NAME = re.compile(rf"{_DR}[ \t]*(?:{_NAME_WORD}[ \t]*){{1,5}}", re.IGNORECASE)
_DEGREE = re.compile(
    r"[ \t,(\-–]+(?:M\.?B\.?B\.?S|M\.?D(?![a-z])|M\.?S(?![a-z])|D\.?N\.?B|D\.?M(?![a-z])|M\.?[Cc][Hh](?![a-z])|F\.?R\.?C\.?S|M\.?R\.?C\.?P|D\.?G\.?O|D\.?C\.?H|B\.?A\.?M\.?S|B\.?H\.?M\.?S|D\.?Ortho"
    r"|Reg\b|Regn|MMC|Consultant|Physician|Surgeon|Cardiologist|Ph\b|Mob).*$")


def place_name(text: str, original: str, every_label: "Pattern[str]") -> LetterFact:
    """The hospital or clinic: from its own row, or else from the head of the paper. Address and city are not part of the name."""
    named = [
        (name, v.quote(original, slot, slot.end)) for slot in slots(text, HOSPITAL, every_label)
        if slot.marked and (name := _without_address(original[slot.start : slot.end])) and re.search(r"[^\W\d_]{3}", name) and not re.search(r"(?:no|number|reg)\b", slot.note, re.IGNORECASE)
    ]
    if named:
        return v.written(named)
    found = []
    for row in rows(text)[:_OPENING_ROWS]:
        for a, b in cells(text, row):
            name = _without_address(original[a:b])
            if is_a_place(name):
                found.append((name, original[a:b]))
    scripts = {bool(re.search(r"[\u0900-\u097F]", name)) for name, _ in found}
    return v.written(found[:1] if len(found) == 2 and len(scripts) == 2 else found)  # one name in two scripts


def is_a_place(name: str) -> bool:
    kind = _PLACE.search(name)
    return bool(kind and not _NOT_A_PLACE.search(name) and len(name.split()) <= _MAX_WORDS and len(name) > len(kind.group()) + 1)


def _without_address(words: str) -> str:
    name = re.split(r"[ \t]*(?:[,|]|[ \t][\-–][ \t])", words.strip(" \t:-*=_"))[0]
    return name.strip(" .*")


def doctor_names(words: str) -> List[str]:
    """Every "Dr. ..." of a cell, without degrees and registration numbers."""
    return [name for m in DOCTOR_NAME.finditer(words) if 4 < len(name := _DEGREE.sub("", m.group()).strip(" ,.-(")) <= _MAX_NAME]


def doctors_after(text: str, original: str, wanted: "Pattern[str]", every_label: "Pattern[str]") -> LetterFact:
    """The doctor a label names. Two names in one cell are two readings, and the person chooses."""
    found = []
    for slot in slots(text, wanted, every_label):
        cell = original[slot.start : slot.end]
        names = doctor_names(cell)
        if not names and slot.marked:  # "Consultant : A. K. Rao, MD"
            bare = _DEGREE.sub("", cell.split(",")[0]).strip(" .-")
            names = [bare] if re.fullmatch(rf"(?:{_NAME_WORD}[ \t]*){{2,5}}", bare) else []
        found += [(name, v.quote(original, slot, slot.end)) for name in names]
    return v.written(found)


def only_doctor(text: str, original: str) -> LetterFact:
    """The doctor whose name starts a line of its own, as under a signature, when the paper has no other."""
    found = []
    for row in rows(text):
        words = original[row.start : row.end].strip()
        words = re.sub(r"^(?:M\.?O\.?|R\.?M\.?O\.?|Sd/?-?)[ \t]*[:.\-]?[ \t]+", "", words)
        if DOCTOR_NAME.match(words):
            found += [(name, words) for name in doctor_names(words)]
    fact = v.written(found)
    return fact if fact.value else LetterFact.not_found()


def doctor_at_the_top(text: str, original: str) -> LetterFact:
    """A prescription carries its doctor's name in the head."""
    found = []
    for row in rows(text)[:_OPENING_ROWS]:
        for a, b in cells(text, row):
            words = original[a:b]
            m = DOCTOR_NAME.match(words)
            if m:
                found += [(name, words) for name in doctor_names(words)[:1]]
    return v.written(found)
