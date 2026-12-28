"""Task 2.7: the per-field scorer for the rejection-letter reader.

The arithmetic is checked on tiny hand-made cases first, so a wrong formula cannot hide behind the dev
numbers. The dev split is then scored as a regression floor (rules were tuned on it, so it is not an
accuracy figure). The held-out split is never scored here.
"""

import pytest

from app.evaluation.denial_extraction import (
    FIELDS,
    HeldoutNotAllowed,
    classify,
    evaluate_denial_extraction,
    load_letters,
    SPLIT_FILES,
)
from kadi.denial_letter import DenialLetterFacts, LetterFact

NF = {"state": "not_found", "value": None, "quote": None, "candidates": []}


def _gold(value):
    return {"state": "found", "value": value, "quote": value, "candidates": []}


def test_classify_covers_every_outcome():
    assert classify("policy_number", _gold("A-1"), "found", " a-1 ") == "correct"
    assert classify("policy_number", _gold("A-1"), "found", "A-2") == "wrong"
    assert classify("policy_number", _gold("A-1"), "not_found", None) == "missed"
    assert classify("policy_number", _gold("A-1"), "unclear", None) == "missed"
    assert classify("policy_number", NF, "found", "A-1") == "spurious"
    assert classify("policy_number", {**NF, "state": "unclear", "candidates": ["1", "2"]}, "found", "1") == "spurious"
    assert classify("policy_number", NF, "not_found", None) == "abstained"


def test_stated_reason_matches_by_containment_but_other_fields_do_not():
    long = "The stay was for investigations only and no active treatment was given."
    assert classify("stated_reason", _gold("investigations only"), "found", long) == "correct"
    assert classify("clause_cited", _gold("Clause 4"), "found", "Clause 4.2") == "wrong"


def _row(letter_id, **gold_values):
    labels = {f: NF for f in FIELDS}
    for field, value in gold_values.items():
        labels[field] = _gold(value)
    return {"id": letter_id, "language": "en", "text": letter_id, "labels": labels}


def _reader(by_text):
    def read(text):
        facts = DenialLetterFacts()
        for field, value in by_text[text].items():
            setattr(facts, field, LetterFact.found(value, value))
        return facts

    return read


def test_precision_recall_and_wrong_value_rate_on_known_cases():
    rows = [
        _row("a", policy_number="P1", claim_number="C1"),
        _row("b", policy_number="P2"),
        _row("c"),
    ]
    reader = _reader({"a": {"policy_number": "P1"}, "b": {"policy_number": "WRONG"}, "c": {"policy_number": "P9"}})
    result = evaluate_denial_extraction(rows, reader)
    policy = result["per_field"]["policy_number"]
    # a correct, b wrong, c spurious
    assert (policy["correct"], policy["wrong"], policy["spurious"], policy["missed"]) == (1, 1, 1, 0)
    assert policy["precision"] == pytest.approx(1 / 3, abs=1e-4)
    assert policy["recall"] == pytest.approx(1 / 2, abs=1e-4)
    assert policy["wrong_value_rate"] == pytest.approx(2 / 3, abs=1e-4)
    claim = result["per_field"]["claim_number"]
    assert (claim["missed"], claim["abstained"]) == (1, 2)
    assert claim["precision"] is None and claim["recall"] == 0.0  # nothing asserted, nothing found
    assert {p["id"] for p in result["wrong_or_spurious"]} == {"b", "c"}


def test_heldout_split_is_refused_unless_asked_for_by_name():
    with pytest.raises(HeldoutNotAllowed):
        load_letters("heldout")
    with pytest.raises(ValueError):
        load_letters("test")


@pytest.mark.parametrize("split", sorted(s for s in SPLIT_FILES if s.startswith("heldout")))
def test_every_heldout_split_is_guarded_and_complete(split):
    """Checks the file is there and whole, without scoring it."""
    with pytest.raises(HeldoutNotAllowed):
        load_letters(split)
    rows = load_letters(split, allow_heldout=True)
    assert len(rows) == {"heldout": 10, "heldout9": 36, "heldout10": 36, "heldout11": 36}.get(split, 12)
    assert {r["split"] for r in rows} == {split}


