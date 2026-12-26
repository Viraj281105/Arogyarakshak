"""
BillNyay: an operation on the bill, and what was billed beside it (ADR-050).

The CGHS document prices an operation as one "all-inclusive lump sum cost, applicable from the time of admission to the
time of discharge" (Annexure II). Comparing only the operation line with that rate can make a bill look fair while the
theatre, the anaesthetist and the medicines are billed on top. This view puts the lines the document counts in the
package next to the operation, and compares the sum with the package rate.

Where a line goes follows the document's own lists (Annexures II, III and IV). What they do not name is "not stated".
Three things are this project's own rules: which rows are operations a person is admitted for, how long a package lasts
for a row the document does not name, and the words that recognise a line. A private hospital may have packages of its
own, so the result is a question, never a verdict.
"""

import re
from collections import defaultdict
from dataclasses import dataclass
from functools import lru_cache
from typing import Any, Dict, Iterable, List, Literal, Mapping, Optional, Sequence, Tuple

from pydantic import BaseModel

from billnyay import full_list
from billnyay.bill_checks import BillFinding, NotChecked, stay_of
from billnyay.line_kinds import kind_of_line
from billnyay.rate_basis import line_quantity
from kadi.bill_words import read_in_english
from kadi.line_items import names_a_section_total

Place = Literal["included", "may_be_included", "separate", "not_covered", "not_stated"]
_ORDER: Tuple[Place, ...] = ("included", "may_be_included", "separate", "not_covered", "not_stated")


@dataclass(frozen=True)
class PricedLine:
    line_id: Optional[str]
    item_name: str
    charged: float
    document: Optional[str] = None
    code: Optional[str] = None  # the CGHS row it was matched with
    reference: Optional[float] = None  # what the audit compared it with


class PackageLine(BaseModel):
    line_id: Optional[str] = None
    item_name: str
    charged: float
    # The document's words for it, with the annexure. None when the document does not name it.
    clause: Optional[str] = None


class PackageGroup(BaseModel):
    place: Place
    amount: float
    lines: List[PackageLine]


class PackageOperation(BaseModel):
    line_id: Optional[str] = None
    item_name: str
    charged: float
    code: str
    name: str
    reference: Optional[float] = None


class PackageView(BaseModel):
    document: Optional[str] = None
    # Highest rate first.
    operations: List[PackageOperation]
    groups: List[PackageGroup]
    # The operations and the "included" lines.
    billed: float
    # The package rate for the same. None, like the difference, when the two cannot be compared.
    reference: Optional[float] = None
    # How much more was billed; 0 when it was not more.
    difference: Optional[float] = None
    no_comparison: Optional[Literal["longer_stay", "count_missing", "lines_unclear"]] = None
    days_covered: int
    # From the dates on the bill, else from the room days billed.
    days_stayed: Optional[int] = None


# --- Which rows are operations -------------------------------------------------
_SURGICAL = {"AG", "GS", "OR", "NS", "CV", "CP", "BP", "PS", "OG", "EP", "OP", "NU", "HN"}
# Our own line, in the Tier I rate for an NABH hospital: below it are mostly plasters, dressings, taps and tubes, which are
# also done during a stay for something else. For such a stay "no package rate exists" (Annexure IV).
_LEAST_RATE = 15000
_NOT_AN_OPERATION = re.compile(
    r"^cost of|catheter cost|\bhaemodialysis|haemofiltration|peritoneal dialysis|plasma|intra-aortic balloon pump \(iabp\) excl|"
    r"temporary pacemaker|\btapping|intracranial pressure|thrombolysis|lithotripsy - including gst|brachytherapy|sperm|arthrography|\bbiops",
    re.IGNORECASE,
)
_NOT_AN_OPERATION_GROUP = re.compile(r"investigation|biops|implant|add on", re.IGNORECASE)

# "Up to 3 days for laparoscopic surgeries / elective angioplasty / normal deliveries".
_SHORT = re.compile(r"laparoscop|angioplasty|normal delivery", re.IGNORECASE)
# "Up to 12 days for specialized (super specialties) treatment": the groups Annexure V names, where a row is clearly one.
_SPECIALISED = {"CV", "CP", "NS", "NU"}
_SPECIALISED_NAME = re.compile(r"joint replacement|(?:hip|knee) replacement|transplantation", re.IGNORECASE)


@lru_cache(maxsize=1)
def _rows() -> Dict[str, full_list.Row]:
    return {row.code: row for row in full_list.load_rows()}


