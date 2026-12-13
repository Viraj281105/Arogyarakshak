"""
DawaCheck — shared NPPA reference data and brand/generic matching.

Single source of truth for the curated NPPA Schedule-I subset and the matching logic
used to resolve a free-text brand mention (as typed by a user or extracted by Kadi's
OCR/LLM pipeline) to a reference formulation. Previously this table and its matching
logic lived inline in `checker.py`; it moved here so the same lookup can be reused by
fuzzy matching (#72), dosage normalization (#73), and the Kadi case-integration
endpoint (#27) without duplicating the data.
"""

import re
from datetime import date
from typing import Dict, List, Optional, Tuple

from dawacheck.metaphone import phonetic_codes_match

REFERENCE_SOURCE = "NPPA ceiling prices effective 1 April 2026 (curated subset)"

# Values read on 2026-11-25 from NPPA's "Ceiling Prices" dashboard (nppa.gov.in, Compendium of
# Prices 2026). Ceilings are per unit and EXCLUDE taxes. NPPA revises them every 1 April.
_NOTIFICATION = {"so_number": "S.O. 1575(E)", "so_date": "2026-03-25", "effective_from": "2026-04-01"}
NEXT_REVISION = date(2027, 4, 1)

# The highest GST rate on these medicines since 22 September 2025 (5 percent; some are exempt).
# A price within the ceiling plus this tax is never called overcharging.
MEDICINE_GST_MAX = 0.05

# Where the 5 percent comes from, shown to the user next to every verdict. It is a TAX allowance,
# not an NPPA rule: NPPA ceilings exclude GST, so a retailer may add the tax. Sources: reports of
# the 56th GST Council meeting (3 September 2025; KPMG, Sovos, Business Today). Not yet checked
# against the CBIC notification text; one secondary source cites Notification 09/2025-CT(R)
# dated 17.09.2025 for the rate schedule. Re-check at the next NPPA revision.
MEDICINE_GST_BASIS = (
    "This is an allowance for GST, not an NPPA rule: NPPA ceilings exclude tax, and since 22 September 2025 "
    "most medicines carry GST of up to 5 percent (some are exempt). The rate comes from the 56th GST Council "
    "decision (3 September 2025) and has not been checked against the notification itself."
)

# A modified-release tablet is a different notified product from the plain tablet.
_MODIFIED_RELEASE = ("sr", "xr", "er", "mr", "xl", "cr", "modified", "sustained", "extended", "release")


def max_price_with_gst(ceiling: float) -> float:
    return round(ceiling * (1 + MEDICINE_GST_MAX), 2)


def reference_is_outdated(today: Optional[date] = None) -> bool:
    return (today or date.today()) >= NEXT_REVISION

