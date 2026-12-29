"""
What SchemeSetu leaves out because no official source for it is saved in this repository (ADR-068, ADR-073).

For the maintainer, never for the person using the app. When a document below has been read, add its citation and the rule
or paper it supports, then delete the line here.
"""

from typing import List, NamedTuple


class SourceGap(NamedTuple):
    missing: str
    settled_by: str


_SHAS = "State Health Assurance Society, Maharashtra: a circular or a written answer; the order of 28 July 2023 does not say"

SOURCE_GAPS: List[SourceGap] = [
    SourceGap("Whether a family with a Maharashtra ration card that lives in another state is covered by MJPJAY", _SHAS),
    SourceGap("The time limits for an MJPJAY complaint and the number of the MJPJAY call centre", _SHAS),
    SourceGap("Whether MJPJAY also asks for a proof of address, and how old a domicile certificate may be", _SHAS),
    SourceGap(
        "Identity and family papers a listed family shows for AB PM-JAY",
        "National Health Authority guidelines on beneficiary identification, on pmjay.gov.in or nha.gov.in",
    ),
    SourceGap(
        "Which paper shows that a member is an ASHA, Anganwadi Worker or Anganwadi Helper",
        "Ministry of Health and Family Welfare or National Health Authority circular on the March 2024 expansion",
    ),
    SourceGap(
        "The complaint office for AB PM-JAY and its time limits (the FAQ gives only the phone numbers)",
        "National Health Authority grievance redressal guidelines for AB PM-JAY",
    ),
    SourceGap(
        "The Maharashtra order on the scheme that the press reported in October 2026, and what it changes",
        "The order itself, from gr.maharashtra.gov.in. Nobody has found it, so no page of this project rests on it",
    ),
]
