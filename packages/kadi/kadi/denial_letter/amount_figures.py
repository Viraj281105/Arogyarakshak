"""
Sums of money as they are written: "Rs. 1,20,OOO", "₹6.75 lakh", "81,500 रुपये", "Rupees Five Thousand only", "Nil".

This module says what a figure is worth and where it stands. Which amount it is (claimed, paid, refused) is decided in
``amounts`` and ``amount_rows``.
"""

import re
from typing import List, Optional, Tuple

from kadi.denial_letter.amount_units import UNIT_AHEAD, apply_unit
from kadi.denial_letter.letter_date import _D, repair_digits
from kadi.denial_letter.number_words import words_after_rupees, words_before_rupees

# A photographed "95,000" often comes back as "95 , 000". A group after a spaced comma is joined only when it
# is a full group of three digits, or a two-digit Indian group followed by another spaced comma group, so the
# list "Rs 5, 25 and 30" is not read as 525.
_SPACED_GROUP = (
    rf"[ \t]*,[ \t]*{_D}{{3}}(?!{_D})"
    rf"|[ \t]*,[ \t]*{_D}{{2}}(?=[ \t]*,[ \t]*{_D}{{2,3}}(?!{_D}))"
    rf"|[ \t]+[0-9]{{3}}(?!{_D})"  # the comma lost altogether: "95 000" (real digits only)
    rf"|[ \t]+\.[ \t]+{_D}{{3}}(?!{_D})"  # a comma read as a dot, spaced on both sides: "95 . 000"
)
# What is left after a number that stopped at a comma: a group of three characters with a digit in it
# ("32,BO0" for "32,800"). The number was cut short, so it is not read at all.
_CUT_SHORT = re.compile(r"[ \t]*,[ \t]*(?=[A-Za-z0-9]*[0-9])[A-Za-z0-9]{3}(?![A-Za-z0-9])")
_NUM = rf"({_D}+(?:,{_D}+|{_SPACED_GROUP})*(?:\.[0-9]+)?)(?:(?![A-Za-z0-9])(?!\.[0-9])|{UNIT_AHEAD})"
_CURRENCY = r"(?:(?<![A-Za-z])(?:Rs|INR)(?:[ \t]?\.)?|₹|रु(?:पये|पए)|रु(?:[ \t]?\.)?|रू(?:[ \t]?\.)?|(?<![\u0900-\u097F])र[ेै]?(?![\u0900-\u097F]))[ \t]*"
_AMOUNT_RE = re.compile(_CURRENCY + _NUM)
# The rupee sign is often lost or misread. A number straight after an amount label is still an amount when it is
# of a real size (a comma or space group, or four digits or more); "Claim 12345" and "3 items" are not.
_AMOUNT_LABEL_THEN_NUMBER = re.compile(
    rf"(?:amount(?:[ \t]+[A-Za-z]+)?|राशि|रक्कम)[ \t:：\-–ः]*{_NUM}", re.IGNORECASE
)
_NIL_RE = re.compile(r"(?<![A-Za-z])(?:Nil|NIL|nil)(?![A-Za-z])|शून्य|निरंक")
_WORDS_RE = re.compile(r"(?<![A-Za-z])Rupees[ \t]*\n?[ \t]*((?:[A-Za-z]+[ \t\-]+){0,12}[A-Za-z]+)", re.IGNORECASE)

