"""
SchemeSetu — single source of truth for the scheme eligibility criteria the rule engine reports.

`agent.check_eligibility`, `reasoning_agent` and the consent-bounded recommendation trigger
(`triggers.py`, #92) all read these records.

Income is a NON-DETERMINATIVE factor. Neither scheme defines a single annual-income ceiling in
the official sources cited below, so the engine records and reports income but never uses it
to decide eligibility. The Phase-2 figures (PMJAY Rs 2,50,000; MJPJAY Rs 1,50,000) were
unverified project heuristics and have been removed. Rs 1.50 lakh was in fact MJPJAY's
per-family insurance cover for 2020-2024, not an income limit; the order of 28 July 2023
raised it to Rs 5 lakh (page 1).

- AB PM-JAY: families identified from SECC-2011 (6 rural deprivation / 11 urban occupational
  criteria), revised in January 2022 with state-verified databases; ASHA / Anganwadi Worker /
  Anganwadi Helper families since March 2024; every person aged 70+ irrespective of income
  since October 2024, by the age in Aadhaar. The engine asks for these facts and cannot look at
  the list itself. One state does not take part.
- MJPJAY: the GR dated 28 July 2023 extends the scheme to all families in Maharashtra: every
  ration card, whatever its colour, and families without one who show a domicile certificate.
  The integrated scheme runs from 1 July 2024. The engine asks for the state, the ration card and
  the special groups of page 3.

In Maharashtra the same order (page 3) also counts the families of the Antyodaya food scheme as AB
PM-JAY families, so the engine asks a family there about the kind of ration card (ADR-082).

Sources were retrieved on 2026-09-13 (the two PIB releases and the Jalna page) and on 2026-12-29
(both orders of Maharashtra and the FAQ of the National Health Authority). The Marathi orders were
read from the page images. What the MJPJAY order leaves open is in `verification_gaps`.
"""

from typing import Dict, FrozenSet, List, Literal, Optional

from pydantic import BaseModel, Field

# OFFICIAL_SOURCE_CITED: a Government statement of the rule itself (Cabinet decision, written
# parliamentary reply, order). OFFICIAL_RESTATEMENT_CITED: a Government portal restating an order
# whose text was not retrieved; no scheme rests on one now.
CriteriaProvenance = Literal["OFFICIAL_SOURCE_CITED", "OFFICIAL_RESTATEMENT_CITED"]
IncomeRole = Literal["NON_DETERMINATIVE"]
PageWarning = Literal["CHANGED", "GONE", "LONG_AGO"]

RETRIEVED_ON = "2026-09-13"  # the earliest reading; a citation with a later one says so
ORDERS_READ_ON = "2026-12-29"


class Citation(BaseModel):
    url: str
    document: str
    publisher: str
    date: Optional[str]  # as shown by the source; None when the page shows no date
    retrieved_on: str = RETRIEVED_ON
    pages: Optional[str] = Field(None, description="Page of the PDF, where the source is one")
    supports: str
    # Filled in for an answer, never in the records below (`source_pages`, `source_words`).
    page_warning: Optional[PageWarning] = Field(
        None, description="CHANGED or GONE: so the page was found at last_looked_on, after we read it. LONG_AGO: nobody has looked at it since that day"
    )
    last_looked_on: Optional[str] = Field(None, description="Day of the last look at the page: the reading, or a later comparison with it")
    in_our_words: Optional[Dict[str, str]] = Field(None, description="What the source says, in plain words, by language (en, hi, mr). Our summary, not a quotation")

    def on(self, pages: str, supports: str) -> "Citation":
        """The same document, for another page."""
        return self.model_copy(update={"pages": pages, "supports": supports})


class SchemeCriteria(BaseModel):
    scheme_name: str
    short_name: str
    applicable_states: Optional[FrozenSet[str]] = None  # None: applies in every state
    official_basis: str
    income_role: IncomeRole = "NON_DETERMINATIVE"
    criteria_not_evaluated: List[str]
    verification_steps: List[str]
    provenance: CriteriaProvenance
    citations: List[Citation]
    verification_gaps: List[str] = []

    def applies_to_state(self, state: Optional[str]) -> bool:
        if self.applicable_states is None:
            return True
        return (state or "").strip().lower() in self.applicable_states


_PIB_PUBLISHER = "Press Information Bureau, Ministry of Health and Family Welfare, Government of India"

