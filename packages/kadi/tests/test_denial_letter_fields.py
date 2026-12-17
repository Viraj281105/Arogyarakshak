"""Task 2.1 (ADR-038): rules for policy and claim number, letter date and the three amounts."""

import json
from pathlib import Path

from kadi.denial_letter import FactState, quote_appears_in
from kadi.denial_letter.fields import (
    canonical_amount,
    normalise_digits,
    parse_english_amount_words,
    read_fields,
)

DEV = Path(__file__).resolve().parents[3] / "data" / "evaluation" / "denial_letters_dev_synthetic.jsonl"
FIELDS = ["policy_number", "claim_number", "letter_date", "claimed_amount", "paid_amount", "denied_amount"]

EN = """EXAMPLE INSURANCE LTD
Date: 12 November 2026
Policy No.: EAC/IND/2025/66120
Claim No.: EAC/W/26/003388

We refer to your claim for Rs. 1,25,000/-.
Amount paid: Rs. 25,000
Amount denied: Rs. 1,00,000
"""


def test_english_letter_all_six_facts_with_quotes():
    f = read_fields(EN)
    assert f.policy_number.value == "EAC/IND/2025/66120"
    assert f.claim_number.value == "EAC/W/26/003388"
    assert f.letter_date.value == "2026-11-12"
    assert (f.claimed_amount.value, f.paid_amount.value, f.denied_amount.value) == ("125000", "25000", "100000")
    for name in FIELDS:
        fact = getattr(f, name)
        assert fact.state is FactState.FOUND and quote_appears_in(fact.quote, EN), name


def test_devanagari_digits_and_indian_grouping():
    text = "दिनांक: ०५ दिसंबर २०२६\nपॉलिसी क्रमांक: एसबीएच/२०२५/३३०१८\nदावा क्रमांक: एसबीएच-सी-२०२६-८८१\nअस्वीकृत राशि: रु. १,२५,०००/-\n"
    f = read_fields(text)
    assert f.letter_date.value == "2026-12-05"
    assert f.policy_number.value == "एसबीएच/२०२५/३३०१८"  # identifiers are kept as written
    assert f.claim_number.value == "एसबीएच-सी-२०२६-८८१"
    assert f.denied_amount.value == "125000"
    assert quote_appears_in(f.denied_amount.quote, text)


def test_a_claim_number_that_starts_with_the_word_claim_is_not_split():
    f = read_fields("दावा संख्या: दावा-2026-005120\n")
    assert f.claim_number.value == "दावा-2026-005120"


def test_ocr_confusions_are_repaired_only_inside_numbers():
    text = "Date : l0 December 2O26\nPolicy N0. ICI-HLT-2025-30981\nCiaim No: ICL/26/00714\nDenied : Rs. 1,20,OOO\n"
    f = read_fields(text)
    assert f.letter_date.value == "2026-12-10"
    assert f.policy_number.value == "ICI-HLT-2025-30981"
    assert f.claim_number.value == "ICL/26/00714"
    assert f.denied_amount.value == "120000"
    assert canonical_amount("OOO") is None  # no real digit: refused, not guessed


def test_two_different_claimed_amounts_are_unclear_not_a_guess():
    text = "You sent a bill for Rs. 95,000 and later a revised bill for Rs. 1,02,000.\n"
    fact = read_fields(text).claimed_amount
    assert fact.state is FactState.UNCLEAR and fact.candidates == ["95000", "102000"]


def test_the_same_value_twice_is_found_once():
    text = "Your claim of Rs. 40,000 was reviewed. Amount claimed: Rs. 40,000\n"
    assert read_fields(text).claimed_amount.state is FactState.FOUND


def test_nothing_is_derived_or_guessed():
    f = read_fields("Your claim of Rs. 1,00,000 is not admissible. Amount paid: Rs. 0\n")
    assert f.denied_amount.state is FactState.NOT_FOUND  # not "claimed minus paid"
    assert f.claim_number.state is FactState.NOT_FOUND
    assert f.letter_date.state is FactState.NOT_FOUND


def test_amounts_in_context_without_a_role_are_ignored():
    f = read_fields("Your policy limits room rent to Rs. 3,000 per day.\n")
    assert all(getattr(f, n).state is FactState.NOT_FOUND for n in ("claimed_amount", "paid_amount", "denied_amount"))


def test_dates_in_the_body_are_not_the_letter_date():
    f = read_fields("Dear Sir,\nYou were admitted on 14 November 2026 and discharged on 20 November 2026.\n")
    assert f.letter_date.state is FactState.NOT_FOUND


def test_standalone_numeric_date_near_the_top_and_calendar_validity():
    assert read_fields("ACME\n\n19/11/2026\n\nDear Sir\n").letter_date.value == "2026-11-19"
    assert read_fields("Date: 31/02/2026\n").letter_date.state is FactState.NOT_FOUND


def test_nil_means_zero_only_after_a_paid_label():
    assert read_fields("Amount paid: Nil.\n").paid_amount.value == "0"
    assert read_fields("Nil.\n").paid_amount.state is FactState.NOT_FOUND


def test_amount_in_english_words():
    assert parse_english_amount_words("Seventy-Two Thousand Five Hundred only") == (72500, 5)
    assert parse_english_amount_words("One Lakh and Five Thousand") == (105000, 5)
    assert parse_english_amount_words("only") is None
    f = read_fields("This is about your claim for Rupees Seventy-Two Thousand Five Hundred only towards treatment.\n")
    assert f.claimed_amount.value == "72500"


def test_amounts_written_in_hindi_words_are_read_when_every_word_is_known():
    f = read_fields("आपके द्वारा प्रस्तुत एक लाख पच्चीस हजार रुपये मात्र के दावे पर विचार किया गया।\n")
    assert (f.claimed_amount.state, f.claimed_amount.value) == (FactState.FOUND, "125000")


def test_amounts_in_hindi_words_with_an_unknown_word_are_not_found():
    f = read_fields("आपके द्वारा प्रस्तुत एक लाख पच्चीसा हजार रुपये मात्र के दावे पर विचार किया गया।\n")
    assert f.claimed_amount.state is FactState.NOT_FOUND


def test_digit_mapping_keeps_offsets():
    text = "रु. १,२५,०००"
    assert len(normalise_digits(text)) == len(text)


def test_dev_split_has_no_wrong_value_and_most_are_read():
    """Dev split only (the held-out letters are scored once, not here)."""
    rows = [json.loads(line) for line in DEV.read_text(encoding="utf-8").splitlines()]
    correct = wrong = total = 0
    for row in rows:
        got = read_fields(row["text"])
        for name in FIELDS:
            label, fact = row["labels"][name], getattr(got, name)
            total += 1
            if label["state"] == "found":
                ok = fact.state is FactState.FOUND and fact.value == label["value"]
                bad = fact.state is FactState.FOUND and not ok
            elif label["state"] == "unclear":
                ok = fact.state is FactState.UNCLEAR and sorted(fact.candidates) == sorted(label["candidates"])
                bad = fact.state is FactState.FOUND
            else:
                ok = bad_ = fact.state is FactState.NOT_FOUND
                bad = not bad_
            correct += ok
            wrong += bad
            if fact.state is FactState.FOUND:
                assert quote_appears_in(fact.quote, row["text"]), (row["id"], name)
    assert wrong == 0
    assert correct / total >= 0.95
