"""
BimaNyay Clause Auditor.

Says whether the facts given support a ground to contest a claim decision, using only provisions
read from the regulator's own publications (ADR-033). Three outcomes: grounds found, more
information needed, or no ground found by these rules. It never estimates the chance of success.
The rules have NOT been reviewed by an insurance-law practitioner.
"""

import re
from dataclasses import dataclass, field
from typing import List

from bimanyay import catalogue
from bimanyay.models import ClaimDenialInput, DenialOutcome, RegulatoryViolation

# The moratorium of paragraph 13: 60 months of continuous coverage.
MORATORIUM_YEARS = 5.0


@dataclass
class Finding:
    outcome: DenialOutcome
    grounds: str
    violations: List[RegulatoryViolation] = field(default_factory=list)
    information_needed: List[str] = field(default_factory=list)
    questions_for_insurer: List[str] = field(default_factory=list)


def audit_claim_denial(input_data: ClaimDenialInput, language: str = "en") -> Finding:
    """Evaluates a claim repudiation or deduction.

    ``language`` ("en", "hi", "mr"; anything else is English) only selects wording; the outcome
    never depends on it. Hindi/Marathi wording is NEEDS NATIVE-SPEAKER QA.
    """
    # "pre-existing disease" and "PRE_EXISTING" are the same category (audit 2026-12-11, RT-02).
    category = re.sub(r"[\s\-]+", "_", input_data.denial_category.strip().upper())
    grounds: List[str] = []
    violations: List[str] = []
    needed: List[str] = []
    questions = ["committee"]
    covered = False  # whether any rule here speaks to this category

    if "PED" in category or "PRE_EXISTING" in category or "NON_DISCLOSURE" in category:
        covered = True
        if input_data.policy_age_years <= 0:
            needed.append("coverage_unknown")
        elif input_data.policy_age_years < MORATORIUM_YEARS:
            needed.append("pre_existing")
        elif input_data.fraud_alleged is False:
            grounds.append(catalogue.grounds("moratorium", language, policy_age_years=input_data.policy_age_years))
            violations.append("moratorium")
        else:
            needed.append("fraud")
    elif "INVESTIGATION" in category:
        covered = True
        needed.append("investigation")
    elif "ROOM_RENT" in category:
        covered = True
        needed.append("room_rent")
    elif "NECESSAR" in category:
        # No ground is stated: no official source on medical necessity has been read (ADR-033). The rules ask for the
        # insurer's clinical basis, and the clinical-review trigger routes the dispute to a named clinician.
        covered = True
        needed.append("medical_necessity")
        questions.append("necessity_basis")
    elif "EXCLUSION" in category:
        # The rules cannot read the exclusion's wording or judge whether it describes the treatment, so they never
        # report "no ground" here: they ask for the clause and how it applies.
        covered = True
        needed.append("exclusion")
        questions.append("exclusion_text")
    elif "DELAY" in category:
        covered = True
        needed.append("delay")
        questions += ["delay_guidance", "documents"]

    # Paragraph 17(b) applies to any repudiation or partial disallowance.
    if input_data.policy_clause_cited is False:
        grounds.append(catalogue.grounds("unnamed_terms", language))
        violations.append("unnamed_terms")
    if input_data.policy_clause_cited is not True:
        questions.append("terms")
    if input_data.policy_clause_cited is None and not covered:
        needed.append("policy_terms")

    if grounds:
        outcome: DenialOutcome = "GROUNDS_FOUND"
        summary = " ".join(grounds)
    elif needed:
        outcome = "NEEDS_MORE_INFORMATION"
        summary = catalogue.grounds("needs_information", language)
    else:
        outcome = "NO_GROUNDS_FOUND"
        summary = catalogue.grounds("none_found", language)

    return Finding(
        outcome=outcome,
        grounds=summary,
        violations=[RegulatoryViolation(**catalogue.violation(key, language)) for key in violations],
        information_needed=[catalogue.information(key, language) for key in needed],
        questions_for_insurer=[catalogue.question(key, language) for key in questions],
    )