SENIOR_CARD_FAQ = Citation(
    url="https://cgrms.nha.gov.in/FAQVayVandana.pdf",
    document="FAQs AB-PMJAY Vay Vandana Card",
    publisher="National Health Authority, Government of India",
    date="2026-06-24 (date of the PDF file)",
    retrieved_on=ORDERS_READ_ON,
    pages="1-2",
    supports=(
        "Everyone aged 70 or above is eligible whatever their income, by the age recorded in Aadhaar. If Aadhaar has only the "
        "birth year, 1 January of the following year counts as the date of birth. Aadhaar is the only document needed and "
        "e-KYC is mandatory. The card is made on beneficiary.nha.gov.in or in the Ayushman App."
    ),
)
MJPJAY_ORDER_2023 = Citation(
    url="https://gr.maharashtra.gov.in/gr/202307281406324417/mr",
    document="Government of Maharashtra order (GR) No. MaPhuYo-2023/Pra.Kra.160/Arogya 6 (in Marathi)",
    publisher="Public Health Department, Government of Maharashtra",
    date="2023-07-28",
    retrieved_on=ORDERS_READ_ON,
    pages="1-3",
    supports=(
        "The GR dated 28 July 2023 implements MJPJAY for all ration card holder families in the state and for families with a "
        "domicile certificate (page 2, clause 1(6)), and raises the cover from Rs 1.50 lakh to Rs 5 lakh per family per year "
        "(page 1). Page 3 names yellow, Annapurna, orange and white cards, families without any ration card, and special groups."
    ),
)
MJPJAY_ORDER_2025 = Citation(
    url="https://gr.maharashtra.gov.in/gr/202511041057022117/mr",
    document="Government of Maharashtra order (GR) No. MaPhuYo-2025/E-1044494/MJPJAY & AB-PMJAY (in Marathi)",
    publisher="Public Health Department, Government of Maharashtra",
    date="2025-11-04",
    retrieved_on=ORDERS_READ_ON,
    pages="1-2",
    supports=(
        "The integrated scheme has run since 1 July 2024 and includes all domiciled families of the state (page 1). The order "
        "revises the list of treatments: 2399, of which 223 are reserved for government hospitals (page 2)."
    ),
)
# The same orders, for one page each: what to carry and where to complain.
MJPJAY_PAPERS = MJPJAY_ORDER_2023.on(
    "3",
    "Papers that identify an MJPJAY patient: a ration card and a photo identity card; without a ration card, a domicile "
    "certificate or a certificate from the tahsildar, and a photo identity card. Government and semi-government employees also "
    "sign a declaration that they used no other government health scheme. People in a special group show the identity card of "
    "their institution and a photo identity card.",
)
PMJAY_ANTYODAYA = MJPJAY_ORDER_2023.on(
    "3",
    "In Maharashtra the AB PM-JAY families are those in the SECC list, the families of the Antyodaya food scheme, and others that the "
    "central government fixes on the state's recommendation. They get e-cards and are identified by them.",
)
MJPJAY_AROGYAMITRA = MJPJAY_ORDER_2023.on("4", "At least one Arogyamitra is appointed in every empanelled hospital.")
MJPJAY_COMPLAINTS = MJPJAY_ORDER_2023.on(
    "9",
    "The district monitoring and complaint committee, chaired by the District Collector, settles complaints received in the "
    "district. The state complaint committee is chaired by the chief executive officer of the State Health Assurance Society.",
)
PMJAY_HELPLINE = SENIOR_CARD_FAQ.on(
    "6",
    "When an empanelled hospital denies treatment, report the details of the hospital and the doctor and the reason to 14555. "
    "If 14555 is not reachable, 1800-111-565.",
)
PMJAY_STATE_NOT_IN = SENIOR_CARD_FAQ.on(
    "5", "West Bengal has not participated in PM-JAY thus far, so a card cannot be made there as of now."
)

