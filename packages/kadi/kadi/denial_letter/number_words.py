"""
Hindi and Marathi number words for amounts a letter writes out in words ("एक लाख बीस हज़ार रुपये").

Deliberately strict: every word must be in the table, in a shape the grammar allows, or the whole amount is refused.
A misspelt word never becomes a smaller number. The tables are listed by value (index == number), so a word cannot
be filed under the wrong value by miscounting.
"""

import re
from bisect import bisect_left
import unicodedata
from typing import Dict, List, Optional, Tuple

# Index == value, 0 to 99. Variants of one number are separated by "/".
_HINDI = (
    "शून्य/सिफर एक दो तीन चार पाँच/पांच छह/छः सात आठ नौ दस "
    "ग्यारह बारह तेरह चौदह पंद्रह/पन्द्रह सोलह सत्रह अठारह उन्नीस बीस "
    "इक्कीस बाईस/बाइस तेईस/तेइस चौबीस पच्चीस छब्बीस सत्ताईस/सत्ताइस अट्ठाईस/अठाईस/अट्ठाइस उनतीस तीस "
    "इकतीस बत्तीस तैंतीस/तेंतीस चौंतीस/चौतीस पैंतीस छत्तीस सैंतीस/सेंतीस अड़तीस/अठतीस उनतालीस/उन्तालीस चालीस "
    "इकतालीस बयालीस तैंतालीस/तेंतालीस चवालीस/चौवालीस पैंतालीस छियालीस सैंतालीस अड़तालीस/अठतालीस उनचास/उन्चास पचास "
    "इक्यावन बावन तिरपन/तिरेपन चौवन पचपन छप्पन सत्तावन अट्ठावन/अठावन उनसठ साठ "
    "इकसठ बासठ तिरसठ/तिरेसठ चौंसठ/चौसठ पैंसठ छियासठ सड़सठ/सरसठ अड़सठ उनहत्तर/उन्हत्तर सत्तर "
    "इकहत्तर बहत्तर तिहत्तर/तिहतर चौहत्तर पचहत्तर छिहत्तर सतहत्तर/सत्तहत्तर अठहत्तर उन्यासी/उनासी अस्सी "
    "इक्यासी बयासी तिरासी चौरासी पचासी छियासी सत्तासी अट्ठासी/अठासी नवासी नब्बे "
    "इक्यानवे बानवे/बानबे तिरानवे/तिरानबे चौरानवे/चौरानबे पचानवे/पचानबे छियानवे/छियानबे सत्तानवे/सत्तानबे अट्ठानवे/अठानवे निन्यानवे/निन्यानबे"
).split()

_MARATHI = (
    "शून्य एक दोन तीन चार पाच सहा सात आठ नऊ दहा "
    "अकरा बारा तेरा चौदा पंधरा सोळा सतरा अठरा एकोणीस/एकोनीस वीस "
    "एकवीस बावीस तेवीस चोवीस पंचवीस सव्वीस सत्तावीस अठ्ठावीस/अठावीस एकोणतीस/एकोनतीस तीस "
    "एकतीस बत्तीस तेहतीस/तेहेतीस चौतीस पस्तीस छत्तीस सदतीस अडतीस एकोणचाळीस/एकोनचाळीस चाळीस "
    "एक्केचाळीस/एकेचाळीस बेचाळीस त्रेचाळीस चव्वेचाळीस पंचेचाळीस सेहेचाळीस/सेहचाळीस सत्तेचाळीस अठ्ठेचाळीस/अठ्ठेचाळीस एकोणपन्नास/एकोनपन्नास पन्नास "
    "एक्कावन्न/एकावन्न बावन्न त्रेपन्न चौपन्न पंचावन्न छप्पन्न/छपन्न सत्तावन्न अठ्ठावन्न/अठावन्न एकोणसाठ/एकोनसाठ साठ "
    "एकसष्ट बासष्ट त्रेसष्ट चौसष्ट पासष्ट सहासष्ट सदुसष्ट अडुसष्ट एकोणसत्तर/एकोनसत्तर सत्तर "
    "एक्काहत्तर/एकाहत्तर बाहत्तर त्र्याहत्तर चौर्याहत्तर पंच्याहत्तर शहात्तर/शाहत्तर सत्त्याहत्तर अठ्ठ्याहत्तर एकोणऐंशी/एकोनऐंशी ऐंशी "
    "एक्क्याऐंशी/एक्याऐंशी ब्याऐंशी त्र्याऐंशी चौऱ्याऐंशी पंच्याऐंशी शहाऐंशी सत्त्याऐंशी अठ्ठ्याऐंशी एकोणनव्वद/एकोनव्वद नव्वद "
    "एक्क्याण्णव/एक्याण्णव ब्याण्णव त्र्याण्णव चौऱ्याण्णव पंच्याण्णव शहाण्णव सत्त्याण्णव अठ्ठ्याण्णव नव्व्याण्णव/नव्याण्णव"
).split()

_HUNDRED = {"सौ", "शे", "शंभर"}
_SCALES = {"हजार": 1_000, "लाख": 100_000, "करोड़": 10_000_000, "करोड": 10_000_000, "कोटी": 10_000_000}
_TRAILING = {"मात्र", "फक्त", "केवल", "सिर्फ"}