_UNITS = {
    "zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8,
    "nine": 9, "ten": 10, "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14, "fifteen": 15,
    "sixteen": 16, "seventeen": 17, "eighteen": 18, "nineteen": 19,
}
_TENS = {"twenty": 20, "thirty": 30, "forty": 40, "fifty": 50, "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90}
_SCALES = {"thousand": 1_000, "lakh": 100_000, "lakhs": 100_000, "lac": 100_000, "lacs": 100_000,
           "crore": 10_000_000, "crores": 10_000_000}


def parse_english_amount_words(words: str) -> Optional[Tuple[int, int]]:
    """"Seventy-Two Thousand Five Hundred only" -> (72500, number of leading words used). None if not a number."""
    tokens = [t for t in re.split(r"[\s\-]+", words.lower()) if t]
    total = current = used = 0
    seen_number = False
    for i, tok in enumerate(tokens):
        if tok == "and":
            continue
        if tok in _UNITS:
            current += _UNITS[tok]
        elif tok in _TENS:
            current += _TENS[tok]
        elif tok == "hundred":
            current = max(current, 1) * 100
        elif tok in _SCALES:
            total += max(current, 1) * _SCALES[tok]
            current = 0
        else:
            break
        seen_number = True
        used = i + 1
    if not seen_number:
        return None
    return total + current, used


def canonical_amount(token: str) -> Optional[str]:
    """"1,20,OOO" -> "120000"; "48,300.00" -> "48300.00". Digits as written; commas removed."""
    token = re.sub(r"[ \t]+\.[ \t]+(?=[0-9OolI]{3}(?![0-9OolI]))", "", token)  # "95 . 000": a comma read as a dot
    repaired = repair_digits(token)
    if repaired is None:
        return None
    plain = re.sub(r"[\s,]", "", repaired)
    if not re.fullmatch(r"[0-9]+(?:\.[0-9]+)?", plain):
        return None
    whole, _, frac = plain.partition(".")
    whole = whole.lstrip("0") or "0"
    return f"{whole}.{frac}" if frac else whole

# "81,500 रुपये", "81,500 रुपयांची": the rupee word after the figure. The case ending is left: it says which amount this is.
_RUPEE_WORD = re.compile(r"(?:रुप(?:ये|ए|या(?:ं|ँ)?)(?=(?:चा|ची|चे|च्या)?(?![\u0900-\u097F]))|rupees(?![a-z]))", re.IGNORECASE)
_RUPEES_AFTER = re.compile(r"[ \t]*" + _RUPEE_WORD.pattern, re.IGNORECASE)
_BARE = re.compile(rf"(?<![A-Za-z0-9.,/\-]){_NUM}")


def read_figure(text: str, figure: str, end: int) -> Optional[Tuple[str, int]]:
    """(value, end) of a figure that ends at ``end``, with its unit. None when it cannot be read for certain."""
    value = canonical_amount(figure)
    if value is None or _CUT_SHORT.match(text, end):
        return None
    scaled = apply_unit(text, end, value, figure)
    return (scaled[0], scaled[1]) if scaled else None


def mentions(text: str) -> List[Tuple[int, int, str]]:
    """(start, end, value) of every sum of money, in order. A bare number counts only after a word such as "amount"."""
    found: List[Tuple[int, int, str]] = []

    def free(start: int) -> bool:
        return not any(a <= start < b for a, b, _ in found)

    for m in _AMOUNT_RE.finditer(text):
        got = read_figure(text, m.group(1), m.end())
        if got:
            found.append((m.start(), got[1], got[0]))
    with_currency = len(found)
    for m in _AMOUNT_LABEL_THEN_NUMBER.finditer(text):
        value = canonical_amount(m.group(1))
        got = apply_unit(text, m.end(1), value, m.group(1)) if value is not None else None
        if got is None:
            continue
        sized = len(got[0].split(".")[0]) >= 4 or re.search(r"[, \t]", m.group(1))
        if sized and not any(a <= m.start(1) < b for a, b, _ in found[:with_currency]):
            found.append((m.start(1), got[1], got[0]))
    if _RUPEE_WORD.search(text):  # without the leading spaces, which are slow to search for in a long run of them
        for m in _BARE.finditer(text):
            got = read_figure(text, m.group(1), m.end())
            rupees = _RUPEES_AFTER.match(text, got[1]) if got else None
            if rupees and free(m.start(1)):
                found.append((m.start(1), rupees.end(), got[0]))
    for m in _NIL_RE.finditer(text):
        found.append((m.start(), m.end(), "0"))
    for m in _WORDS_RE.finditer(text):
        parsed = parse_english_amount_words(m.group(1))
        if parsed is None:
            continue
        value, used = parsed
        end = m.start(1) + len(re.match(rf"(?:[A-Za-z]+[ \t\-]+){{0,{used - 1}}}[A-Za-z]+", m.group(1)).group(0))
        tail = re.match(r"[ \t]+only", text[end:], re.IGNORECASE)
        found.append((m.start(), end + (tail.end() if tail else 0), str(value)))
    for start, end, value in words_before_rupees(text) + words_after_rupees(text):
        if free(start):
            found.append((start, end, str(value)))
    found.sort()
    return found