PMJAY = SchemeCriteria(
    scheme_name="PMJAY (Ayushman Bharat)",
    short_name="PMJAY",
    official_basis=(
        "Family identified from SECC-2011 deprivation (rural) or occupational (urban) criteria, or "
        "from a state-verified beneficiary database; an ASHA, Anganwadi Worker or Anganwadi Helper "
        "family; or a member aged 70 or above, irrespective of income. No annual income ceiling "
        "is defined."
    ),
    criteria_not_evaluated=[
        "SECC-2011 deprivation/occupational listing or state-verified beneficiary database",
        "ASHA / Anganwadi Worker / Anganwadi Helper family",
        "age 70 or above (eligible irrespective of income)",
    ],
    verification_steps=[
        "Ask the help desk at an empanelled hospital whether your family is a listed AB PM-JAY "
        "beneficiary (every government hospital with in-patient services is empanelled).",
        "If a family member is aged 70 or above, they are eligible irrespective of income and can "
        "be issued a distinct AB PM-JAY card. It is made with Aadhaar on beneficiary.nha.gov.in or in "
        "the Ayushman App.",
        "If a family member is an ASHA, Anganwadi Worker or Anganwadi Helper, the family is covered "
        "under the March 2024 expansion.",
    ],
    provenance="OFFICIAL_SOURCE_CITED",
    citations=[
        Citation(
            url="https://www.pib.gov.in/PressReleasePage.aspx?PRID=2116209",
            document=(
                "Update on Ayushman Bharat Pradhan Mantri Jan Arogya Yojana (AB PM-JAY) "
                "(written reply in the Lok Sabha, Release ID 2116209)"
            ),
            publisher=_PIB_PUBLISHER,
            date="2025-03-28",
            supports=(
                "Beneficiary families were identified from SECC-2011 on 6 deprivation and 11 "
                "occupational criteria; the base was revised to 12 crore families in January 2022 "
                "with state-verified databases; ASHA/AWW/AWH families were added in March 2024; "
                "senior citizens aged 70+ were added on 29 October 2024 irrespective of "
                "socio-economic status."
            ),
        ),
        Citation(
            url="https://www.pib.gov.in/PressReleasePage.aspx?PRID=2053883",
            document=(
                "Cabinet approves health coverage to all senior citizens of the age 70 years and "
                "above irrespective of income under AB PM-JAY (Release ID 2053883)"
            ),
            publisher=_PIB_PUBLISHER,
            date="2024-09-11",
            supports=(
                "All senior citizens aged 70 and above are eligible irrespective of income, with a "
                "distinct card and a top-up cover for families already covered."
            ),
        ),
        SENIOR_CARD_FAQ,
    ],
)

MJPJAY = SchemeCriteria(
    scheme_name="MJPJAY (Mahatma Jyotirao Phule Jan Arogya Yojana)",
    short_name="MJPJAY",
    applicable_states=frozenset({"maharashtra", "mh"}),
    official_basis=(
        "All families in Maharashtra with a ration card of any colour or a domicile certificate (GR dated "
        "28 July 2023; integrated scheme in force from 1 July 2024). No annual income ceiling is defined."
    ),
    criteria_not_evaluated=[
        "the papers themselves (ration card or domicile certificate, and photo identity card)",
    ],
    verification_steps=[
        "Show the Arogyamitra at an MJPJAY network hospital your ration card and a photo identity card. "
        "Without a ration card, show a domicile certificate or a certificate from the tahsildar.",
        "The family is checked for AB PM-JAY first. A family is in one of the two schemes, never in both.",
        "Treatment is cashless at government and private network hospitals in Maharashtra.",
    ],
    provenance="OFFICIAL_SOURCE_CITED",
    citations=[
        MJPJAY_ORDER_2023,
        MJPJAY_ORDER_2025,
        Citation(
            url=(
                "https://zpjalna.maharashtra.gov.in/en/scheme/"
                "pradhan-mantri-jan-arogya-yojana-and-mahatma-jyotirao-phule-jan-arogya-yojana/"
            ),
            document="Pradhan Mantri Jan Arogya Yojana and Mahatma Jyotirao Phule Jan Arogya Yojana",
            publisher="Zilla Parishad Jalna, Government of Maharashtra",
            date="2025-02-21 (page last-updated stamp)",
            supports=(
                "The GR dated 28 July 2023 implements MJPJAY for all families in the state; the "
                "integrated scheme from 1 July 2024 covers all population of Maharashtra with "
                "Rs 5 lakh per family per year. Rs 1.50 lakh was the 2020-2024 MJPJAY cover."
            ),
        ),
    ],
    verification_gaps=[
        "The Maharashtra scheme order of 28 July 2023 does not say whether a family with a Maharashtra ration card that lives "
        "in another state is covered, and gives no helpline number and no time limit for a complaint: these could not be verified.",
    ],
)

SCHEME_CRITERIA: List[SchemeCriteria] = [PMJAY, MJPJAY]


def format_inr(amount: float) -> str:
    """Indian digit grouping: 250000 -> "2,50,000"."""
    digits = f"{int(round(amount))}"
    if len(digits) <= 3:
        return digits
    head, tail = digits[:-3], digits[-3:]
    groups = []
    while len(head) > 2:
        groups.insert(0, head[-2:])
        head = head[:-2]
    if head:
        groups.insert(0, head)
    return ",".join(groups + [tail])
