"""Answers a rejection letter gives to the questions the rules ask, proposed for the person to confirm (ADR-059)."""

import pytest

from kadi.denial_letter import FactState, quote_appears_in, read_answers


def value(letter, name):
    fact = getattr(read_answers(letter), name)
    if fact.state is FactState.FOUND:
        assert quote_appears_in(fact.quote, letter)
    return fact.value


@pytest.mark.parametrize("letter, kind", [
    ("Your claim falls within the initial waiting period of 30 days.", "INITIAL"),
    ("Rejected under Exclusion Code Excl03.", "INITIAL"),
    ("Cataract is a listed condition with a waiting period of 24 months. See specified disease waiting period, Code-Excl02.", "SPECIFIC_DISEASE"),
    ("The specific disease waiting period of two years is not over.", "SPECIFIC_DISEASE"),
    ("The waiting period for pre-existing diseases has not ended.", "PRE_EXISTING"),
    ("पहले से मौजूद बीमारी की प्रतीक्षा अवधि पूरी नहीं हुई है।", "PRE_EXISTING"),
    ("आधीपासून असलेल्या आजाराचा प्रतीक्षा कालावधी संपलेला नाही.", "PRE_EXISTING"),
    ("पहले 30 दिनों की प्रतीक्षा अवधि में दावा देय नहीं है।", "INITIAL"),
    ("Surgery for hernia is covered only after a waiting period of 24 months.", "SPECIFIC_DISEASE"),
    ("A waiting period of two years applies to joint replacement.", "SPECIFIC_DISEASE"),
    ("मोतियाबिंद के ऑपरेशन पर दो वर्ष की प्रतीक्षा अवधि लागू है।", "SPECIFIC_DISEASE"),
    ("हर्नियाच्या शस्त्रक्रियेसाठी दोन वर्षांचा प्रतीक्षा कालावधी आहे.", "SPECIFIC_DISEASE"),
    ("Surgery for a pre-existing disease has a waiting period of 24 months.", "PRE_EXISTING"),
    ("A waiting period of 24 months applies.", None),
    ("The surgery took place within five months of the policy start and falls under the waiting period.", None),
    ("शल्यक्रिया पॉलिसी शुरू होने के पाँच माह के भीतर हुई, यह दावा प्रतीक्षा अवधि के अंतर्गत आता है।", None),
    ("Your surgery falls within the waiting period.", None),
    ("Pre-existing disease was not disclosed.", None),
    ("Please reply within 30 days.", None),
    ("The waiting period is not over.", None),
    ("The 30-day waiting period and the pre-existing disease waiting period both apply.", None),
    ("The initial waiting period of 30 days is not the ground of rejection.", None),
    ("You may submit a fresh claim after the initial waiting period of 30 days.", None),
])
def test_waiting_period(letter, kind):
    assert value(letter, "waiting_period_kind") == kind


@pytest.mark.parametrize("letter, kind, size", [
    ("Rs. 12,000 was deducted as 20% co-payment under your policy.", "CO_PAYMENT", "20"),
    ("A co-pay of 10 per cent applies.", "CO_PAYMENT", "10"),
    ("The policy has a sub-limit of Rs. 40,000 for cataract surgery.", "SUB_LIMIT", "40000"),
    ("The sub-limit for cataract is INR 40,000 per eye.", "SUB_LIMIT", "40000"),
    ("पॉलिसी में 20% सह-भुगतान लागू है।", "CO_PAYMENT", "20"),
    ("पॉलिसीत २०% सह-पेमेंट आहे.", "CO_PAYMENT", "20"),
    ("Rs. 20,000 was deducted because of the sub-limit.", "SUB_LIMIT", None),
    ("Co-payment applies. We settled 80% of the bill.", "CO_PAYMENT", None),
    ("Co-payment of 10% or 20% applies.", "CO_PAYMENT", None),
    ("A co-payment of 120% applies.", "CO_PAYMENT", None),
    ("The sub-limit of Rs. 40,000 and a co-payment of 10% apply.", None, None),
    ("Co-payment, if any, is shown in the annexure.", None, None),
    ("The room rent sub-limit of Rs. 5,000 was exceeded.", None, None),
])
def test_policy_limit(letter, kind, size):
    assert (value(letter, "policy_limit_kind"), value(letter, "policy_limit_value")) == (kind, size)


@pytest.mark.parametrize("letter, held", [
    ("The discharge summary and indoor case papers were not submitted.", "YES"),
    ("Claim closed for want of documents: discharge summary, itemised bill.", "YES"),
    ("डिस्चार्ज सारांश के दस्तावेज़ जमा नहीं किए गए।", "YES"),
    ("The discharge summary and a cancelled cheque were not submitted.", None),
    ("The discharge summary was not submitted. Your identity proof is also not received.", None),
    ("The discharge summary was not submitted.\nAlso pending: cancelled cheque", None),
    ("The discharge summary was not submitted. Also required:\n1. Final bill\n2. PAN card", None),
    ("The required documents were not submitted.", None),
    ("We have examined the discharge summary.", None),
])
def test_missing_papers(letter, held):
    assert value(letter, "missing_papers_from_hospital") == held


@pytest.mark.parametrize("letter, alleged", [
    ("The claim is repudiated on the ground of fraud.", "YES"),
    ("You fraudulently concealed your illness.", "YES"),
    ("दावा धोखाधड़ी के कारण अस्वीकार किया गया है।", "YES"),
    ("फसवणूक केल्यामुळे दावा नाकारला आहे.", "YES"),
    ("No fraud is alleged.", None),
    ("If any fraud is found, the policy may be cancelled.", None),
    ("To report fraud, call our helpline.", None),
    ("Your claim is rejected.", None),
])
def test_fraud(letter, alleged):
    assert value(letter, "fraud_alleged") == alleged


def test_an_empty_letter_gives_no_answers():
    assert all(fact.state is FactState.NOT_FOUND for _, fact in read_answers(""))
