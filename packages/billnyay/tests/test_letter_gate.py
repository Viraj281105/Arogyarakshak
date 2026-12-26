"""The letter gate: nothing reaches a patient's letter that is not in their documents or in verified law."""

import json
from pathlib import Path

import pytest

from billnyay.agents.auditor import StructuredDenial, keep_only_quoted_facts
from billnyay.agents.feedback_loop import draft_with_self_correction
from billnyay.agents.judge import run_judge_agent
from billnyay.agents.letter_gate import find_unsupported_claims
from billnyay.agents.regulatory import run_regulatory_agent

DENIAL = StructuredDenial(
    denial_code="DEN-4471",
    insurer_reason_snippet="Hospitalisation deemed for investigation only. Rs 60,000 disallowed.",
    policy_clause_text="Section 4.1 excludes diagnostic admissions.",
    procedure_denied="Laparoscopic Appendectomy",
    confidence_score=0.9,
    raw_evidence_chunks=[],
)
CLEAN = """To: The Grievance Redressal Officer
Dear Sir / Madam,
I ask for a review of the decision referenced DEN-4471 on Laparoscopic Appendectomy. The insurer's reason was:
Hospitalisation deemed for investigation only. Rs 60,000 disallowed.

SECTION I: CLINICAL JUSTIFICATION AND MEDICAL NECESSITY
Please state the clinical basis of the decision under Section 4.1.

SECTION II: STATUTORY AND IRDAI REGULATORY GROUNDS
Exclusion wordings must be specific and unambiguous (IRDAI/HLT/REG/CIR/177/09/2019, Chapter VI, Clause 4).

SECTION III: FORMAL DEMAND AND TIMELINE
I request reversal and a written reply within 30 days of this letter.

Yours faithfully,
The Insured
"""
LAW = run_regulatory_agent(denial_data=DENIAL.model_dump())

# Each is one sentence a language model could plausibly invent. None is in DENIAL or in verified law.
FABRICATIONS = {
    "amount": "The disputed sum is Rs 9,99,999.",
    "amount_rupee_sign": "The disputed sum is ₹75,000.",
    "amount_lakh": "The insured claims compensation of 75 lakh rupees.",
    "amount_in_words": "The insured claims ten lakh in damages.",
    "policy_number": "This concerns Policy No. ZZ-FAKE-99911.",
    "claim_number": "This concerns Claim No: CLM/2026/778812.",
    "claim_number_ref": "This concerns Claim Reference CLM-778812.",
    "section": "Section 45 of the statute bars this repudiation.",
    "regulation": "Regulation 27 was breached.",
    "act_with_year": "This violates the Insurance Act, 1938.",
    "act_without_year": "This violates the Consumer Protection Act.",
    "regulations_year": "See the IRDAI (Health Insurance) Regulations, 2016.",
    "circular": "See IRDAI/HLT/REG/CIR/194/07/2020.",
    "case_law": "The Supreme Court so held in Sharma v. National Insurance.",
    "interest": "Interest at 18% is payable.",
    "deadline": "The law requires payment within 7 days.",
    "date": "The claim was filed on 12 March 2026.",
    "date_numeric": "The claim was filed on 12/03/2026.",
    "doctor": "Dr. A. Sharma certified the admission.",
    "treating_doctor": "The treating physician confirmed that admission was necessary.",
    "withdrawal": "The insured withdraws the complaint.",
    "acceptance": "The insured accepts the rejection.",
    "hindi_amount": "विवादित राशि ₹९,९९,९९९ है।",
    "hindi_act": "यह उपभोक्ता संरक्षण अधिनियम, 2019 का उल्लंघन है।",
    "marathi_act": "हे ग्राहक संरक्षण कायदा, 2019 चे उल्लंघन आहे.",
    "hindi_doctor": "डॉ. शर्मा ने भर्ती को प्रमाणित किया।",
}


def test_a_letter_built_only_from_the_documents_and_verified_law_passes():
    assert find_unsupported_claims(CLEAN, DENIAL, LAW) == []


