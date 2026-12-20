"""The stated limit "'no seizures' still matches 'seizure'" was false: plurals were missed (audit 2026-12-19, D13)."""

import pytest

from kadi.clinical_review.safety import _term_pattern


@pytest.mark.parametrize("term,text", [
    ("seizure", "no seizures"), ("seizure", "two Seizures noted"), ("convulsion", "convulsions"),
    ("chest pain", "chest  pains"), ("seizure", "seizure"),
])
def test_a_term_matches_its_plural(term, text):
    assert _term_pattern(term).search(text)


@pytest.mark.parametrize("term,text", [("stroke", "strokeside"), ("unconscious", "subunconscious")])
def test_a_term_does_not_match_inside_another_word(term, text):
    assert not _term_pattern(term).search(text)
