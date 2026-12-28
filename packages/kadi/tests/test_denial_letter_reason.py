"""Task 2.2 (ADR-038): the insurer's stated reason as an exact quote, and the clause it cites."""

import json
import re
from pathlib import Path

from kadi.denial_letter import FactState, quote_appears_in, read_letter
from kadi.denial_letter.reason import clause_cited, read_reason_and_clause, stated_reason
from kadi.denial_letter.reason_options import reason_options

DEV = Path(__file__).resolve().parents[3] / "data" / "evaluation" / "denial_letters_dev_synthetic.jsonl"


def _clause(text):
    return read_reason_and_clause(text)["clause_cited"]


def test_clause_with_and_without_a_name_and_section_prefix():
    assert _clause("As per Clause 3.7 of the policy, X.").value == "Clause 3.7"
    assert _clause("Exclusion 4.1 (Pre-existing Diseases) applies.").value == "Exclusion 4.1 (Pre-existing Diseases)"
    assert _clause("Under Section 5, Clause 5.3 (Room Rent Capping), the rent is cut.").value == (
        "Section 5, Clause 5.3 (Room Rent Capping)"
    )
    assert _clause("Exclusion 9(c) of the policy").value == "Exclusion 9(c)"


def test_clause_in_hindi_and_marathi_keeps_the_letters_own_digits():
    assert _clause("अपवर्जन खंड ७.४ (दंत उपचार) के अंतर्गत").value == "अपवर्जन खंड ७.४ (दंत उपचार)"
    assert _clause("अपवर्जन कलम ९(क) (सौंदर्य शस्त्रक्रिया) अंतर्गत").value == "अपवर्जन कलम ९(क) (सौंदर्य शस्त्रक्रिया)"
    assert _clause("पॉलिसीच्या कलम 6.1 नुसार").value == "कलम 6.1"


def test_no_clause_is_not_found_and_is_never_inferred_from_the_reason():
    text = "The claim is declined because the condition was pre-existing and not disclosed."
    got = read_reason_and_clause(text)
    assert got["clause_cited"].state is FactState.NOT_FOUND
    assert got["stated_reason"].state is FactState.FOUND


def test_two_different_clauses_are_unclear():
    fact = _clause("Clause 4.1 applies, and also Clause 7.2.")
    assert fact.state is FactState.UNCLEAR and fact.candidates == ["Clause 4.1", "Clause 7.2"]


def test_the_same_clause_twice_is_one_reference():
    assert _clause("Clause 4.1 says X. As noted, Clause 4.1 also says Y.").state is FactState.FOUND


def test_reason_is_the_exact_sentence():
    text = "Dear Sir,\n\nWe reviewed your claim.\nThe procedure was cosmetic in nature and excluded.\nRegards,\nClaims"
    fact = stated_reason(text)
    assert fact.state is FactState.FOUND
    assert fact.quote == "The procedure was cosmetic in nature and excluded."
    assert quote_appears_in(fact.quote, text)


def test_rupee_abbreviation_does_not_split_a_sentence():
    text = "With reference to your claim for Rs. 1,20,000 we found that you had pre-existing hypertension.\n"
    assert stated_reason(text).quote.startswith("With reference to your claim for Rs. 1,20,000")


def test_a_clause_number_does_not_split_a_sentence():
    text = "The claim falls under Clause 4.1 of the policy because the disease was pre-existing.\n"
    assert "Clause 4.1" in stated_reason(text).quote


def test_no_reason_wording_is_not_found():
    assert stated_reason("Dear Sir,\nWe write about your claim.\nRegards\n").state is FactState.NOT_FOUND


def test_equally_strong_reasons_of_different_kinds_are_unclear_not_a_pick():
    text = "The stay was not medically necessary.\n\nThe procedure was cosmetic.\n"
    fact = stated_reason(text)
    assert fact.state is FactState.UNCLEAR and len(fact.candidates) == 2


def test_hindi_and_marathi_reasons():
    assert "पहले से मौजूद" in stated_reason("हमने जाँच की। यह पहले से मौजूद बीमारी को छिपाना है।\n").quote
    assert "वैद्यकीयदृष्ट्या" in stated_reason("तपासणी केली. रुग्णालयात राहणे वैद्यकीयदृष्ट्या आवश्यक नव्हते.\n").quote


def test_read_letter_combines_all_eight_facts():
    text = (
        "Date: 12 November 2026\nPolicy No.: EAC/2025/1\nClaim No.: EAC/W/26/1\n\n"
        "Your claim for Rs. 40,000 is declined because the room rent exceeded the limit under Clause 5.3.\n"
        "Amount paid: Rs. 0\nAmount denied: Rs. 40,000\n"
    )
    f = read_letter(text)
    assert f.clause_cited.value == "Clause 5.3"
    assert f.stated_reason.state is FactState.FOUND
    assert f.policy_number.value == "EAC/2025/1" and f.denied_amount.value == "40000"
    assert f.insurer_name.state is FactState.NOT_FOUND  # not read by rules yet


