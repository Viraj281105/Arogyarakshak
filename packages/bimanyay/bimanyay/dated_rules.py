"""
When each rule BimaNyay relies on was in force (ADR-042).

A rule is used only for a letter it was in force for. No date means "unknown", never "in force". Dates come from the
document named in ``read_from``. No insurance lawyer has reviewed them, so ``reviewed_by`` is None.
"""

import re
from dataclasses import dataclass
from datetime import date
from typing import Literal, Optional

RuleStatus = Literal["unknown_date", "not_yet", "transition", "in_force", "superseded"]


@dataclass(frozen=True)
class DatedRule:
    id: str
    reference: str
    in_force_from: date
    read_from: str
    read_on: date
    existing_products_by: Optional[date] = None  # until this day an existing product could still have the old terms
    superseded_on: Optional[date] = None
    exceptions: str = ""
    reviewed_by: Optional[str] = None


_READ = date(2026, 12, 27)  # every file and page: data/legal_sources/README.md
_ANNEXURE_6 = "Annexure-6 of IRDAI/HLT/CIR/PRO/84/5/2024, PDF from irdai.gov.in"

MORATORIUM_60_MONTHS = DatedRule(
    id="moratorium_60_months",
    reference="IRDAI (Insurance Products) Regulations, 2024, Schedule III, clause 8; IRDAI/HLT/CIR/PRO/84/5/2024, Chapter I, paragraph 13",
    in_force_from=date(2024, 4, 1),
    existing_products_by=date(2024, 9, 30),
    read_from="Gazette copy and circular, PDFs from irdai.gov.in",
    read_on=_READ,
    exceptions=(
        "A raised sum insured has its own 60 months. Regulation 9(3) keeps contracts made before the regulations valid, so a "
        "policy not renewed since may still state eight years. Established fraud is never protected."
    ),
)
MORATORIUM_EIGHT_YEARS = DatedRule(
    id="moratorium_eight_years",
    reference="IRDAI/HLT/REG/CIR/177/09/2019, Chapter VI, clause 3",
    in_force_from=date(2019, 10, 1),
    existing_products_by=date(2020, 9, 30),
    superseded_on=date(2024, 4, 1),
    read_from="Guidelines on Standardization of Exclusions, PDF from irdai.gov.in",
    read_on=_READ,
    exceptions=(
        "The guidelines are not in Annexure-6; only this period was replaced, by the 2024 regulations. "
        "Proven fraud and permanent exclusions were never protected."
    ),
)
SETTLEMENT_2024 = DatedRule(
    id="settlement_of_claims_2024",
    reference="IRDAI/HLT/CIR/PRO/84/5/2024, Chapter I, paragraphs 15, 17 and 19",
    in_force_from=date(2024, 5, 29),
    read_from="Master Circular on Health Insurance Business, PDF from irdai.gov.in",
    read_on=_READ,
    exceptions="In force at once. Insurers had until 31 July 2024 to set up the one-hour cashless decision. Whether an earlier rule asked the same was not read.",
)
DELAY_2017 = DatedRule(
    id="delayed_intimation_2017",
    reference="IRDA/NL/CIR/MISC/149/06/2017",
    in_force_from=date(2017, 6, 30),
    superseded_on=date(2024, 9, 5),
    read_from="Circular read on irdai.gov.in on 2026-11-25 (ADR-033); replaced by item 18 of Chapter IX of IRDAI/PP&GR/CIR/MISC/117/9/2024",
    read_on=_READ,
    exceptions="Only the month (June 2017) is recorded, so the last day of it is used. The 2011 guidance it refers to was read in a copy on taxguru.in.",
)
CLAIMS_2024 = DatedRule(
    id="late_or_missing_papers_2024",
    reference="IRDAI/PP&GR/CIR/MISC/117/9/2024, Section I, Part B, item V.1(ii); Section II, Chapter V, item 22",
    in_force_from=date(2024, 9, 5),
    read_from="Master Circular on Protection of Policyholders' Interests, PDF from irdai.gov.in",
    read_on=_READ,
    exceptions=(
        "It speaks of a claim rejected or closed, so it is not used for a part deduction. It names no starting day; its own date is used. "
        "The person must still report a claim as early as possible (item V.1(i))."
    ),
)
ROOM_DEDUCTION_2020 = DatedRule(
    id="room_rent_deduction_2020",
    reference="IRDAI/HLT/REG/CIR/151/06/2020",
    in_force_from=date(2020, 10, 1),
    existing_products_by=date(2021, 3, 31),
    superseded_on=date(2024, 5, 29),
    read_from="Copy on taxguru.in; replaced by item 19 of " + _ANNEXURE_6,
    read_on=_READ,
    exceptions="No replacement was found in the 2024 circular, its annexure or the 2024 regulations. The policy's own wording decides.",
)
WAITING_36_MONTHS = DatedRule(
    id="waiting_36_months",
    reference="IRDAI (Insurance Products) Regulations, 2024, Schedule III, clauses 1.7 and 7",
    in_force_from=date(2024, 4, 1),
    existing_products_by=date(2024, 9, 30),
    read_from="Gazette copy, PDF from irdai.gov.in",
    read_on=_READ,
    exceptions=(
        "Clause 7 covers only a pre-existing disease that was declared. Clause 1.7 needs renewal without a break. Not for "
        "overseas travel policies. A policy not renewed since September 2024 may still state up to 48 months (regulation 9(3))."
    ),
)
WAITING_WORDING_2019 = DatedRule(
    id="waiting_period_wording_2019",
    reference="IRDAI/HLT/REG/CIR/177/09/2019, Chapter III, codes Excl01 to Excl03",
    in_force_from=date(2019, 10, 1),
    existing_products_by=date(2020, 9, 30),
    read_from="Guidelines on Standardization of Exclusions, PDF from irdai.gov.in",
    read_on=_READ,
    exceptions=(
        "Not in Annexure-6. Its 48 months were replaced by the 36 months of 2024; the accident and twelve-month points were not. "
        "Not for personal accident or travel policies. A raised sum insured starts its own waiting period."
    ),
)
GRIEVANCE_2024 = DatedRule(
    id="grievance_two_weeks_2024",
    reference="IRDAI/PP&GR/CIR/MISC/117/9/2024, Section I, Part B, item VI.2(i)",
    in_force_from=date(2024, 9, 5),
    read_from="Master Circular on Protection of Policyholders' Interests, PDF from irdai.gov.in",
    read_on=_READ,
    exceptions="Used by the deadline tracker, which only looks forward.",
)

