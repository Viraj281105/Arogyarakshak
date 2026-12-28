"""
What SchemeSetu leaves out because no official source for it is saved in this repository (ADR-068).

For the maintainer, never for the person using the app. When a document below has been read, add its citation and the rule
or paper it supports, then delete the line here.
"""

from typing import List, NamedTuple


class SourceGap(NamedTuple):
    missing: str
    settled_by: str


_MJPJAY_ORDER = "Government of Maharashtra order (GR) dated 28 July 2023 on MJPJAY, full text, from the state's GR site or jeevandayee.gov.in"

SOURCE_GAPS: List[SourceGap] = [
    SourceGap("Whether the kind (colour) of ration card changes MJPJAY cover, so the kind is not asked", _MJPJAY_ORDER),
    SourceGap("Whether a Maharashtra family without a ration card is covered, and what it can show instead", _MJPJAY_ORDER),
    SourceGap("Whether a family with a Maharashtra ration card that lives in another state is covered", _MJPJAY_ORDER),
    SourceGap("Identity, address and photo papers the MJPJAY desk needs", _MJPJAY_ORDER),
    SourceGap(
        "Identity and family papers a listed family shows for AB PM-JAY",
        "National Health Authority guidelines on beneficiary identification, on pmjay.gov.in or nha.gov.in",
    ),
    SourceGap(
        "Which paper proves the age of a member aged 70 or above, and where the card is made",
        "National Health Authority guidelines on enrolling senior citizens aged 70 and above (after 29 October 2024)",
    ),
    SourceGap(
        "Which paper shows that a member is an ASHA, Anganwadi Worker or Anganwadi Helper",
        "Ministry of Health and Family Welfare or National Health Authority circular on the March 2024 expansion",
    ),
    SourceGap(
        "The complaint office, its time limits and the helpline number for AB PM-JAY",
        "National Health Authority grievance redressal guidelines for AB PM-JAY",
    ),
    SourceGap("The complaint office, its time limits and the helpline number for MJPJAY", "State Health Assurance Society, Maharashtra: grievance page or order"),
    SourceGap(
        "That the PM-JAY beneficiary portal is still at the recorded address, and what it asks for",
        "A dated reading of https://beneficiary.nha.gov.in",
    ),
]