def test_dev_split_clause_exact_and_every_reason_quote_is_in_the_letter():
    """Dev split only (the held-out letters are scored once, not here)."""
    rows = [json.loads(line) for line in DEV.read_text(encoding="utf-8").splitlines()]
    squash = lambda s: re.sub(r"\s+", " ", s).strip()  # noqa: E731
    for row in rows:
        facts = read_reason_and_clause(row["text"])
        label = row["labels"]["clause_cited"]
        got = facts["clause_cited"]
        if label["state"] == "found":
            assert got.state is FactState.FOUND and squash(got.value) == squash(label["value"]), row["id"]
        else:
            assert got.state is FactState.NOT_FOUND, row["id"]
        reason = facts["stated_reason"]
        # In some dev letters two sentences are too close to call, so none is asserted.
        if reason.state is FactState.FOUND:
            assert quote_appears_in(reason.quote, row["text"]), row["id"]
        else:
            assert row["id"] in {"en-03", "en-04", "en-06", "mr-02"} and reason.state is FactState.UNCLEAR, row["id"]
    assert clause_cited("", "").state is FactState.NOT_FOUND


# --- which sentence is "the reason" (task 2.7 follow-up): clause demotion and the person tiebreak ---------------

def test_a_sentence_that_only_cites_a_clause_ranks_below_one_that_states_the_reason():
    letter = (
        "Under Clause 5.3 the room rent is capped.\n\n"
        "The room rent you were charged exceeded the cap.\n"
    )
    fact = read_reason_and_clause(letter)["stated_reason"]
    assert fact.state is FactState.FOUND and fact.value == "The room rent you were charged exceeded the cap."


def test_among_equal_sentences_the_one_addressed_to_the_person_comes_first():
    """Too close to name one (ADR-064), so the person picks; the sentence about them is offered first."""
    letter = "The stay was for investigations only.\n\nYou were admitted for investigations only.\n"
    assert reason_options(letter)[0] == "You were admitted for investigations only."


def test_addressing_the_person_never_lifts_a_weaker_sentence_over_a_stronger_one():
    letter = (
        "The room rent exceeded the cap, and room rent limits apply to all room rent charges.\n\n"
        "If you disagree you may write to us.\n"
    )
    fact = read_reason_and_clause(letter)["stated_reason"]
    assert fact.state is FactState.FOUND and fact.value.startswith("The room rent exceeded the cap")


def test_a_refusal_that_repeats_the_claimed_amount_does_not_hide_the_finding():
    letter = "The stay was for investigations only.\n\nYour claim of Rs. 85,000 for investigations only cannot be paid.\n"
    assert "The stay was for investigations only." in reason_options(letter)


# --- sentences that mention the reason without stating it (rank one step lower) -------------------------------

def test_a_sentence_that_only_points_at_a_list_ranks_below_the_one_that_states_the_reason():
    letter = (
        "The cataract surgery is excluded because it falls inside the waiting period.\n\n"
        "The waiting period exclusion is listed in the schedule of your policy.\n"
    )
    assert read_reason_and_clause(letter)["stated_reason"].value.startswith("The cataract surgery is excluded")


def test_a_sentence_that_only_recites_the_rule_ranks_below_the_one_that_applies_it():
    # One reason-word each (a tie), and the recital is the one addressed to the person: without the demotion the
    # person tiebreak would pick the recital.
    letter = (
        "You were required to inform us within 48 hours of an emergency admission.\n\n"
        "Our records show the notice arrived after nine days, which is a delay.\n"
    )
    assert read_reason_and_clause(letter)["stated_reason"].value.startswith("Our records show the notice arrived")


def test_a_lone_sentence_that_only_recites_the_rule_is_not_asserted_as_the_reason():
    fact = read_reason_and_clause("You were required to inform us within 48 hours of an emergency admission.\n")["stated_reason"]
    assert fact.state is FactState.NOT_FOUND


def test_several_sentences_that_only_cite_or_point_are_offered_as_a_choice_not_asserted():
    letter = (
        "Under Clause 4.1 the exclusions listed in Annexure I apply.\n\n"
        "Further exclusions are set out in Clause 5.3 of the policy.\n"
    )
    fact = read_reason_and_clause(letter)["stated_reason"]
    assert fact.state is FactState.UNCLEAR and len(fact.candidates) == 2 and fact.value is None
    assert all(quote_appears_in(c, letter) for c in fact.candidates)


def test_one_plain_sentence_among_demoted_ones_is_still_asserted():
    letter = "Under Clause 5.3 the room rent is capped.\n\nThe room rent you were charged exceeded the cap.\n"
    assert read_reason_and_clause(letter)["stated_reason"].state is FactState.FOUND
