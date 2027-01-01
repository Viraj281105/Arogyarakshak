"""
Every reference data set of the product in one format (plan item F2, ADR-071): source, place of each row, effective date, the day by
which it must be looked at again, and who checked it.

The data stays in the packages; this only describes it, with the dates and counts the packages themselves record. No source read so far
names an end date, so each set has a ``review_by`` that is our own choice, with its reason. From that day on the tests warn and a
release is refused (``scripts/release/data-dates.mjs``): look at the source again, then change the data or the date. Never move a date without looking.
"""

import json
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Set, Tuple

from app.evaluation.scored_readers import ROOT

# Our own choice: one day a year for looking at all price lists and word lists. NPPA revises its ceilings on 1 April.
YEARLY_CHECK = date(2027, 4, 1)
RULE_PAGES_HOLD = timedelta(days=90)  # IRDAI's pages, after they were read
SCHEME_PAGES_HOLD = timedelta(days=180)  # scheme pages and provisions, after they were read

_OWN_LIST = "The team's own list; no outside source"
_WAITS = "Our own yearly check. The list waits for a review by a qualified person"


@dataclass(frozen=True)
class ReferenceSet:
    key: str
    module: str
    name: str
    source: str
    effective: str  # as the source says; "each row has its own" when the rows differ
    rows: int
    rows_with_place: int  # rows that say where in the source they stand
    place: str
    review_by: date
    review_reason: str
    expires_on: Optional[date] = None  # only when the source itself names an end date
    reviewed_by: Optional[str] = None  # a qualified person outside the team
    note: str = ""
    files: Tuple[str, ...] = ()

    @property
    def due(self) -> date:
        """The first day on which the set may no longer be relied on."""
        return min(self.expires_on, self.review_by) if self.expires_on else self.review_by


def overdue(sets: Iterable[ReferenceSet], today: date) -> List[ReferenceSet]:
    return [one for one in sets if today >= one.due]


def _data_path(module: str, name: str) -> str:
    return f"packages/{module}/{module}/data/{name}.json"


def read_data(module: str, name: str) -> Any:
    return json.loads((ROOT / _data_path(module, name)).read_text(encoding="utf-8"))


def data_files() -> Set[str]:
    """Every JSON data file a Python package ships."""
    return {path.relative_to(ROOT).as_posix() for path in Path(ROOT / "packages").glob("*/*/data/**/*.json")}


def _effective_day(document: str) -> str:
    """"..., effective 13 October 2025" -> 2025-10-13."""
    return datetime.strptime(document.rsplit("effective ", 1)[1], "%d %B %Y").date().isoformat()


def _billnyay() -> List[ReferenceSet]:
    from billnyay import package_view
    from billnyay.agents.icd_audit import reference_codes

    tier_1, others = read_data("billnyay", "cghs_full_tier1"), read_data("billnyay", "cghs_other_cities")
    names, words, synonyms = read_data("billnyay", "cghs_rates"), read_data("billnyay", "cghs_aliases"), read_data("billnyay", "matcher_synonyms")
    laws = read_data("billnyay", "law_library")
    memo = "Our own yearly check. The memorandum names no end date; a new one would replace it"
    page = tier_1["fields"].index("page")
    other_page = others["fields"].index("page")
    other_rows = others["II"] + others["III"]
    package_rules = [rule for group in ("_PERSONAL", "_PART_OF_CARE", "_IMPLANT", "_UNSURE", "_INCLUDED") for rule in getattr(package_view, group)]
    verified = [law for law in laws if law["verification_status"] == "verified"]
    return [
        ReferenceSet("cghs_tier_1", "billnyay", "CGHS rates, Tier I cities", tier_1["document"], _effective_day(tier_1["document"]), len(tier_1["rows"]),
                     sum(bool(row[0] and row[page]) for row in tier_1["rows"]), "code and page", YEARLY_CHECK, memo,
                     note="40 random rows were compared with the page inside the team: no error", files=(_data_path("billnyay", "cghs_full_tier1"),)),
        ReferenceSet("cghs_other_cities", "billnyay", "CGHS rates, Tier II and Tier III cities", others["document"], _effective_day(others["document"]), len(other_rows),
                     sum(bool(row[0] and row[other_page]) for row in other_rows), "code and page", YEARLY_CHECK, memo, files=(_data_path("billnyay", "cghs_other_cities"),)),
        ReferenceSet("cghs_names", "billnyay", "Everyday names tied to one CGHS rate", names["source"]["document"], names["source"]["effective_from"], len(names["rates"]),
                     sum(bool(rate["source"].get("page")) for rate in names["rates"].values()), "page, with the code or the sentence", YEARLY_CHECK, memo,
                     files=(_data_path("billnyay", "cghs_rates"),)),
        ReferenceSet("cghs_package_lists", "billnyay", "What a CGHS package includes", "Annexures II to IV of the same memorandum", names["source"]["effective_from"], len(package_rules),
                     sum("Annexure" in clause for _, clause in package_rules), "annexure, no page", YEARLY_CHECK, memo, note="The words that recognise a line are the team's own"),
        ReferenceSet("cghs_words", "billnyay", "Hospital words and other names of CGHS rows", _OWN_LIST, "not applicable", len(words["words"]) + len(words["aliases"]) + len(synonyms["synonyms"]),
                     0, "none", YEARLY_CHECK, _WAITS, note="Marked in the files as not clinically reviewed",
                     files=(_data_path("billnyay", "cghs_aliases"), _data_path("billnyay", "matcher_synonyms"))),
        ReferenceSet("expected_operations", "billnyay", "Diagnosis and expected operations", _OWN_LIST, "not applicable", len(reference_codes()), 0, "none", YEARLY_CHECK, _WAITS + " (B9)"),
        ReferenceSet("law_library", "billnyay", "Provisions the letters may cite", "IRDAI guidelines and acts, each with its link", "each row has its own", len(laws), len(verified),
                     "clause, read in the source", min(date.fromisoformat(law["verified_on"]) for law in verified) + SCHEME_PAGES_HOLD,
                     f"Our own choice: {SCHEME_PAGES_HOLD.days} days after the text was read", note="Rows that were not read in the source are not used as citations",
                     files=(_data_path("billnyay", "law_library"),)),
    ]