RULES = (
    MORATORIUM_60_MONTHS, MORATORIUM_EIGHT_YEARS, SETTLEMENT_2024, DELAY_2017, CLAIMS_2024, ROOM_DEDUCTION_2020,
    WAITING_36_MONTHS, WAITING_WORDING_2019, GRIEVANCE_2024,
)


def status(rule: DatedRule, day: Optional[date]) -> RuleStatus:
    """``transition``: in force, but a product sold before the rule could still have the old terms."""
    if day is None:
        return "unknown_date"
    if day < rule.in_force_from:
        return "not_yet"
    if rule.superseded_on and day >= rule.superseded_on:
        return "superseded"
    if rule.existing_products_by and day <= rule.existing_products_by:
        return "transition"
    return "in_force"


# Number/month/year of the circulars listed in Annexure-6, replaced on 29 May 2024 (items 10 and 53 have no such number),
# then of those in Chapter IX of circular 117/9/2024, replaced on 5 September 2024 (only the ones with such a number).
_REPLACED_IN_2024 = """
193/7/2020 194/7/2020 225/8/2020 17/1/2015 95/4/2020 18/1/2021 199/7/2021 108/6/2022 150/7/2022 220/10/2022 244/12/2022
97/5/2017 36/1/2020 129/6/2020 146/6/2020 145/6/2020 149/6/2020 151/6/2020 152/6/2020 172/7/2020 197/7/2020 11/1/2021
25/2/2021 36/2/2021 38/3/2021 49/3/2021 51/3/2021 58/3/2021 119/5/2021 46/3/2022 102/5/2022 104/5/2022 190/9/2022
123/6/2023 190/10/2023 31/1/2024 59/2/2023 54/3/2020 156/6/2020 164/6/2020 189/7/2020 190/7/2020 192/7/2020 235/9/2020
253/10/2020 61/3/2021 62/3/2021 99/4/2021 102/4/2021 246/9/2021 57/3/2022
216/9/2011 298/12/2020 153/8/2013 34/1/2014 106/5/2015 194/11/2015 140/8/2015 135/7/2016 134/7/2016 149/6/2017 202/12/2018
173/9/2019 1/1/2019 38/3/2019 105/5/2022 116/5/2020 188/9/2022
""".split()
_REPLACED = frozenset(tuple(int(part) for part in entry.split("/")) for entry in _REPLACED_IN_2024)
_NUMBER = re.compile(r"/(\d+)/(\d{1,2})/(\d{4})\b")


def is_superseded(reference: str) -> bool:
    """True for a circular on one of IRDAI's two 2024 lists of replaced ones. False does not prove that it is still in force."""
    found = _NUMBER.search(reference)
    return bool(found) and tuple(int(part) for part in found.groups()) in _REPLACED