def _norm(word: str) -> str:
    """Spelling-insensitive form: no nukta, no chandrabindu, no zero-width marks."""
    word = unicodedata.normalize("NFD", word)
    word = word.replace("़", "").replace("‍", "").replace("‌", "")
    return word.replace("ँ", "ं")


def _build() -> Dict[str, int]:
    table: Dict[str, int] = {}
    for words in (_HINDI, _MARATHI):
        assert len(words) == 100, len(words)
        for value, entry in enumerate(words):
            for variant in entry.split("/"):
                key = _norm(variant)
                if table.setdefault(key, value) != value:
                    raise ValueError(f"number word {variant!r} is listed under two values")
    return table


_UNITS: Dict[str, int] = _build()
_HUNDRED_N = {_norm(w) for w in _HUNDRED}
_SCALES_N = {_norm(k): v for k, v in _SCALES.items()}
_TRAILING_N = {_norm(w) for w in _TRAILING}


def _word_value(token: str) -> Optional[int]:
    """A count (1 to 99) or a Marathi compound hundred such as "पाचशे" (500); None for anything else."""
    token = _norm(token)
    if token in _UNITS and token != _norm("शून्य"):
        return _UNITS[token]
    suffix = _norm("शे")
    if token.endswith(suffix) and token[: -len(suffix)] in _UNITS:
        count = _UNITS[token[: -len(suffix)]]
        if 1 <= count <= 9:
            return count * 100
    return None


def is_number_word(token: str) -> bool:
    n = _norm(token)
    return n in _HUNDRED_N or n in _SCALES_N or _word_value(token) is not None


def parse_indic_amount_words(tokens: List[str]) -> Optional[int]:
    """["एक", "लाख", "बीस", "हज़ार"] -> 120000. None unless every token is a number word in a valid order."""
    if not tokens or _word_value(tokens[0]) is None:
        return None  # a scale or a hundred with no count in front of it is not read
    total = current = 0
    last_scale = None
    for tok in tokens:
        n = _norm(tok)
        value = _word_value(tok)
        if value is not None:
            if current and value < 100 and current % 100:
                return None  # two counts in a row ("पाँच सात")
            current += value
        elif n in _HUNDRED_N:
            if current == 0 or current >= 100 or n == _norm("शे"):
                return None
            current *= 100
        elif n in _SCALES_N:
            scale = _SCALES_N[n]
            if current == 0 or (last_scale is not None and scale >= last_scale):
                return None
            total += current * scale
            current = 0
            last_scale = scale
        else:
            return None
    return total + current


def words_after_rupees(text: str) -> List[Tuple[int, int, int]]:
    """(start, end, value) for each "रुपये <number words> फक्त". Without "only" at the end nothing says where the words stop."""
    found: List[Tuple[int, int, int]] = []
    for m in _RUPEES.finditer(text):
        tokens: List[str] = []
        pos = m.end()
        while len(tokens) <= 12 and (t := _NEXT_TOKEN.match(text, pos)) and is_number_word(t.group(1)):
            tokens.append(t.group(1))
            pos = t.end()
        value = parse_indic_amount_words(tokens) if tokens else None
        only = _NEXT_TOKEN.match(text, pos)
        if value is not None and only and _norm(only.group(1)) in _TRAILING_N:
            found.append((m.start(), only.end(), value))
    return found


_NEXT_TOKEN = re.compile(r"[ \t]+([ऀ-ॿ]+)")
_RUPEES = re.compile(r"(?<![ऀ-ॿ])रु(?:पये|पए|पया)(?![ऀ-ॿ])")
_TOKEN = re.compile(r"[ऀ-ॿ]+")


def words_before_rupees(text: str) -> List[Tuple[int, int, int]]:
    """(start, end, value) for each "<number words> रुपये [मात्र|फक्त]" on one line. The span includes the rupee word."""
    found: List[Tuple[int, int, int]] = []
    tokens = [(t.start(), t.end(), t.group(0)) for t in _TOKEN.finditer(text)]
    starts = [t[0] for t in tokens]
    for m in _RUPEES.finditer(text):
        line_start = text.rfind("\n", 0, m.start()) + 1
        taken: List[Tuple[int, int, str]] = []
        for i in range(bisect_left(starts, m.start()) - 1, -1, -1):
            if starts[i] < line_start or not is_number_word(tokens[i][2]):
                break
            taken.append(tokens[i])
        taken.reverse()
        if not taken or text[taken[-1][1] : m.start()].strip(" \t"):
            continue
        # tokens must be separated by spaces only
        ok = all(not text[a[1] : b[0]].strip(" \t") for a, b in zip(taken, taken[1:]))
        if not ok:
            continue
        value = parse_indic_amount_words([t[2] for t in taken])
        if value is None:
            continue
        end = m.end()
        tail = _NEXT_TOKEN.match(text, end)
        if tail and _norm(tail.group(1)) in _TRAILING_N:
            end = tail.end()
        found.append((taken[0][0], end, value))
    return found
