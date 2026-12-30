"""
DawaCheck: the words on a pack that are not the name of an ingredient.

Dosage form and release form are separate facts: a plain tablet, a slow-release tablet and an
injection of the same medicine are different products with different ceilings. Release forms that
sound alike are kept apart, except that a row that says "modified release" stands for sustained,
extended, prolonged and controlled release: the national list defines it so (ADR-079).
"""

import re
from typing import Dict, FrozenSet, Pattern, Tuple


def _words(pattern: str) -> Pattern[str]:
    return re.compile(rf"(?<![^\W_])(?:{pattern})(?![^\W_])")


# Longer phrases first: "eye drops" before "drops", "powder for injection" before "powder".
FORM_PATTERNS: Tuple[Tuple[Pattern[str], str], ...] = tuple(
    (_words(pattern), form)
    for pattern, form in (
        (r"metered[ -]dose inhalers?|mdi", "metered dose inhaler"),
        (r"dry[ -]powder inhalers?|dpi", "dry powder inhaler"),
        (r"respirator solution(?: for use in nebuli[sz]er)?|nebuli[sz]er solution|(?:respirator )?solution for (?:a )?nebuli[sz]ers?", "nebuliser solution"),
        (r"liquid for inhalation", "liquid for inhalation"),
        (r"inhalers?|inhalation", "inhaler"),
        (r"(?:eye|ophthalmic) ?drops?", "eye drops"),
        (r"ear ?drops?", "ear drops"),
        (r"nasal ?drops?", "nasal drops"),
        (r"oral drops?", "oral drops"),
        (r"drops?", "drops"),
        (r"nasal spray", "nasal spray"),
        (r"eye ointment|ophthalmic ointment", "eye ointment"),
        (r"(?:dry )?powder for (?:oral )?suspension|oral (?:liquid|suspension|solution)|dry syrup|syrups?|syr|syp|suspensions?|susp|elixir", "liquid"),
        (r"(?:lyophili[sz]ed )?powder for (?:injection|infusion)|solution for (?:injection|infusion)|injections?|injectable|inj|infusion|vials?|ampoules?|amps?|iv", "injection"),
        (r"tablets?|tabs?", "tablet"),
        (r"capsules?|caps?", "capsule"),
        (r"creams?", "cream"),
        (r"ointments?|oint", "ointment"),
        (r"gels?", "gel"),
        (r"lotions?", "lotion"),
        (r"suppositor(?:y|ies)", "suppository"),
        (r"pessar(?:y|ies)", "pessary"),
        (r"sachets?|granules", "sachet"),
        (r"solutions?", "solution"),
        (r"powders?", "powder"),
        (r"(?:transdermal )?patch(?:es)?", "patch"),
        (r"lozenges?", "lozenge"),
    )
)
# A list row that says only "Drops" covers eye drops; "drops" on a bill does not say which kind.
FORM_PARENT: Dict[str, str] = {
    "eye drops": "drops", "ear drops": "drops", "nasal drops": "drops", "oral drops": "drops",
    "eye ointment": "ointment", "metered dose inhaler": "inhaler", "dry powder inhaler": "inhaler",
}
FORMS: FrozenSet[str] = frozenset(form for _, form in FORM_PATTERNS)
SOLID_ORAL = frozenset({"tablet", "capsule"})
SOLD_BY_WEIGHT = frozenset({"cream", "ointment", "eye ointment", "gel", "powder", "lotion"})

PLAIN = "PLAIN"
RELEASE_PATTERNS: Tuple[Tuple[Pattern[str], str], ...] = tuple(
    (_words(pattern), release)
    for pattern, release in (
        (r"sustained[ -]?release|sr", "SR"),
        (r"extended[ -]?release|er|xr|xl", "ER"),
        (r"modified[ -]?release|mr", "MR"),
        (r"controlled[ -]?release|cr", "CR"),
        (r"prolonged[ -]?release|pr", "PR"),
        (r"delayed[ -]?release|dr", "DR"),
        (r"enteric[ -]?coated|gastro[ -]?resistant|ec", "EC"),
        (r"orally disintegrating|mouth[ -]dissolving|odt", "ODT"),
        (r"dispersible|dt", "DT"),
        (r"effervescent", "EFFERVESCENT"),
        (r"chewable", "CHEWABLE"),
        (r"long[ -]?acting|depot|la", "LA"),
        (r"conventional|immediate[ -]?release|ir|plain|ordinary", PLAIN),
    )
)
MODIFIED = "MR"
MODIFIED_COVERS = frozenset({MODIFIED, "SR", "ER", "PR", "CR"})  # not delayed release or enteric coating
RELEASE_FORMS: FrozenSet[str] = frozenset(release for _, release in RELEASE_PATTERNS)

# Dosing instructions such as "1-0-1 x 5 days", and a count that follows "x".
SCHEDULE_RE = re.compile(
    r"(?<![\w-])\d(?:/\d)?\s?-\s?\d(?:/\d)?\s?-\s?\d(?:/\d)?(?:\s?-\s?\d)?(?![\w-])"
    r"|(?:x\s?|for\s)?(?<![\d.])\d{1,3}\s?(?:days?|weeks?|wks?|months?)(?![a-z])"
)
COUNT_AFTER_X_RE = re.compile(r"(?<![a-z])x\s{0,3}\d{1,4}(?![\w.])")

# Words that name no ingredient and no different product. A word that is not here, not a form and
# not an ingredient ("Forte", "Advance", "GP", "CV") may mean another product, so it stops the match.
NEUTRAL_WORDS: FrozenSet[str] = frozenset(
    "strip strips pack packs box bottle bottles tube tubes carton of film coated oral x for the a an "
    "with and meals meal food water milk after before daily night morning ip bp usp "
    "sos bd bid tds tid qid hs stat ac pc qty quantity nos no per each ml".split()
)
# "od" may be the dose (once daily) or part of the product name (a slow-release tablet).
ONCE_DAILY = "od"
# One ingredient printed under several names. Only names this repository's own table already pairs.
SAME_INGREDIENT: Tuple[Tuple[Pattern[str], str], ...] = (
    (_words(r"potassium clavulanate|clavulanate potassium|clavulanate"), "clavulanic"),
    # A figure or a single letter that belongs to the name is not a strength and not a filler word.
    (_words(r"5[ -]?fluoro[ -]?uracil"), "fluorouracil"),
    (_words(r"6[ -]?mercapto[ -]?purine"), "mercaptopurine"),
    (_words(r"5[ -]?amino[ -]?salicylic"), "mesalazine"),
    (_words(r"vitamin[ -]?a"), "vitamina"),
)
# Read before the forms: "water for injection" is the product itself.
WATER_FOR_INJECTION = (_words(r"(?:sterile )?water for injections?"), "waterforinjection")
# "Clavulanic 125 mg" is clavulanic acid; the word alone never tells two ingredients apart.
OPTIONAL_WORD = "acid"