def _bimanyay() -> List[ReferenceSet]:
    from bimanyay import dated_rules, ombudsman_offices, tracker

    rules = dated_rules.RULES
    replaced = sum(rule.superseded_on is not None for rule in rules)
    read = min(rule.read_on for rule in rules)
    due = read + RULE_PAGES_HOLD
    reason = f"Our own choice: {RULE_PAGES_HOLD.days} days after the text was read. News articles of 2026 speak of a newer health circular that nobody here has found (ADR-042)"
    reviewers = {rule.reviewed_by for rule in rules}
    periods = tracker._TIER_RULES.values()
    offices = {row.office.centre: row.office for row in ombudsman_offices.OFFICES}.values()
    return [
        ReferenceSet("irdai_rules", "bimanyay", "IRDAI rules with their dates", "Circulars, guidelines and regulations of IRDAI, listed in data/legal_sources/README.md", "each row has its own",
                     len(rules), sum(bool(rule.reference and rule.read_from) for rule in rules), "circular and clause", due, reason,
                     reviewed_by=", ".join(sorted(reviewers)) if None not in reviewers else None, note=f"{replaced} of them are replaced and kept for older letters",
                     files=("data/legal_sources/README.md",)),
        ReferenceSet("complaint_periods", "bimanyay", "Periods for a complaint", "IRDAI circular 117/9/2024, IRDAI's page for policyholders, Insurance Ombudsman Rules 2017", "each row has its own",
                     len(periods), sum(bool(source) for _, _, source in periods), "clause, rule or page", due, reason, files=("data/legal_sources/README.md",)),
        ReferenceSet("ombudsman_offices", "bimanyay", "Offices of the Insurance Ombudsman", "Page of the Council for Insurance Ombudsmen, copied by hand", f"undated page, read on {ombudsman_offices.READ_ON}",
                     len(offices), sum(bool(one.source_url) for one in offices), "page", date.fromisoformat(ombudsman_offices.READ_ON) + RULE_PAGES_HOLD,
                     f"Our own choice: {RULE_PAGES_HOLD.days} days after the page was read. Offices move without notice", files=("data/legal_sources/README.md",)),
    ]


