"""The Judge scores an offline hospital-bill query with bill-query criteria, not denial-appeal ones.

Before this change the offline bill letter was scored as if it were an insurer-denial appeal, so a
correct letter was marked "needs_revision" for lacking a clinical-justification section, a
statutory section and a denial code that a bill query has no reason to carry.
"""

import pytest

from billnyay.agents.auditor import StructuredDenial
from billnyay.agents.judge import run_judge_agent
from billnyay.bill_query_letter import QueriedLine, render_bill_query_letter

NO_DENIAL = StructuredDenial(
    denial_code="Not specified in the supplied documents",
    insurer_reason_snippet="Not specified in the supplied documents",
    policy_clause_text="Not specified in the supplied documents",
    procedure_denied="Not specified in the supplied documents",
    confidence_score=0.0,
    raw_evidence_chunks=[],
)

LINES = [QueriedLine("Laparoscopic Cholecystectomy", 48000.0, 31000.0), QueriedLine("MRI Brain", 9000.0, 4500.0)]


@pytest.mark.parametrize("language", ["en", "hi", "mr"])
def test_correct_bill_query_letter_is_approved(language):
    letter = render_bill_query_letter(LINES, "2026 v1", language)
    card = run_judge_agent(letter, denial_details=NO_DENIAL, letter_kind="hospital_bill_query")
    assert card.status == "approve", [i.description for i in card.issues]
    assert not any(i.id.startswith(("FACT", "STRUCT-")) and "clinical" in i.description for i in card.issues)


def test_same_letter_judged_as_a_denial_appeal_still_fails():
    """Guards the default: omitting letter_kind keeps the strict denial-appeal criteria."""
    letter = render_bill_query_letter(LINES, "2026 v1", "en")
    assert run_judge_agent(letter, denial_details=NO_DENIAL).status == "needs_revision"


def test_bill_query_with_no_itemised_amounts_is_flagged():
    letter = (
        "SUBJECT: Request for an itemised explanation of hospital charges\n\nTo the Billing Department,\n\n"
        "I would like an explanation of the charges on my bill. " * 4 + "\nYours faithfully,\nThe patient\n"
    )
    card = run_judge_agent(letter, denial_details=NO_DENIAL, letter_kind="hospital_bill_query")
    assert card.status == "needs_revision"
    assert any("itemised" in i.description.lower() for i in card.issues)


def test_bill_query_that_claims_a_rejected_claim_is_flagged():
    letter = render_bill_query_letter(LINES, "2026 v1", "en") + "\nMy claim was rejected under denial code DEN-9.\n"
    card = run_judge_agent(letter, denial_details=NO_DENIAL, letter_kind="hospital_bill_query")
    assert any(i.id.startswith("HALLUC") for i in card.issues)


def test_leftover_placeholder_in_a_bill_query_is_still_flagged():
    letter = render_bill_query_letter(LINES, "2026 v1", "en") + "\n[POLICYHOLDER NAME]\n"
    card = run_judge_agent(letter, denial_details=NO_DENIAL, letter_kind="hospital_bill_query")
    assert any(i.id == "TONE-1" for i in card.issues)


def test_unknown_letter_kind_is_rejected():
    with pytest.raises(ValueError):
        run_judge_agent("x", letter_kind="something_else")