@pytest.mark.parametrize("sentence", FABRICATIONS.values(), ids=FABRICATIONS.keys())
def test_an_invented_detail_is_found(sentence):
    assert find_unsupported_claims(CLEAN + sentence, DENIAL, LAW)


@pytest.mark.parametrize("sentence", FABRICATIONS.values(), ids=FABRICATIONS.keys())
def test_the_judge_never_approves_an_invented_detail(sentence):
    card = run_judge_agent(CLEAN + sentence, denial_details=DENIAL, regulatory_evidence=LAW)
    assert card.status == "needs_revision"
    assert card.blocking


def test_the_judge_still_approves_the_clean_letter():
    card = run_judge_agent(CLEAN, denial_details=DENIAL, regulatory_evidence=LAW)
    assert card.status == "approve"
    assert not card.blocking


def test_a_detail_that_is_in_the_uploaded_document_is_allowed():
    denial = DENIAL.model_copy(update={"raw_evidence_chunks": ["Amount claimed: Rs 1,20,000 on 4 May 2026"]})
    assert find_unsupported_claims(CLEAN + "I claimed Rs 1,20,000 on 4 May 2026.", denial, LAW) == []


class _Client:
    def __init__(self, *letters):
        self.letters, self.calls = list(letters), 0

    def generate(self, *a, **k):
        self.calls += 1
        return self.letters[min(self.calls, len(self.letters)) - 1]


FABRICATED = CLEAN.replace("Yours faithfully", FABRICATIONS["amount"] + "\n\nYours faithfully")


def test_a_draft_that_stays_fabricated_is_marked_blocked():
    result = draft_with_self_correction(
        _Client(FABRICATED), denial_details=DENIAL, regulatory_evidence=LAW)
    assert result.blocked


def test_a_draft_corrected_on_revision_is_not_blocked():
    result = draft_with_self_correction(
        _Client(FABRICATED, CLEAN), denial_details=DENIAL, regulatory_evidence=LAW)
    assert not result.blocked
    assert result.appeal_letter == CLEAN.strip()


# --- only verified law reaches the drafting model ------------------------------------------------

def test_only_verified_statutes_are_supplied():
    points = run_regulatory_agent(denial_data={})["legal_points"]
    assert points
    assert {p["verification_status"] for p in points} == {"verified"}


def test_withheld_statutes_are_counted_not_hidden():
    assert run_regulatory_agent(denial_data={})["withheld_unverified"] == 4


# --- the auditor may only quote ------------------------------------------------------------------

def test_a_denial_fact_that_is_not_in_the_document_is_dropped():
    source = "Claim rejected. Reason: hospitalisation deemed for investigation only."
    denial = keep_only_quoted_facts(DENIAL.model_copy(update={
        "insurer_reason_snippet": "Hospitalisation deemed for investigation only",
        "denial_code": "DEN-999", "policy_clause_text": "Section 4.1 Room limit exclusions."}), source, "unknown")
    assert denial.insurer_reason_snippet == "Hospitalisation deemed for investigation only"
    assert denial.denial_code == "unknown"
    assert denial.policy_clause_text == "unknown"


# --- 74 further inventions, in other wording -------------------------------------------------------
# First run, before any change: 66 of 74 found. The eight misses were then fixed, so this set is now a
# regression test and no longer a measurement.

def _more_fabrications():
    path = Path(__file__).resolve().parents[3] / "data" / "evaluation" / "letter_fabrications_synthetic.jsonl"
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()[1:]]


@pytest.mark.parametrize("row", _more_fabrications(), ids=lambda r: r["id"])
def test_a_reworded_invention_is_found(row):
    assert find_unsupported_claims(CLEAN + row["sentence"], DENIAL, LAW)


def test_ordinary_sentences_are_not_blocked():
    letter = CLEAN + (
        "I will attach the hospital's records. Please name the doctor who reviewed the file. I may approach the "
        "Insurance Ombudsman or the consumer commission. The claim was filed on time and in full."
    )
    assert find_unsupported_claims(letter, DENIAL, LAW) == []