def is_operation(code: Optional[str]) -> bool:
    row = _rows().get(code or "")
    return bool(
        row and row.code[:2] in _SURGICAL and row.nabh >= _LEAST_RATE
        and not _NOT_AN_OPERATION_GROUP.search(row.speciality) and not _NOT_AN_OPERATION.search(row.name.strip())
    )


def days_covered(code: str) -> int:
    """The longest stay the package rate is for. The shorter figure is used in doubt, so that a long stay is not compared."""
    name = _rows()[code].name
    if _SHORT.search(name):
        return 3
    return 12 if code[:2] in _SPECIALISED or _SPECIALISED_NAME.search(name) else 7


# --- Where a line goes ---------------------------------------------------------
def _rules(annexure: str, *rules: Tuple[str, str]) -> List[Tuple["re.Pattern[str]", str]]:
    return [(re.compile(rf"\b(?:{words})\b"), f"{clause} ({annexure})") for words, clause in rules]


_PERSONAL = _rules(
    "Annexure IV",
    (r"toiletr(?:y|ies)|soap|shampoo|tooth ?(?:brush|paste)|comb|mouth ?wash|tissue papers?|bath wipes|talcum", "Toiletries and personal use items"),
    (r"diapers?|sanitary (?:pads?|napkins?)|under ?pads?", "Personal hygiene items"),
    (r"hand ?(?:saniti[sz]er|wash)|saniti[sz]er|room freshener|air freshener", "Hygiene items"),
    (r"telephone|phone|television|tv|internet|wi ?fi|email", "Telephone, television and internet charges"),
    (r"(?:attendants?|visitors?|companions?) (?:food|meals?|diet)|extra meals?|mineral water", "Food charges for the attendant and extra meals"),
    (r"ayah|ward ?boy|attendants?(?! (?:bed|couch))|companions?", "Attendant charges"),
    (r"home (?:visits?|consultations?)", "Home visit/home consultation charges"),
    (r"vaccin\w+", "Vaccinations, when not part of the treatment"),
    (r"welcome kit|carry bags?", "Welcome kit and carry bags"),
    (r"baby (?:set|kit|food|bottles?)|feeding bottles?|infant formula", "Baby items"),
    (r"barber|beauty|shaving", "Barber charges"),
    (r"mortuary|shroud|cremation", "Mortuary charges"),
    (r"protein (?:supplements?|powder)|sugar ?free", "Nutrition supplements"),
    (r"bed ?pans?|urine (?:container|can|pot)s?|uro ?bags?", "Bed pan and urine container"),
    (r"spectacles|contact lens(?:es)?", "Spectacles or contact lenses"),
)
# These come before the kind of the line: handling an implant is not the implant, and a test strip is not a test.
_PART_OF_CARE = _rules(
    "Annexure IV",
    (r"handling|procurement", "Handling/procurement of implants or medicines"),
    (r"glucometer strips?|(?:ecg )?(?:electrodes?|leads)|vacutainers?|lancets?", "Glucometer strips, ECG leads and blood collection tubes"),
)
_IMPLANT = _rules("Annexure II", (r"drug eluting balloons?|drug coated balloons?", "Drug-eluting balloon used in lieu of a stent"))
_UNSURE = _rules(
    "Annexure II",
    (r"ventilators?|bi ?pap|c ?pap", "Ventilator charges as routinely required"),
    (r"(?:blood|plasma|platelets?|prbc|ffp|red blood cells?|red cells?)(?= .*(?:units?|bags?|components?)\b)|prbc|ffp|platelets? concentrate|packed (?:red )?(?:blood )?cells?|blood bank",
     "Transfusion and blood processing charges; blood itself is not named"),
) + _rules("Annexure IV", (r"attendants? (?:bed|couch)", "Attendant bed charges in a private ward"))
_INCLUDED = _rules(
    "Annexure IV",
    (r"(?:alpha|air|water|nimbus|ripple) ?(?:beds?|mattress(?:es)?)", "Special beds and mattresses"),
    (r"suction(?:ing)?|tracheostomy care|ryle ?s? tube|ryles|ng tube|enema", "Tracheostomy care, suctioning, nursing of catheters/tubes, Ryle's tube"),
    (r"bio ?medical waste", "Biomedical waste management fee"),
    (r"house ?keeping|cleaning", "Routine housekeeping charges"),
    (r"infection control|fumigation|ppe", "Infection control surcharges"),
    (r"electricity|water charges?", "Water and electricity charges"),
    (r"laundry|linen|bed ?sheets?|blankets?|patient gowns?", "Laundry charges and bed linen"),
    (r"air condition\w*|ac charges?|hvac|heating", "Air conditioning and heating"),
    (r"luxury tax|surcharges?", "Surcharges or luxury tax"),
    (r"cssd|sterili[sz]ation charges?|autoclave", "CSSD/sterilization charges"),
    (r"tpa|discharge (?:processing|summary)|documentation|medical records?|file charges?|administrati(?:ve|on) (?:charges?|fees?)|processing fees?",
     "Administrative and documentation charges"),
    (r"(?:ot|theat(?:re|er)|blood) (?:booking|reservation)", "Booking services"),
) + _rules(
    "Annexure II",
    (r"ana?esthe\w+", "Anaesthesia charges"),
    (r"operati(?:on|ng) (?:theat(?:re|er)|room)|theat(?:re|er)|ot", "Operation theatre charges"),
    (r"surgeons?|surgical fees?|procedur(?:e|al) charges?", "Procedural charges/surgeon's fee"),
    (r"operation charges?", "Operation charges"),
    (r"registration", "Registration charges"),
    (r"admission (?:charges?|fees?)|admission", "Admission charges"),
    (r"dressings?", "Dressing charges"),
    (r"injection charges?|iv cannulation", "Injection charges"),
    (r"physiotherapy", "Physiotherapy charges"),
    (r"oxygen|o2", "O2 charges"),
    (r"(?:blood )?transfusion|blood processing|cross ?match\w*", "Transfusion charges and Blood processing charges"),
    (r"(?:infusion|syringe|dvt) pumps?|flowtron|equipment|c ?arm|instruments?", "Equipment Charges"),
    (r"monitor(?:ing)?|monitors", "Monitoring charges"),
    (r"nursing", "Nursing care charges"),
    (r"visits?", "Doctor/consultant visit charges"),
)
_ICU = re.compile(r"\b(?:icu|iccu|ccu|nicu|picu|sicu|micu|hdu)\b")
_BY_KIND: Dict[str, Tuple[Place, str]] = {
    "room": ("included", "Accommodation charges including patient's diet (Annexure II)"),
    "doctor": ("included", "Doctor/consultant visit charges (Annexure II)"),
    "medicines": ("included", "Cost of medicines and consumables/disposables (Annexure II)"),
    "supplies": ("included", "Cost of surgical disposables and all sundries used during hospitalization (Annexure II)"),
    "implants": ("separate", "Implants such as lenses, stents, meshes, and valves (Annexure II)"),
    "tests": ("may_be_included", "Related routine and essential investigations (Annexure II)"),
}
_LEFT_OUT = re.compile(r"exclud(?:ing|ed|es)\b([^.]*)|cost of ([^()]*?) extra", re.IGNORECASE)
_NOT_THE_ITEM = {"the", "cost", "costs", "and", "for", "used", "per", "eye", "eyes", "one", "both", "with", "device", "drug", "gst"}
_IMPLANT_INSIDE = re.compile(r"implants?\s+included|includ\w+[^)]*\bimplants?\b", re.IGNORECASE)


