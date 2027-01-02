"""
Kadi entity resolution: may two alike names be joined without asking? (K7, ADR-086)

The score in ``resolver`` says how alike two names look. That is not enough to join them: a long name that differs in
one short word ("with" / "without", "male" / "female") and two words one letter apart (dysphagia / dysphasia) score
as high as a typing error. So every identifying word needs its partner on the other side, and so do the numbers.
What is left without one is a doubt, and a doubt is asked.

A word counts as the other word in another spelling when

- both are the same after folding what sounds alike ("Crosin" / "Crocin", "haemo-" / "hemo-"), or
- they begin alike, have the same consonants in the same order, and differ in few letters ("Clopidogral").

One consonant more, less or different may be a typing error or another word (colostomy / colotomy), and nothing in the
two names tells which.
"""

import re
from functools import lru_cache
from typing import FrozenSet, List, Sequence, Set, Tuple

from kadi.resolution.phonetic import normalized_stopwords, phonetic_normalize, phonetic_similarity
from kadi.resolution.similarity import (
    FUZZY_TOKEN_MIN_LENGTH,
    FUZZY_TOKEN_MIN_RATIO,
    core_tokens,
    extract_quantities,
    levenshtein_ratio,
    normalize_surface,
    tokenize,
)
from kadi.resolution.transliteration import detect_script, romanize_devanagari

# Different words that only a vowel keeps apart. All but perineal/peroneal were found by comparing the words of the
# CGHS, NPPA and Maharashtra lists with each other.
_ONE_VOWEL_APART: FrozenSet[FrozenSet[str]] = frozenset(
    frozenset(pair)
    for pair in (
        ("banding", "binding"), ("benzoyl", "benzyl"), ("branchial", "bronchial"), ("genioplasty", "gonioplasty"),
        ("glycerol", "glyceryl"), ("nephritic", "nephrotic"), ("perineal", "peroneal"), ("section", "suction"),
        ("sinography", "sonography"), ("strapping", "stripping"), ("vasicostomy", "vesicostomy"),
    )
)
# Two accepted names of one thing, too far apart for the rules above.
_TWO_NAMES_OF_ONE: FrozenSet[FrozenSet[str]] = frozenset({frozenset({"appendectomy", "appendicectomy"})})

_FACILITY_KINDS = {
    "hospital": "hospital", "hospitals": "hospital", "clinic": "clinic", "clinics": "clinic", "nursing": "nursing home",
    "institute": "institute", "हॉस्पिटल": "hospital", "हास्पिटल": "hospital", "अस्पताल": "hospital",
    "रुग्णालय": "hospital", "इस्पितळ": "hospital", "क्लिनिक": "clinic", "दवाखाना": "clinic",
}
# The digits of "D3" or "B12" belong to the name; they are not an amount.
_NAME_WITH_DIGITS = re.compile(r"(?<![^\W_])[a-z]{1,2}\d+(?![\d.])")


def _folded(word: str) -> str:
    return word.replace("ae", "e").replace("oe", "e")


@lru_cache(maxsize=4096)
def _sound(word: str) -> str:
    return phonetic_normalize(word)


@lru_cache(maxsize=4096)
def _consonants(word: str) -> str:
    """Also "h": it is all that keeps "arthritis" from "arteritis"."""
    return re.sub("[aeiouy]", "", re.sub(r"(.)\1+", r"\1", word))


def _two_letters_swapped(a: str, b: str) -> bool:
    at = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), 0)
    return a != b and a[:at] + a[at : at + 2][::-1] + a[at + 2 :] == b


def same_word(a: str, b: str) -> bool:
    """Is one the other in another spelling? Latin letters, lower case."""
    if a == b:
        return True
    pair = frozenset((a, b))
    if pair in _ONE_VOWEL_APART:
        return False
    if pair in _TWO_NAMES_OF_ONE:
        return True
    a, b = _folded(a), _folded(b)
    sound_a, sound_b = _sound(a), _sound(b)
    if sound_a == sound_b:
        return True
    return (
        min(len(a), len(b)) >= FUZZY_TOKEN_MIN_LENGTH
        and sound_a[:1] == sound_b[:1]
        and _consonants(a) == _consonants(b)
        and (levenshtein_ratio(a, b) >= FUZZY_TOKEN_MIN_RATIO or _two_letters_swapped(a, b))
    )


def _without_partner(a: Sequence[str], b: Sequence[str]) -> Tuple[List[str], List[str]]:
    left, right = [], list(b)
    for word in a:
        partner = next((other for other in right if same_word(word, other)), None)
        if partner is None:
            left.append(word)
        else:
            right.remove(partner)
    if left and right and same_word("".join(left), "".join(right)):  # "multi speciality" / "multispeciality"
        return [], []
    return left, right


def _amounts(text: str) -> List[float]:
    return sorted(extract_quantities(tokenize(_NAME_WITH_DIGITS.sub(" ", text.casefold()))))


def _numbers_differ(a: str, b: str) -> bool:
    in_names_a, in_names_b = (sorted(_NAME_WITH_DIGITS.findall(t.casefold())) for t in (a, b))
    if in_names_a and in_names_b and in_names_a != in_names_b:  # given on "D1 D8" / on "D1"
        return True
    amounts_a, amounts_b = _amounts(a), _amounts(b)
    if not amounts_a or not amounts_b:
        return False  # "Paracetamol" / "Paracetamol 650 mg": not stated is not different
    return amounts_a != amounts_b or sorted(re.findall("[<>≤≥]", a)) != sorted(re.findall("[<>≤≥]", b))


def _facility_kinds(text: str) -> Set[str]:
    return {_FACILITY_KINDS[t] for t in tokenize(text) if t in _FACILITY_KINDS}


def doubts(a: str, b: str, entity_type: str, stopwords: FrozenSet[str]) -> List[str]:
    """Why these two names may not be joined without asking. Empty when nothing speaks against it."""
    if normalize_surface(a) == normalize_surface(b) and not _numbers_differ(a, b):
        return []
    found = []
    roman_a, roman_b = romanize_devanagari(a), romanize_devanagari(b)
    cross_script = detect_script(a) != detect_script(b)
    if cross_script and entity_type != "hospital":
        # Written by ear: the vowels prove nothing, the consonants must all be there.
        words_differ = not phonetic_similarity(a, b, stopwords, fuzzy_stopwords=True).keys_equal
    else:
        if cross_script:  # Patil and Patel are two families, so the vowels of a hospital's name count
            stops = normalized_stopwords(stopwords)
            words_a, words_b = (core_tokens(tokenize(phonetic_normalize(t)), stops, True) for t in (a, b))
        else:
            words_a, words_b = (
                [romanize_devanagari(w) for w in core_tokens(tokenize(t), stopwords)] for t in (a, b)
            )
        left, right = _without_partner(words_a, words_b)
        words_differ = bool(left or right) or not words_a
    if words_differ:
        found.append("word_without_partner")
    if _numbers_differ(roman_a, roman_b):
        found.append("numbers_differ")
    if entity_type == "hospital":
        kinds_a, kinds_b = _facility_kinds(a), _facility_kinds(b)
        if kinds_a and kinds_b and not kinds_a & kinds_b:
            found.append("facility_kind_differs")
    return found