# Ceiling prices are PER DOSAGE UNIT of `unit_form` (one tablet, one capsule, one vial) —
# DawaCheck.price_basis converts a billed strip/pack/line total to that unit or refuses
# to compare.
# Each entry is one reference formulation. `ingredient_base` is the bare active
# ingredient with no dosage/strength token, used for dosage normalization (#73) and as
# the phonetic-matching target (#72) so "Paracetamol 500mg" can be recognized as a
# dosage variant of the "paracetamol 650mg" reference entry rather than an unknown drug.
NPPA_REFERENCE_DATA: Dict[str, dict] = {
    "paracetamol 650mg": {
        "unit_form": "tablet",
        "ingredient_base": "paracetamol",
        "dosage_mg": 650.0,
        "active_ingredient": "Paracetamol 650mg",
        "ceiling_price": 2.05,
        **_NOTIFICATION,
        "generic_info": "A generic Paracetamol 650mg may be stocked at PMBJP Jan Aushadhi Kendras. Check the current price there.",
        "aliases": ["dolo 650", "dolo 650mg", "crocin 650", "crocin 650mg", "calpol 650", "pacimol 650"],
    },
    "paracetamol 500mg": {
        "unit_form": "tablet",
        "ingredient_base": "paracetamol",
        "dosage_mg": 500.0,
        "active_ingredient": "Paracetamol 500mg",
        "ceiling_price": 0.93,
        **_NOTIFICATION,
        "generic_info": "A generic Paracetamol 500mg may be stocked at PMBJP Jan Aushadhi Kendras. Check the current price there.",
        "aliases": ["dolo 500", "crocin 500", "calpol 500"],
    },
    "amoxicillin 500mg": {
        "unit_form": "capsule",
        "ingredient_base": "amoxicillin",
        "dosage_mg": 500.0,
        "active_ingredient": "Amoxicillin 500mg",
        "ceiling_price": 7.54,
        **_NOTIFICATION,
        "generic_info": "A generic Amoxicillin 500mg may be stocked at PMBJP Jan Aushadhi Kendras. Check the current price there.",
        "aliases": ["mox 500", "novamox 500", "amoxil 500"],
    },
    "amoxicillin 250mg": {
        "unit_form": "capsule",
        "ingredient_base": "amoxicillin",
        "dosage_mg": 250.0,
        "active_ingredient": "Amoxicillin 250mg",
        "ceiling_price": 2.50,
        **_NOTIFICATION,
        "generic_info": "A generic Amoxicillin 250mg may be stocked at PMBJP Jan Aushadhi Kendras. Check the current price there.",
        "aliases": ["mox 250", "novamox 250"],
    },
    "augmentin 625": {
        "unit_form": "tablet",
        "ingredient_base": "amoxicillin clavulanate",
        "dosage_mg": 625.0,
        "active_ingredient": "Amoxicillin (500mg) + Clavulanic Acid (125mg)",
        "ceiling_price": 18.74,
        **_NOTIFICATION,
        "generic_info": "A generic Amoxyclav 625mg may be stocked at PMBJP Jan Aushadhi Kendras. Check the current price there.",
        "aliases": ["augmentin 625 duo", "augmentin 625 duo tablet", "moxikind cv 625", "clavum 625"],
    },
    "metformin 500mg": {
        "unit_form": "tablet",
        "ingredient_base": "metformin",
        "dosage_mg": 500.0,
        "active_ingredient": "Metformin 500mg",
        "ceiling_price": 2.07,
        **_NOTIFICATION,
        "generic_info": "A generic Metformin 500mg may be stocked at PMBJP Jan Aushadhi Kendras. Check the current price there.",
        "aliases": ["glycomet 500", "glyciphage 500"],
        "excluded_words": _MODIFIED_RELEASE,
    },
    "metformin 1000mg": {
        "unit_form": "tablet",
        "ingredient_base": "metformin",
        "dosage_mg": 1000.0,
        "active_ingredient": "Metformin 1000mg",
        "ceiling_price": 3.57,
        **_NOTIFICATION,
        "generic_info": "A generic Metformin 1000mg may be stocked at PMBJP Jan Aushadhi Kendras. Check the current price there.",
        "aliases": ["glycomet 1000", "glyciphage 1000"],
        "excluded_words": _MODIFIED_RELEASE,
    },
    "meropenem 1g": {
        "unit_form": "injection",
        "ingredient_base": "meropenem",
        "dosage_mg": 1000.0,
        "active_ingredient": "Meropenem 1000mg Powder for Injection",
        "ceiling_price": 975.62,
        **_NOTIFICATION,
        "generic_info": "A generic Meropenem 1g Injection may be stocked at PMBJP Jan Aushadhi Kendras. Check the current price there.",
        "aliases": ["meropenem 1g injection", "meronem 1g", "meromac 1g"],
    },
    "meropenem 500mg": {
        "unit_form": "injection",
        "ingredient_base": "meropenem",
        "dosage_mg": 500.0,
        "active_ingredient": "Meropenem 500mg Powder for Injection",
        "ceiling_price": 740.37,
        **_NOTIFICATION,
        "generic_info": "A generic Meropenem 500mg Injection may be stocked at PMBJP Jan Aushadhi Kendras. Check the current price there.",
        "aliases": ["meronem 500", "meromac 500"],
    },
    "azithromycin 500mg": {
        "unit_form": "tablet",
        "ingredient_base": "azithromycin",
        "dosage_mg": 500.0,
        "active_ingredient": "Azithromycin 500mg",
        "ceiling_price": 24.14,
        **_NOTIFICATION,
        "generic_info": "A generic Azithromycin 500mg may be stocked at PMBJP Jan Aushadhi Kendras. Check the current price there.",
        "aliases": ["azithral 500", "aziwok 500", "zithrox 500"],
    },
    "azithromycin 250mg": {
        "unit_form": "tablet",
        "ingredient_base": "azithromycin",
        "dosage_mg": 250.0,
        "active_ingredient": "Azithromycin 250mg",
        "ceiling_price": 11.95,
        **_NOTIFICATION,
        "generic_info": "A generic Azithromycin 250mg may be stocked at PMBJP Jan Aushadhi Kendras. Check the current price there.",
        "aliases": ["azithral 250", "aziwok 250"],
    },
}

