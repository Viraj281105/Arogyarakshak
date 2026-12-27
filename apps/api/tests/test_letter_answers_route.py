"""The letter route proposes answers, and an answer changes an outcome only when it is sent as the person's own (ADR-059)."""

from tests.test_denial_letter_end_to_end import _signed_in

LETTER = (
    "Shree Synthetic Health Insurance Ltd\nDate: 04 November 2026\nPolicy No.: SYN/2026/1\n\nDear policyholder,\n\n"
    "Surgery for hernia is covered only after the specific disease waiting period of 24 months, Code Excl02. "
    "Your claim of Rs. 90,000 is rejected.\n\nYours faithfully,\nClaims team\n"
)
FACTS = dict(
    policy_number="SYN/2026/1", insurer_name="Shree Synthetic Health Insurance Ltd", policy_age_years=4, claimed_amount=90000,
    denied_or_deducted_amount=90000, denial_category="WAITING_PERIOD", denial_reason_raw="Waiting period of 24 months", diagnosis="Hernia",
    policy_clause_cited=True, insurer_letter_date="2026-11-04")
READ, ANALYZE = "/api/v1/bimanyay/denial-letter/read", "/api/v1/bimanyay/analyze"


def test_an_answer_is_proposed_with_the_letters_words_and_counts_only_once_sent():
    client = _signed_in()
    read = client.post(READ, files={"file": ("letter.txt", LETTER.encode(), "text/plain")})
    assert read.status_code == 200, read.text
    answers = read.json()["answers"]
    assert answers["waiting_period_kind"]["value"] == "SPECIFIC_DISEASE"
    assert "waiting period of 24 months" in answers["waiting_period_kind"]["quote"]
    assert answers["fraud_alleged"] == {"state": "not_found", "value": None, "quote": None, "candidates": [], "source": "rules"}

    # The server has read the letter, and still knows nothing the person did not send.
    unanswered = client.post(ANALYZE, json=FACTS).json()
    assert unanswered["outcome"] == "NEEDS_MORE_INFORMATION" and unanswered["regulatory_violations"] == []
    confirmed = client.post(ANALYZE, json={**FACTS, "waiting_period_kind": "SPECIFIC_DISEASE"}).json()
    assert confirmed["outcome"] == "GROUNDS_FOUND"


def test_an_unreadable_letter_proposes_no_answers():
    read = _signed_in().post(READ, files={"file": ("letter.txt", b"   ", "text/plain")})
    assert read.status_code == 200, read.text
    assert read.json()["status"] == "unreadable"
    assert all(fact["state"] == "not_found" for fact in read.json()["answers"].values())


def test_the_paid_amount_and_the_clause_reach_the_result():
    client = _signed_in()
    body = {**FACTS, "denial_category": "DELAYED_INTIMATION", "denial_reason_raw": "Late intimation", "policy_clause_text": "Clause 7.3"}
    full = client.post(ANALYZE, json=body).json()
    assert full["outcome"] == "GROUNDS_FOUND" and "Clause 7.3" in full["level_1_gro_appeal"]
    part = client.post(ANALYZE, json={**body, "paid_amount": 20000}).json()
    assert part["outcome"] == "NEEDS_MORE_INFORMATION"
    assert client.post(ANALYZE, json={**body, "paid_amount": 90001}).status_code == 422