def _tokens(text: str) -> set:
    return {w[:-1] if w.endswith("s") and len(w) > 3 else w for w in re.findall(r"[a-z]{3,}", text.lower())}


def _left_out(rows: Sequence[full_list.Row]) -> set:
    """The things the names of the operations leave out of their price, e.g. mesh and tacker."""
    said = " ".join(part for row in rows for match in _LEFT_OUT.finditer(row.name) for part in match.groups() if part)
    return _tokens(said) - _NOT_THE_ITEM


def _first(rules: List[Tuple["re.Pattern[str]", str]], words: str) -> Optional[str]:
    return next((clause for pattern, clause in rules if pattern.search(words)), None)


def _place_of(line: PricedLine, rows: Sequence[full_list.Row], left_out: set) -> Tuple[Place, Optional[str]]:
    reading = read_in_english(line.item_name)
    if not reading.complete:
        return "not_stated", None
    words = " ".join(re.findall(r"[a-z0-9]+", reading.text.lower()))
    kind = kind_of_line(line.item_name)
    if kind not in ("doctor", "treatment") and left_out & _tokens(words):
        return "separate", "Left out of the price by the CGHS name of this operation"
    for place, rules in (("included", _PART_OF_CARE), ("not_covered", _PERSONAL), ("separate", _IMPLANT)):
        clause = _first(rules, words)
        if clause:
            return place, clause
    if kind == "implants":
        if any(_IMPLANT_INSIDE.search(row.name) for row in rows):
            return "included", "Included in the price by the CGHS name of this operation"
        return _BY_KIND[kind]
    # A test stays a test, wherever it was done.
    if kind in ("tests", "medicines"):
        return _BY_KIND[kind]
    for place, rules in (("may_be_included", _UNSURE), ("included", _INCLUDED)):
        clause = _first(rules, words)
        if clause:
            return place, clause
    if _ICU.search(words) and kind == "room":
        return "included", "ICU/ICCU charges (Annexure II)"
    return _BY_KIND.get(kind, ("not_stated", None))


