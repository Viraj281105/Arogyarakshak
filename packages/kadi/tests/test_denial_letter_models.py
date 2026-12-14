"""ADR-038: a letter fact is found (value + quote), not_found (nothing) or unclear (2+ candidates)."""

import pytest
from pydantic import ValidationError

from kadi.denial_letter import DenialLetterFacts, FactState, LetterFact, quote_appears_in


def test_found_needs_value_and_quote():
    fact = LetterFact.found("125000", "Rs. 1,25,000 is repudiated")
    assert fact.state is FactState.FOUND
    with pytest.raises(ValidationError):
        LetterFact(state=FactState.FOUND, value="125000")
    with pytest.raises(ValidationError):
        LetterFact(state=FactState.FOUND, quote="Rs. 1,25,000")


def test_not_found_carries_nothing():
    assert LetterFact.not_found().value is None
    with pytest.raises(ValidationError):
        LetterFact(state=FactState.NOT_FOUND, value="x")


def test_unclear_needs_two_different_candidates_and_no_value():
    assert LetterFact.unclear(["10000", "12000"]).state is FactState.UNCLEAR
    with pytest.raises(ValidationError):
        LetterFact.unclear(["10000"])
    with pytest.raises(ValidationError):
        LetterFact.unclear(["10000", " 10000 "])
    with pytest.raises(ValidationError):
        LetterFact(state=FactState.UNCLEAR, value="10000", candidates=["1", "2"])


def test_found_cannot_also_list_candidates():
    with pytest.raises(ValidationError):
        LetterFact(state=FactState.FOUND, value="1", quote="one", candidates=["1", "2"])


def test_every_field_defaults_to_not_found():
    facts = DenialLetterFacts()
    assert set(facts.states().values()) == {FactState.NOT_FOUND}
    assert "claim_number" in facts.states()


def test_quote_check_ignores_case_and_line_breaks_but_not_invented_text():
    letter = "Your claim no. HC-2291\nis repudiated under clause 4.2"
    assert quote_appears_in("claim no. hc-2291 is repudiated", letter)
    assert not quote_appears_in("claim no. HC-9999", letter)
    assert not quote_appears_in("   ", letter)