_DOSAGE_RE = re.compile(r"(\d+(?:\.\d+)?)\s*(mcg|mg|g)\b", re.IGNORECASE)
_UNIT_TO_MG = {"mcg": 0.001, "mg": 1.0, "g": 1000.0}


def extract_dosage_mg(text: str) -> Optional[float]:
    """Extracts the first mg/mcg/g strength mentioned in `text`, normalized to mg.

    Returns None when no strength token is present — callers must not assume a
    default strength, since guessing one could silently mis-price a different dose.
    """
    match = _DOSAGE_RE.search(text)
    if not match:
        return None
    value, unit = match.groups()
    return round(float(value) * _UNIT_TO_MG[unit.lower()], 4)


def extract_all_dosages_mg(text: str) -> List[float]:
    """Every mg/mcg/g strength in `text`, normalised to mg (a combination names several)."""
    return [round(float(v) * _UNIT_TO_MG[u.lower()], 4) for v, u in _DOSAGE_RE.findall(text)]


def strip_dosage_token(text: str) -> str:
    """Removes the first mg/mcg/g strength token, leaving the bare brand/ingredient text."""
    return _DOSAGE_RE.sub("", text).strip()


def find_exact_or_alias(query: str) -> Optional[Tuple[str, dict]]:
    """Exact-key, then substring, then alias matching (unchanged from the original
    single-file matcher). Returns (reference_key, entry) or None."""
    norm_query = query.lower().strip()

    if norm_query in NPPA_REFERENCE_DATA:
        return norm_query, NPPA_REFERENCE_DATA[norm_query]

    for primary_key, entry in NPPA_REFERENCE_DATA.items():
        if primary_key in norm_query or norm_query in primary_key:
            return primary_key, entry
        for alias in entry.get("aliases", []):
            if alias in norm_query or norm_query in alias:
                return primary_key, entry

    return None


def find_ingredient_family(ingredient_base: str) -> List[Tuple[str, dict]]:
    """All reference entries sharing the given bare ingredient name."""
    target = ingredient_base.lower().strip()
    return [
        (key, entry)
        for key, entry in NPPA_REFERENCE_DATA.items()
        if entry["ingredient_base"] == target
    ]


# Words that describe the pack or dosage form, not a drug: they never count as an extra
# ingredient and need no phonetic cover.
_NON_DRUG_WORDS = {
    "tablet", "tablets", "capsule", "capsules", "injection", "injections", "syrup", "strip",
    "strips", "bottle", "vial", "vials", "pack", "sachet", "powder", "forte", "acid", "film",
    "coated", "oral", "sustained", "release",
    # dosing instructions, not drugs ("Metformin 500mg with meals")
    "caps", "tabs", "with", "plus", "meals", "meal", "food", "water", "milk", "after", "before", "daily", "night", "morning",
}
_COMBINATION_MARKER_RE = re.compile(r"\+|&|/|\band\b|\bwith\b|\bplus\b", re.IGNORECASE)
_DRUG_TOKEN_RE = re.compile(r"[a-z]{4,}")
_DOSAGE_ALL_RE = re.compile(r"\d+(?:\.\d+)?\s*(?:mcg|mg|g)\b", re.IGNORECASE)


def drug_tokens(text: str) -> List[str]:
    """Distinct drug-like words (4+ letters, not a pack/dosage-form word) in `text`."""
    seen: List[str] = []
    for tok in _DRUG_TOKEN_RE.findall((text or "").lower()):
        if tok not in _NON_DRUG_WORDS and tok not in seen:
            seen.append(tok)
    return seen


def is_combination_query(query: str) -> bool:
    """True when the query names more than one drug: a combination marker ("+", "&", "/",
    "and", "with") between two drug words, or two drug words that each carry a strength.
    Such a product must map to a combination entry or be refused — never priced as one of
    its ingredients."""
    if len(drug_tokens(query)) < 2:
        return False
    return bool(_COMBINATION_MARKER_RE.search(query)) or len(_DOSAGE_ALL_RE.findall(query)) >= 2


