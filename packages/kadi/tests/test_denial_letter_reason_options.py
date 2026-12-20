"""The sentences a person can pick the insurer's reason from (2026-12-20).

The reader used to name one sentence, and was right 53% of the time when it did. Every letter here is invented.
"""

import time

import pytest

from kadi.denial_letter import quote_appears_in, reason_options

HEAD = "Example General Insurance Co. Ltd.\nPolicy No: EX-1\n\nDear Policyholder,\n\n"
TAIL = (
    "\n\nYou may write to our Grievance Officer within 15 days if you disagree.\n"
    "This letter does not waive any of our rights.\nFor help call 1800 000 000 or email help@example.com.\n\nYours faithfully,\nClaims"
)


def _options(body):
    return reason_options(HEAD + body + TAIL)


@pytest.mark.parametrize(
    "body, reason",
    [
        # Wording the reason lexicon already knows.
        ("We refer to your claim. The stay was for investigations only. The claim is therefore not payable.",
         "The stay was for investigations only."),
        # Wording it does not know: found from "because", "therefore" and refusal words.
        ("We cannot settle the claim because the original bills were never submitted.",
         "We cannot settle the claim because the original bills were never submitted."),
        ("The hospital is not on our approved list. We are therefore unable to pay the claim.",
         "The hospital is not on our approved list."),
        ("आपने मूल बिल जमा नहीं किए। इसलिए दावे का भुगतान नहीं किया जा सकता।", "आपने मूल बिल जमा नहीं किए।"),
        ("मूळ बिले सादर न केल्यामुळे दावा नामंजूर करण्यात येत आहे.", "मूळ बिले सादर न केल्यामुळे दावा नामंजूर करण्यात येत आहे."),
    ],
)
def test_the_reason_is_one_of_the_options(body, reason):
    assert reason in _options(body)


def test_two_possible_reasons_are_both_offered():
    options = _options(
        "The admission was intimated to us nine days late. The room rent exceeds your limit, hence a proportionate deduction was made.")
    assert any("nine days late" in o for o in options) and any("room rent" in o for o in options)


def test_at_most_three_options():
    body = " ".join(f"The claim is not payable because item {n} was not submitted." for n in range(1, 8))
    assert len(_options(body)) == 3


@pytest.mark.parametrize("word", ["Dear", "Grievance", "waive", "1800", "Yours", "Policy No"])
def test_the_rest_of_the_letter_is_never_offered(word):
    options = _options("The stay was for investigations only. The claim is therefore not payable.")
    assert options and not [o for o in options if word in o]


def test_a_reason_the_letter_rules_out_is_not_offered():
    options = _options(
        "The late intimation is not treated as the ground. The claim is rejected because the surgery was cosmetic.")
    assert options == ["The claim is rejected because the surgery was cosmetic."]


def test_every_option_is_in_the_letter_word_for_word():
    letter = HEAD + "We cannot settle the\nclaim because the original\nbills were never submitted." + TAIL
    options = reason_options(letter)
    assert options and all(quote_appears_in(o, letter) for o in options)


@pytest.mark.parametrize("text", ["", "   ", HEAD])
def test_nothing_is_offered_when_nothing_gives_a_reason(text):
    assert reason_options(text) == []


def test_a_repeated_sentence_is_offered_once():
    line = "The claim is rejected because the surgery was cosmetic."
    assert _options(f"{line} Please note the following. {line}").count(line) == 1


@pytest.mark.parametrize("text", ["because " * 4000, "दावा " * 5000, "a. " * 8000, "not " * 8000, "claim: " * 4000])
def test_a_hostile_letter_is_read_quickly(text):
    start = time.perf_counter()
    reason_options(text[:20000])
    assert time.perf_counter() - start < 2


@pytest.mark.parametrize("footer", [
    "SYNTHETIC DOCUMENT FOR DEMONSTRATION ONLY - NOT A REAL INSURER LETTER",
    "This is a computer generated document and does not require a signature.",
    "This is a system-generated letter. No signature is needed on this document.",
    "IMPORTANT DOCUMENTS ENCLOSED",
])
def test_a_footer_or_heading_is_not_offered(footer):
    options = reason_options(f"{HEAD}The claim is rejected because the surgery was cosmetic.\n\n{footer}\n")
    assert options == ["The claim is rejected because the surgery was cosmetic."]


def test_a_reason_in_capitals_is_still_offered():
    assert reason_options(f"{HEAD}CLAIM REJECTED BECAUSE THE BILLS WERE NOT SUBMITTED.\n")


def test_hindi_and_marathi_are_not_mistaken_for_capitals():
    """These scripts have no capital letters, so one "NEFT" made the whole sentence look like a heading."""
    line = "रुग्णालयाने कळवलेले NEFT तपशील आमच्या नोंदींशी जुळत नाहीत."
    assert line in reason_options(f"{HEAD}{line}\n")