# --- The view ------------------------------------------------------------------
def _days_stayed(lines: Iterable[PricedLine], facts: Any) -> Optional[int]:
    stay = stay_of(facts if isinstance(facts, dict) else None)
    if stay:
        return (stay[1] - stay[0]).days
    days = [
        line_quantity(reading.text, "per_day") for reading, kind in
        ((read_in_english(line.item_name), kind_of_line(line.item_name)) for line in lines)
        if kind == "room" and reading.complete and "nursing" not in reading.text.lower()
    ]
    return int(sum(d for d in days if d)) or None


def _may_be_listed_twice(document: Optional[str], lines: Iterable[PricedLine], findings: Iterable[BillFinding], not_checked: Iterable[NotChecked]) -> bool:
    return (
        any(names_a_section_total(line.item_name) for line in lines)
        or any(n.check == "total" and n.reason == "unclear" and n.document == document for n in not_checked)
        or any(f.kind == "total_differs" and f.document == document and f.lines_total > (f.stated_total or 0) for f in findings)
    )


def _view_of(
    document: Optional[str], lines: List[PricedLine], facts: Any, findings: Sequence[BillFinding], not_checked: Sequence[NotChecked],
) -> Optional[PackageView]:
    operations = sorted((x for x in lines if is_operation(x.code) and x.charged > 0), key=lambda x: -(x.reference or 0))
    if not operations:
        return None
    rows = [_rows()[x.code] for x in operations]
    left_out = _left_out(rows)
    grouped: Dict[Place, List[PackageLine]] = defaultdict(list)
    for line in lines:
        if line in operations or line.charged <= 0:
            continue
        place, clause = _place_of(line, rows, left_out)
        grouped[place].append(PackageLine(line_id=line.line_id, item_name=line.item_name, charged=line.charged, clause=clause))
    if not set(grouped) - {"not_stated"}:
        return None
    groups = [PackageGroup(place=p, amount=round(sum(x.charged for x in grouped[p]), 2), lines=grouped[p]) for p in _ORDER if p in grouped]
    view = PackageView(
        document=document, groups=groups,
        operations=[
            PackageOperation(line_id=x.line_id, item_name=x.item_name, charged=x.charged, code=row.code, name=row.name, reference=x.reference)
            for x, row in zip(operations, rows)
        ],
        billed=round(sum(x.charged for x in operations) + sum(x.charged for x in grouped["included"]), 2),
        days_covered=max(days_covered(row.code) for row in rows), days_stayed=_days_stayed(lines, facts),
    )
    if _may_be_listed_twice(document, lines, findings, not_checked):
        view.no_comparison = "lines_unclear"
    elif view.days_stayed is not None and view.days_stayed > view.days_covered:
        view.no_comparison = "longer_stay"
    elif any(x.reference is None for x in operations):
        view.no_comparison = "count_missing"
    else:
        # In one session the second operation gets 50% and the others 25%; on another day each gets 75%. The bill does not
        # say which it was, so the most is used.
        first, *others = [x.reference for x in operations]
        view.reference = round(first + 0.75 * sum(others), 2)
        view.difference = round(max(view.billed - view.reference, 0.0), 2)
    return view


def view_packages(
    lines: Iterable[PricedLine], facts_by_document: Mapping[Optional[str], Any],
    findings: Sequence[BillFinding] = (), not_checked: Sequence[NotChecked] = (),
) -> List[PackageView]:
    """One view for each document with an operation on it and at least one line the CGHS document places."""
    documents: Dict[Optional[str], List[PricedLine]] = defaultdict(list)
    for line in lines:
        documents[line.document].append(line)
    views = (_view_of(d, documents[d], facts_by_document.get(d), findings, not_checked) for d in sorted(documents, key=lambda d: d or ""))
    return [v for v in views if v]


def worth_asking(views: Iterable[PackageView], findings: Iterable[BillFinding] = ()) -> List[PackageView]:
    """The views a letter asks about: more was billed than the package rate, for lines the package includes. A bill that
    calls its own price a package already has that question."""
    own_package = {f.document for f in findings if f.kind == "beside_package"}
    return [v for v in views if v.difference and v.groups[0].place == "included" and v.document not in own_package]