def _token_matches(a: str, b: str) -> bool:
    return a == b or phonetic_codes_match(a, b)


def _entry_candidate_tokens(key: str, entry: dict) -> set:
    tokens = set()
    for term in [entry["ingredient_base"], key] + entry.get("aliases", []):
        tokens.update(t for t in re.split(r"\s+", strip_dosage_token(term)) if len(t) >= 4)
    return tokens


def uncovered_drug_tokens(query: str, key: str, entry: dict) -> List[str]:
    """Drug words in the query that the matched entry does not account for ("Amoxicillin 500mg
    Clavulanate": 'clavulanate' is not part of the plain amoxicillin entry). A non-empty result
    means the product is more than the entry, and must not be priced as it."""
    cands = _entry_candidate_tokens(key, entry)
    return [t for t in drug_tokens(query) if not any(_token_matches(t, c) for c in cands)]


def find_phonetic_match(query: str, require_combination: bool = False) -> Optional[Tuple[str, dict]]:
    """Matches the bare (dosage-stripped) ingredient token in `query` against each
    reference entry's ingredient name and aliases using Double Metaphone codes.

    This is a lower-confidence match than `find_exact_or_alias` — it is meant to catch
    spelling/OCR variants (e.g. "Amoxycillin" for "Amoxicillin"), not to guess at
    unrelated brand names. Callers must disclose when a result came from this path.

    EVERY drug word in the query must be covered by the entry: "Paracetamol Ibuprofen"
    does not match the paracetamol entry just because one word does. With
    `require_combination`, only a multi-ingredient entry qualifies, and each of its
    ingredients must appear in the query.
    """
    bare_query = strip_dosage_token(query).strip()
    if not bare_query:
        return None

    # Phonetic codes are unreliable on very short strings (high collision rate), so
    # require a minimum length before trusting a match.
    query_tokens = [
        t for t in re.split(r"\s+", bare_query)
        if len(t) >= 4 and t.lower() not in _NON_DRUG_WORDS and re.search(r"[A-Za-z]", t)
    ]
    if not query_tokens:
        return None

    for key, entry in NPPA_REFERENCE_DATA.items():
        candidate_terms = [entry["ingredient_base"], key] + entry.get("aliases", [])
        candidate_tokens = set()
        for term in candidate_terms:
            bare_term = strip_dosage_token(term)
            candidate_tokens.update(t for t in re.split(r"\s+", bare_term) if len(t) >= 4)

        if not all(any(_token_matches(q, c) for c in candidate_tokens) for q in query_tokens):
            continue  # a drug word in the query this entry does not cover

        if require_combination:
            ingredients = [t for t in entry["ingredient_base"].split() if len(t) >= 4]
            if len(ingredients) < 2:
                continue
            if not all(any(_token_matches(q, i) for q in query_tokens) for i in ingredients):
                continue
        return key, entry

    return None


def resolve_strength(query: str, key: str, entry: dict, stated_mg: Optional[float]) -> Optional[Tuple[str, dict]]:
    """The row for exactly the strength and release form the name states, or None.

    `query` is the lower-cased name. A strength that cannot be read is accepted only when the
    ingredient has a single row, or when one of its listed strengths appears in the name as a
    number of its own ("paracetamol 650 strip of 10")."""
    family = find_ingredient_family(entry["ingredient_base"])
    words = set(re.findall(r"[a-z]+", query))
    if stated_mg is None:
        seen = [(k, e) for k, e in family if re.search(rf"(?<![\d.]){int(e['dosage_mg'])}(?![\d.])", query)]
        if len(seen) == 1:
            stated_mg = seen[0][1]["dosage_mg"]
        elif len(family) > 1:
            return None
        else:
            stated_mg = family[0][1]["dosage_mg"]
    for candidate_key, candidate in family:
        if abs(candidate["dosage_mg"] - stated_mg) <= 0.01:
            if words & set(candidate.get("excluded_words", ())):
                return None
            return candidate_key, candidate
    return None


def find_by_active_ingredient(active_ingredient: str) -> Optional[Tuple[str, dict]]:
    """The current row for a generic recorded earlier (a learned brand mapping)."""
    return next(((k, e) for k, e in NPPA_REFERENCE_DATA.items() if e["active_ingredient"] == active_ingredient), None)
