"""
How much each module covers, counted from its code and data (plan item F4, ADR-071).

Every number is counted when the scorecard is made. Nothing here is typed by hand, so a number changes only with the code. A count says
how much is there, not how much of real life it covers.
"""

from dataclasses import dataclass
from importlib.util import find_spec
from typing import Dict, List, Tuple

from app.evaluation.scored_readers import ROOT

MODULES: Tuple[str, ...] = ("billnyay", "bimanyay", "kadi", "dawacheck", "schemesetu", "daavisetu")
NAMES: Dict[str, str] = {
    "billnyay": "BillNyay, hospital bills", "bimanyay": "BimaNyay, rejected and part-paid claims", "kadi": "Kadi, reading and privacy",
    "dawacheck": "DawaCheck, medicine prices", "schemesetu": "SchemeSetu, government schemes", "daavisetu": "DaaviSetu, before admission",
}
# A document type counts once it has a reader of its own. Add a new reader here.
_DOCUMENT_READERS: Tuple[Tuple[str, str], ...] = (
    ("hospital bill", "kadi.line_items"), ("rejection letter", "kadi.denial_letter"), ("health record file (FHIR)", "kadi.fhir_import"),
)


@dataclass(frozen=True)
class Count:
    what: str
    count: int
    counted_from: str
    note: str = ""


def _billnyay() -> List[Count]:
    from billnyay import full_list, hospital
    from billnyay.agents.icd_audit import reference_codes
    from app.evaluation.reference_sets import read_data

    other = hospital.other_cities()
    names, words = read_data("billnyay", "cghs_rates"), read_data("billnyay", "cghs_aliases")
    return [
        Count("CGHS rows, Tier I cities", len(full_list.load_rows()), "billnyay/data/cghs_full_tier1.json"),
        Count("CGHS rows, Tier II cities", len(other["II"]), "billnyay/data/cghs_other_cities.json"),
        Count("CGHS rows, Tier III cities", len(other["III"]), "billnyay/data/cghs_other_cities.json"),
        Count("Everyday names tied to one CGHS rate by hand", len(names["rates"]), "billnyay/data/cghs_rates.json"),
        Count("Other wordings of bill lines", len(words["aliases"]), "billnyay/data/cghs_aliases.json", "written by the team, not reviewed"),
        Count("Diagnoses in the table of expected operations", len(reference_codes()), "billnyay.agents.icd_audit", "written by the team, not reviewed"),
    ]


def _bimanyay() -> List[Count]:
    from bimanyay import catalogue, dated_rules, evidence

    return [
        Count("Rejection types", len(evidence.CATEGORIES), "bimanyay.evidence.CATEGORIES"),
        Count("Grounds that cite a rule", len(catalogue.VIOLATION_KEYS), "bimanyay.catalogue.VIOLATION_KEYS"),
        Count("IRDAI rules with dates", len(dated_rules.RULES), "bimanyay.dated_rules.RULES"),
        Count("of these, still in force as far as we know", sum(rule.superseded_on is None for rule in dated_rules.RULES), "bimanyay.dated_rules.RULES"),
        Count("Languages of the letters", len(catalogue.LANGUAGES), "bimanyay.catalogue.LANGUAGES", "Hindi and Marathi are not reviewed"),
    ]


def _kadi() -> List[Count]:
    from kadi.claim_facts import FactKey
    from kadi.denial_letter.models import DenialLetterFacts
    from kadi.ocr.ocr_parser import IMAGE_EXTENSIONS

    readers = [name for name, module in _DOCUMENT_READERS if find_spec(module)]
    return [
        Count("Document types with their own reader", len(readers), "scorecard_coverage._DOCUMENT_READERS", ", ".join(readers)),
        Count("Facts read from a rejection letter", len(DenialLetterFacts.model_fields), "kadi.denial_letter.models.DenialLetterFacts"),
        Count("Facts a case can keep once confirmed", len(FactKey), "kadi.claim_facts.FactKey"),
        Count("Picture formats", len(IMAGE_EXTENSIONS), "kadi.ocr.ocr_parser.IMAGE_EXTENSIONS", "besides PDF and text"),
    ]


def _dawacheck() -> List[Count]:
    from dawacheck import prescription_translator, reference_table

    rows, counted_from = reference_table.current_table().rows, "dawacheck.reference_table.current_table"
    return [
        Count("Medicines with an NPPA ceiling", len(rows), counted_from, "one row for each strength and form"),
        Count("Of these, rows a bill can be compared with", sum(row.comparable and not row.pack_condition for row in rows), counted_from, "the others are shown, never compared"),
        Count("Different ingredients", len({ingredient for row in rows for ingredient in row.ingredients}), counted_from),
        Count("Forms (tablet, capsule, ...)", len({form for row in rows for form in row.forms}), counted_from),
        Count("Prescription short forms explained", len(prescription_translator.SHORTHAND_REFERENCE), "dawacheck.prescription_translator.SHORTHAND_REFERENCE"),
    ]


def _schemesetu() -> List[Count]:
    from schemesetu import thresholds, treatments

    schemes = thresholds.SCHEME_CRITERIA
    return [
        Count("Schemes", len(schemes), "schemesetu.thresholds.SCHEME_CRITERIA", ", ".join(scheme.short_name for scheme in schemes)),
        Count("Official pages cited", sum(len(scheme.citations) for scheme in schemes), "schemesetu.thresholds.SCHEME_CRITERIA"),
        Count("Treatments in the Maharashtra list", len(treatments.load_treatments()), "schemesetu.treatments"),
        Count("Schemes with an open gap in the sources", sum(bool(scheme.verification_gaps) for scheme in schemes), "schemesetu.thresholds.SCHEME_CRITERIA"),
    ]


def _daavisetu() -> List[Count]:
    from daavisetu import readiness, schema, standard_form

    forms = [path for path in (ROOT / "packages" / "daavisetu" / "daavisetu").rglob("*.pdf")]
    return [
        Count("Fields on our own information sheet", len(schema.FORM_SECTIONS), "daavisetu.schema.FORM_SECTIONS", "our own layout, not an insurer's form"),
        Count("Fields of the standard cashless form", len(standard_form.FIELDS), "daavisetu.standard_form.FIELDS",
              f"{len(standard_form.FAMILY_FIELDS)} for the family, the others stay empty for the doctor and the hospital"),
        Count("Insurers' forms in the package", len(forms), "PDF files in packages/daavisetu/daavisetu"),
        Count("Items on the general checklist", len(readiness.BASELINE_ITEMS), "daavisetu.readiness.BASELINE_ITEMS", "written by the team, not reviewed"),
    ]


def coverage() -> Dict[str, List[Count]]:
    counted = {"billnyay": _billnyay, "bimanyay": _bimanyay, "kadi": _kadi, "dawacheck": _dawacheck, "schemesetu": _schemesetu, "daavisetu": _daavisetu}
    return {module: counted[module]() for module in MODULES}
