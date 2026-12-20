"""A rejection or settlement letter must not be read as a bill (audit 2026-12-19, D9)."""

import pytest

from kadi.document_kind import is_insurer_letter

LETTERS = [
    "Subject: Repudiation of claim\nDear Mr. Rao,\nWe regret to inform you that your claim is rejected.\nAmount denied: 12,800",
    "Claim Rejection Letter\nReason: investigation only\nPolicy Clause: Section 4.1\nAmount claimed 48200",
    "CLAIM SETTLEMENT ADVICE\nDear Customer, your claim has been settled for Rs 40,000. Amount disallowed: Rs 8,200",
    "विषय: दावा अस्वीकृति\nप्रिय पॉलिसीधारक,\nआपका दावा अस्वीकार किया जाता है।",
    "विषय: दावा नामंजूर\nआदरणीय पॉलिसीधारक,\nआपला दावा नामंजूर करण्यात येत आहे.",
]
NOT_LETTERS = [
    "City Hospital\nTax Invoice\nBill No: 12\nRoom rent 5000\nTotal 12800",
    "City Hospital\nFinal Bill\nConsultation 500\nInsurance claim rejected items: gloves 200\nGrand Total 12800",
    "Discharge Summary\nDiagnosis: acute appendicitis\nPatient was stable",
    "Rx\nTab Paracetamol 650 1-0-1\nDr. Rao",
    "",
]


@pytest.mark.parametrize("text", LETTERS)
def test_an_insurer_letter_is_recognised(text):
    assert is_insurer_letter(text)


@pytest.mark.parametrize("text", NOT_LETTERS)
def test_a_bill_or_clinical_paper_is_not(text):
    assert not is_insurer_letter(text)
