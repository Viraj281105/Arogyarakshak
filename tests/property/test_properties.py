"""Property-based tests (Hypothesis): invariants that must hold for *any* input, not just the
hand-picked examples in the unit tests. Failing inputs are shrunk to a minimal case.
"""

import math

import pytest
from hypothesis import HealthCheck, assume, given, settings, strategies as st

from dawacheck.checker import benchmark_medicine
from dawacheck.metaphone import double_metaphone, phonetic_codes_match
from kadi.line_items import MAX_LINE_ITEMS, normalise_amount, parse_line_items
from kadi.privacy.redaction import contains_direct_identifier, redact_pii

SETTINGS = settings(max_examples=300, deadline=None, suppress_health_check=[HealthCheck.too_slow])
# Mixed Latin/Devanagari text with digits and the punctuation bills use.
text = st.text(alphabet=st.characters(blacklist_categories=("Cs",), max_codepoint=0x097F), max_size=400)
billish = st.lists(
    st.tuples(st.text(alphabet="abcdefghijklmnopqrstuvwxyz ABC-/()0123456789", min_size=0, max_size=40),
              st.integers(min_value=0, max_value=10_000_000)),
    max_size=30,
).map(lambda rows: "\n".join(f"{n}  {a:,}.00" for n, a in rows))


# ---------------------------------------------------------------- redaction
@SETTINGS
@given(text)
def test_redaction_never_raises_and_returns_text(s):
    assert isinstance(redact_pii(s), str)


@SETTINGS
@given(text)
def test_redaction_is_idempotent(s):
    once = redact_pii(s)
    assert redact_pii(once) == once


@SETTINGS
@given(st.text(alphabet="abcdefghijklmnopqrstuvwxyz ,.", max_size=200))
def test_redaction_leaves_plain_prose_alone(s):
    assert redact_pii(s) == s


@SETTINGS
@given(st.from_regex(r"[2-9][0-9]{3} [0-9]{4} [0-9]{4}", fullmatch=True), st.sampled_from(["Patient was seen. ", "", "Bill total 2,500. "]))
def test_a_twelve_digit_identity_number_never_survives(aadhaar, prefix):
    assert aadhaar not in redact_pii(f"{prefix}{aadhaar} end")


@SETTINGS
@given(st.from_regex(r"[6-9][0-9]{9}", fullmatch=True))
def test_a_mobile_number_never_survives(number):
    assert number not in redact_pii(f"call {number} now")


@SETTINGS
@given(text)
def test_redacted_text_carries_no_direct_identifier(s):
    assert not contains_direct_identifier(redact_pii(s))


# --------------------------------------------------------------- line items
@SETTINGS
@given(text)
def test_line_item_parser_never_raises(s):
    assert isinstance(parse_line_items(s), list)


@SETTINGS
@given(billish)
def test_parsed_items_are_well_formed_and_bounded(s):
    items = parse_line_items(s)
    assert len(items) <= MAX_LINE_ITEMS
    for it in items:
        assert isinstance(it["item"], str) and it["item"].strip()
        assert math.isfinite(float(it["charged"])) and float(it["charged"]) >= 0


@SETTINGS
@given(billish, st.integers(min_value=0, max_value=10))
def test_item_cap_is_respected(s, cap):
    assert len(parse_line_items(s, max_items=cap)) <= cap


@SETTINGS
@given(st.integers(min_value=0, max_value=10**9), st.integers(min_value=0, max_value=99))
def test_amount_normalisation_round_trips_indian_grouping(rupees, paise):
    shown = f"{rupees:,}.{paise:02d}"
    assert normalise_amount(shown) == pytest.approx(rupees + paise / 100)


# ----------------------------------------------------------------- phonetics
@SETTINGS
@given(st.text(alphabet="abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ ", max_size=30))
def test_double_metaphone_returns_two_strings(w):
    a, b = double_metaphone(w)
    assert isinstance(a, str) and isinstance(b, str)


@SETTINGS
@given(st.text(alphabet="abcdefghijklmnopqrstuvwxyz", min_size=1, max_size=20))
def test_a_word_with_a_phonetic_code_matches_itself(w):
    # A word that encodes to nothing (e.g. a lone "h") is deliberately never a match: no code, no evidence.
    assume(any(double_metaphone(w)))
    assert phonetic_codes_match(w, w)


@SETTINGS
@given(st.text(alphabet="hw", min_size=1, max_size=6))
def test_a_word_with_no_phonetic_code_never_matches(w):
    assume(not any(double_metaphone(w)))
    assert not phonetic_codes_match(w, w)


@SETTINGS
@given(st.text(alphabet="abcdefghijklmnopqrstuvwxyz", min_size=1, max_size=15), st.text(alphabet="abcdefghijklmnopqrstuvwxyz", min_size=1, max_size=15))
def test_phonetic_match_is_symmetric(a, b):
    assert phonetic_codes_match(a, b) == phonetic_codes_match(b, a)


# ------------------------------------------------------------ price ceiling
@SETTINGS
@given(st.text(alphabet="abcdefghijklmnopqrstuvwxyzABC 0123456789", min_size=1, max_size=30), st.floats(min_value=0.01, max_value=100_000, allow_nan=False))
def test_price_check_never_raises_and_never_invents_a_verdict(name, mrp):
    result = benchmark_medicine(name, mrp, allow_api_default=False)
    assert result is None or hasattr(result, "comparison_status")