def test_dev_split_regression_floor():
    """Dev only, tuned on: a floor against regressions, not an accuracy claim."""
    rows = load_letters("dev")
    assert len(rows) == 20 and all(r["split"] == "dev" for r in rows)
    result = evaluate_denial_extraction(rows)
    assert result["synthetic"] is True and result["letters"] == 20
    fields = result["per_field"]
    # Known state on dev, recorded honestly (task 2.7 first run):
    #  * every field except stated_reason never asserts a wrong or spurious value;
    #  * stated_reason is the weak field: 12 of 20 match the labelled sentence (11 before the clause demotion and person tiebreak), 8 are a different
    #    sentence (the reader picks the highest-scoring reason sentence, the author labelled another);
    #  * insurer_name is read from the letterhead since 2026-12-15 (19 of 20 on dev; it was 0 of 20 before).
    for field in FIELDS:
        if field != "stated_reason":
            assert fields[field]["wrong"] == 0 and fields[field]["spurious"] == 0, (field, result["wrong_or_spurious"])
    assert fields["stated_reason"]["correct"] >= 12
    # The reader does not assert a reason that only cites a clause, points at a list or recites a rule: 3 of the 8
    # wrong reasons became "not found" (week plan 3.6 follow-up). A rise in wrong reasons here is a regression.
    assert fields["stated_reason"]["wrong"] <= 5, fields["stated_reason"]
    assert result["overall"]["wrong_value_rate"] <= 0.03
    assert fields["insurer_name"]["correct"] >= 18 and fields["insurer_name"]["spurious"] == 0
    assert result["overall"]["recall"] >= 0.9
    # Every field is scored, none silently dropped.
    assert set(fields) == set(FIELDS)


# --- the "either defensible sentence" measure -------------------------------------------------------------------------


def _reader_returning(value):
    def read(_text):
        facts = {f: LetterFact.not_found() for f in FIELDS}
        facts["stated_reason"] = LetterFact.found(value, value)
        return DenialLetterFacts(**facts)

    return read


def _reason_row(gold_value):
    row = _row("en-x")
    row["labels"]["stated_reason"] = _gold(gold_value)
    return row


def test_a_different_sentence_of_the_same_kind_is_counted_separately_not_as_correct():
    row = _reason_row("You were admitted for investigations only.")
    reader = _reader_returning("Admission for investigations only is not within the definition of hospitalisation.")
    result = evaluate_denial_extraction([row], reader=reader)
    assert result["per_field"]["stated_reason"]["wrong"] == 1  # the strict figure is unchanged
    same = result["stated_reason_same_kind"]
    assert same == {"strict_wrong": 1, "same_kind": 1, "different_kind": 0, "wrong_value_rate_if_same_kind_accepted": 0.0}


def test_a_sentence_of_another_kind_stays_wrong_under_both_measures():
    row = _reason_row("The disease was pre-existing and not disclosed.")
    reader = _reader_returning("The room rent exceeds the eligible limit.")
    same = evaluate_denial_extraction([row], reader=reader)["stated_reason_same_kind"]
    assert (same["strict_wrong"], same["same_kind"], same["different_kind"]) == (1, 0, 1)
    assert same["wrong_value_rate_if_same_kind_accepted"] == round(1 / 9, 4)


def test_a_sentence_with_no_reason_wording_is_never_the_same_kind():
    row = _reason_row("You were admitted for investigations only.")
    same = evaluate_denial_extraction([row], reader=_reader_returning("Thank you for your patience."))["stated_reason_same_kind"]
    assert same["same_kind"] == 0 and same["different_kind"] == 1


def test_the_reason_options_keep_their_measured_coverage():
    """A floor, not a score: these sets are spent (``heldout9`` to ``heldout11`` are left out: each is scored once). Sets 7 and 8 were set aside while the ranking was built (22 of 24)."""
    from app.evaluation.denial_extraction import SPLIT_FILES, evaluate_reason_options, load_letters

    rows = [r for split in SPLIT_FILES if split not in ("heldout9", "heldout10", "heldout11") for r in load_letters(split, allow_heldout=True)]
    result = evaluate_reason_options(rows)
    assert result["letters"] == 114
    assert result["in_options"] >= 104
    assert result["first_option"] >= 77
