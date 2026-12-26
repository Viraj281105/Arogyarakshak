"""
Kadi: which kind of charge a bill line is, from its own words (ADR-048).

A word list of this project, not an official grouping. It only helps a person see where the money went; no amount and no
rate depends on it. The first rule that fits wins, so goods come before the care they are used in ("Anaesthesia drugs"
is medicines) and care comes before the thing it uses ("Pacemaker implantation" is treatment). A line that no word
settles is left unsorted.
"""

import re
from enum import Enum
from typing import Optional

from kadi.bill_words import read_in_english
from kadi.line_items import looks_like_medicine

_MAX_NAME_CHARS = 200


class LineCategory(str, Enum):
    ROOM = "room"  # room, nursing and food
    DOCTOR = "doctor"  # visits and consultations
    TREATMENT = "treatment"  # operations, theatre, anaesthesia, therapy
    TESTS = "tests"
    MEDICINES = "medicines"
    SUPPLIES = "supplies"  # consumables and equipment
    IMPLANTS = "implants"
    FEES = "fees"  # paperwork, ambulance
    UNSORTED = "unsorted"


def _words(pattern: str) -> "re.Pattern[str]":
    return re.compile(rf"\b(?:{pattern})\b")


_C = LineCategory
_BEFORE_MEDICINE_NAMES = [
    (_C.DOCTOR, _words(r"consult(?:ations?|ants?|ing|ancy)?|rmo|doctors?|(?:dr|physicians?|surgeons?|specialists?)(?: s)? (?:visits?|rounds?)|physicians?")),
    (_C.FEES, _words(
        r"registration|medical records?|processing fees?|admission (?:charges?|fees?)|ambulance|documentation|file charges?|discharge summary|"
        r"bio ?medical waste|administrati(?:ve|on) (?:charges?|fees?)|certificates?|^service charges?"
    )),
    (_C.MEDICINES, _words(r"medicines?|medications?|pharmacy|drugs?(?! (?:eluting|coated|levels?|screen\w*|assay|chemotherapy))|iv fluids?")),
    (_C.SUPPLIES, _words(
        r"kits?|consumables?|disposables?|gloves?|drapes?|gowns?|ppe|(?:iv|infusion|transfusion) sets?|(?:urine|\w*ostomy) bags?|bed pans?|surgical caps?|"
        r"\w+ostomy tubes?(?! (?:insertion|removal|change))"
    )),
    (_C.TREATMENT, _words(
        r"\w{2,}(?:ectomy|plasty|otomy|ostomy|rrhaphy|pexy)|adhesiolysis|(?!micro|spectro)\w{3,}scop(?:y|ic)|cabg|bypass|implantation|transplant\w*|replacement|removal|insertion|"
        r"excision|incision|extraction|phaco\w*|surger(?:y|ies)|amputations?|dilatation|ablation|emboli[sz]ation|decompression|repair|fixation|ligation|intubation|catheteri[sz]ation|cannulation|dialysis|ha?emodialysis|(?:blood )?transfusion|"
        r"(?:chemo|radio|physio|photo|brachy)therapy|nebuli[sz]ation|suturing"
    )),
    (_C.IMPLANTS, _words(r"implants?|stents?|(?:intraocular )?lens(?:es)?|iol|mesh|plates?|screws?|pacemakers?|prosthe\w+|valves?")),
    (_C.SUPPLIES, _words(
        r"syringes?|needles?|cannulas?|catheters?|cotton|gauze|bandages?|masks?|sutures?|pumps?|oxygen|ventilators?|monitor|equipment|instruments?"
    )),
    (_C.TESTS, _words(
        r"tests?|testing|scans?|x ?rays?|mri|ct|pet|usg|ultrasound|ultrasonography|sonography|ecg|ekg|eeg|emg|tmt|pft|echo|doppler|laboratory|lab|investigations?|"
        r"serum|profile|culture|analysis|counts?|antigens?|antibod(?:y|ies)|ig[aegm]|hormones?|titre|typing|pcr|mutation|barium|\w*spectroscopy|panel|assay|smear|biopsy|\w*pathology|radiology|microscopy|spirometry|\w{3,}graphy|"
        r"\w*(?:angio|veno|mammo|cardio|encephalo|myelo|fistulo)gram"
    )),
]
_AFTER_MEDICINE_NAMES = [
    (_C.TESTS, _words(
        r"cbc|lft|kft|rft|tsh|crp|esr|abg|hba1c|grbs|rbs|(?:blood|ha?ematology) (?:count|sugar|glucose|urea|group\w*|gas(?:es)?)|glucose|ha?emogram|ha?emoglobin|"
        r"creatinine|bilirubin|electrolytes|cholesterol|troponin|urine|stool|sputum|diagnostics?"
    )),
    (_C.TREATMENT, _words(
        r"surgical|surgeons?|operations?|operative|(?:operation )?theat(?:re|er)|ot|ana?esthe\w+|procedures?|dressings?|deliver(?:y|ies)|"
        r"labou?r|c(?:a?esarean)? section|plaster|therapy|rehabilitation"
    )),
    (_C.ROOM, _words(r"rooms?|wards?|beds?|cabin|suite|icu|iccu|ccu|nicu|picu|sicu|micu|hdu|nursing|diet|food|meals?|laundry|attendants?|accommodation")),
]
_TRAILING_NUMBER = re.compile(r"\s+\d{1,4}$")
# "... including the cost of consumables" says what the price covers, not what the line is.
_COVERS = re.compile(r"(?<=\w)\W+(?:incl|excl)\w*\b.*$", re.IGNORECASE)


def _first(rules: list, name: str) -> Optional[LineCategory]:
    return next((category for category, pattern in rules if pattern.search(name)), None)


def categorise_line(name: Optional[str]) -> LineCategory:
    """The kind of charge ``name`` describes, or ``UNSORTED``."""
    raw = _COVERS.sub("", read_in_english(" ".join((name or "")[: _MAX_NAME_CHARS * 2].split())[:_MAX_NAME_CHARS]).text)
    words = " ".join(re.findall(r"[a-z0-9]+", raw.lower()))
    if not re.search(r"[a-z]", words):
        return LineCategory.UNSORTED
    # "Dolo 650" is a medicine by its strength alone, but so would be "Dressing 12": that sign is used last.
    return (
        _first(_BEFORE_MEDICINE_NAMES, words)
        or (LineCategory.MEDICINES if looks_like_medicine(_TRAILING_NUMBER.sub("", raw)) else None)
        or _first(_AFTER_MEDICINE_NAMES, words)
        or (LineCategory.MEDICINES if looks_like_medicine(raw) else LineCategory.UNSORTED)
    )