def _others() -> List[ReferenceSet]:
    from daavisetu import readiness, schema, standard_form
    from dawacheck import prescription_translator, price_list, reference_data
    from schemesetu import source_pages, thresholds, treatments

    prices, medicines = price_list.price_list(), price_list.ceiling_records()
    order_days = sorted(order["date"] for order in prices["orders"])
    schemes = thresholds.SCHEME_CRITERIA
    pages = source_pages.CITED
    addresses = {page.url for page in pages}
    printed = sum(bool(source_pages.PAGES[url].fingerprint) for url in addresses)
    treatment_rows, treatment_words = treatments.load_treatments(), read_data("schemesetu", "treatment_words")
    return [
        ReferenceSet("nppa_ceilings", "dawacheck", "NPPA ceiling prices", f"Orders of NPPA in the Gazette, {order_days[0]} to {order_days[-1]}",
                     f"{reference_data.PRICES_FROM}; the later orders name no start date", len(medicines), sum(bool(row["so_number"] and row["so_date"] and row["serial"] and row["page"]) for row in medicines),
                     "order, serial number and page", reference_data.NEXT_REVISION, "Our own date: NPPA revises the ceilings every 1 April",
                     note="Compared with NPPA's own table inside the team: no row missing; 42 prices differ by 1 or 2 paise, and the order's price is used",
                     files=(_data_path("dawacheck", "nppa_ceilings"),)),
        ReferenceSet("medicine_brands", "dawacheck", "Brand names of listed medicines", _OWN_LIST, "not applicable", sum(len(brand.aliases) for brand in price_list.BRANDS), 0, "none",
                     YEARLY_CHECK, _WAITS),
        ReferenceSet("medicine_gst", "dawacheck", "Highest GST on medicines", "Reports of the 56th GST Council meeting, not the notification itself", "2025-09-22", 1, 0, "none",
                     reference_data.NEXT_REVISION, "Our own date: checked again together with the NPPA ceilings"),
        ReferenceSet("prescription_words", "dawacheck", "Prescription short forms", "Usual medical short forms; no document is recorded", "not applicable",
                     len(prescription_translator.SHORTHAND_REFERENCE), 0, "none", YEARLY_CHECK, _WAITS),
        ReferenceSet("scheme_criteria", "schemesetu", "Who can use a scheme", "Government pages, each with its link", "each row has its own", len(schemes),
                     sum(bool(scheme.citations) for scheme in schemes), "link to the page", min(source_pages.look_again_on(page) for page in pages),
                     f"Our own choice: {source_pages.HOLDS.days} days after the last look at a page, or at once when a page was found changed",
                     note=f"{printed} of {len(addresses)} pages have a fingerprint to compare with. {sum(bool(scheme.verification_gaps) for scheme in schemes)} scheme has an open gap: its order does not say whether a family living in another state is covered",
                     files=(_data_path("schemesetu", "source_pages"),)),
        ReferenceSet("mjpjay_treatments", "schemesetu", "Treatments in the Maharashtra scheme", thresholds.MJPJAY_ORDER_2025.document,
                     f"{thresholds.MJPJAY_ORDER_2025.date}, the date of the order; it names no start date", len(treatment_rows),
                     sum(bool(row.number and row.page) for row in treatment_rows), "serial number and page",
                     source_pages.look_again_on(thresholds.MJPJAY_ORDER_2025), f"Our own choice: {source_pages.HOLDS.days} days after the last look at the order, or at once when it was found changed",
                     note="156 rows were compared with the page inside the team: no error. The press reported a newer order in October 2026 that nobody here has found",
                     files=(_data_path("schemesetu", "mjpjay_treatments"),)),
        ReferenceSet("treatment_words", "schemesetu", "Everyday words for the treatments", _OWN_LIST, "not applicable", len(treatment_words["words"]), 0, "none",
                     YEARLY_CHECK, _WAITS, note="Marked in the file as not clinically reviewed", files=(_data_path("schemesetu", "treatment_words"),)),
        ReferenceSet("preauth_sheet", "daavisetu", "Fields and checklist before admission", _OWN_LIST, "not applicable", len(schema.FORM_SECTIONS) + len(readiness.BASELINE_ITEMS), 0, "none",
                     YEARLY_CHECK, _WAITS + " (a hospital billing desk)"),
        ReferenceSet("standard_cashless_form", "daavisetu", "Fields of the standard cashless form", f"IRDAI circular {standard_form.SOURCE.circular}, Part C", standard_form.SOURCE.issued,
                     len(standard_form.FIELDS), sum(field.page > 0 for field in standard_form.FIELDS), "page of the circular",
                     YEARLY_CHECK, "Our own yearly check. " + standard_form.SOURCE.not_known),
    ]


def reference_sets() -> List[ReferenceSet]:
    return [*_billnyay(), *_bimanyay(), *_others()]


def as_row(one: ReferenceSet) -> Dict[str, Any]:
    return {
        "key": one.key, "module": one.module, "name": one.name, "source": one.source, "effective": one.effective, "rows": one.rows, "rows_with_place": one.rows_with_place,
        "place": one.place, "expires_on": one.expires_on.isoformat() if one.expires_on else None, "review_by": one.review_by.isoformat(), "review_reason": one.review_reason,
        "due": one.due.isoformat(), "reviewed_by": one.reviewed_by or "nobody yet", "note": one.note,
    }
