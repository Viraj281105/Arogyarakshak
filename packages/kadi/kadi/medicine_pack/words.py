"""The words of a pack that more than one part of the reader needs (ADR-078)."""

import re

NUMBER = r"[0-9]{1,3}(?:,[0-9]{2,3})+(?:\.[0-9]{1,4})?|[0-9]{1,7}(?:\.[0-9]{1,4})?"
_UNIT = r"(?:mcg|µg|μg|ug|mg|gms?|g|I\.?U\.?|units?|meq|mmol|%(?:[ \t]*(?:\([wv][ \t]*/[ \t]*[wv]\)|[wv][ \t]*/[ \t]*[wv]))?)"
STRENGTH = re.compile(
    rf"(?:(?<![0-9A-Za-z.,/])|(?<=[IB]P)|(?<=USP))(?P<amount>{NUMBER})[ \t]{{0,4}}(?:(?:lacs?|lakhs?|million)[ \t]{{0,3}})?(?P<unit>{_UNIT})(?![A-Za-z0-9])"
    r"(?P<per>[ \t]{0,3}/[ \t]{0,3}(?:[0-9]{1,3}(?:\.[0-9]+)?[ \t]{0,3})?ml(?![A-Za-z]))?", re.IGNORECASE)

SOLID = r"(?:Tablets?|Tabs?|Capsules?|Caps?|Softgels?|Lozenges?|Sachets?|Suppositor(?:y|ies)|Pessar(?:y|ies)|Patch(?:es)?)"
_OTHER_FORM = (
    r"(?:(?:Powder|Solution)[ \t]+for[ \t]+(?:Oral[ \t]+)?(?:Injection|Infusion|Suspension)|Injections?|Infusion|Oral[ \t]+(?:Suspension|Solution|Liquid|Drops)|"
    r"Dry[ \t]+Syrup|Syrup|Suspension|Elixir|(?:Eye|Ear|Nasal|Ophthalmic)[ \t]+(?:Drops?|Ointment|Spray)|Drops|Cream|Ointment|Gel|Lotion|"
    r"(?:Dry[ \t]+Powder[ \t]+|Metered[ \t]+Dose[ \t]+)?Inhal(?:er|ation)|Respules?|Nebuli[sz]er[ \t]+Solution|Solution|Powder)")
# What stands before the form and belongs to it.
_KIND = (
    r"(?:(?:un|film|sugar|enteric)[ \t\-]?coated|(?:sustained|extended|modified|controlled|prolonged|delayed)[ \t\-]?release|gastro[ \t\-]?resistant|"
    r"(?:orally|mouth)[ \t\-]?(?:disintegrating|dissolving)|dispersible|effervescent|chewable|hard|soft|gelatin|SR|ER|XR|XL|MR|CR|PR|DR|EC|DT|ODT)")
FORM = re.compile(rf"(?<![A-Za-z])(?:{_KIND}[ \t]+){{0,4}}(?:{SOLID}|{_OTHER_FORM})(?![A-Za-z])", re.IGNORECASE)
OTHER_FORM = re.compile(rf"(?<![A-Za-z])(?<!for )(?<!For )(?<!FOR ){_OTHER_FORM}(?![A-Za-z])", re.IGNORECASE)

# Printed after a name of the pharmacopoeia: no part of the name.
PHARMACOPOEIA = re.compile(r"(?<![A-Za-z])(?:I\.?[ \t]?P\.?|B\.?[ \t]?P\.?|U\.?[ \t]?S\.?[ \t]?P\.?|Ph\.?[ \t]?Eur\.?|I\.?H\.?)(?![A-Za-z])(?![ \t]*(?:Rs|₹|:))")
_JOINED_MARK = re.compile(r"(?<=[a-z])(?:IP|BP|USP)(?![A-Za-z])")  # "ParacetamolIP", as text recognition joins them

_WORD = r"(?:[0-9]-)?[A-Za-z][A-Za-z'’\-]*(?:(?<=[A-Za-z\-])[0-9]{1,3})?"
_NAME = re.compile(rf"{_WORD}(?:[ \t]+(?:{_WORD}|\([A-Za-z \t\-]{{2,40}}\)|&))*")


# Text recognition reads the stroke of "mg/ml" and "w/w" as a letter. One letter for one stroke, so every place stays where it was.
_STROKE = re.compile(r"(?<=[mµμu]g)[lI1|](?=ml(?![A-Za-z]))|(?<=mcg)[lI1|](?=ml(?![A-Za-z]))|(?<=[0-9%( ][wv])[lI1|](?=[wv](?![A-Za-z]))")


def with_strokes(text: str) -> str:
    return _STROKE.sub("/", text)


def tidy(words: str) -> str:
    return " ".join(words.split()).strip(" ,;:.+&-–—|*•=")


# A name with one of these in it holds an amount or a phrase that was not read: "Paracetamol lOO mg Caffeine".
_NOT_IN_A_NAME = re.compile(r"(?<![A-Za-z])(?:mg|mcg|ml|gms?|g|I\.?U|units?|million|billion|spores|equivalent|equiv|eqv|eq|contains?)(?![A-Za-z])", re.IGNORECASE)


def has_an_amount(words: str) -> bool:
    return bool(_NOT_IN_A_NAME.search(words) or PHARMACOPOEIA.search(words))


def is_a_name(words: str) -> bool:
    """Letters that can be the name of an ingredient. A broken word ("Caff3!ne") is not one."""
    return bool(len(words) <= 120 and not _NOT_IN_A_NAME.search(words) and _NAME.fullmatch(words) and len(re.findall(r"[A-Za-z]", words)) >= 4 and len(words.split()) <= 9)


def without_marks(words: str) -> str:
    return tidy(PHARMACOPOEIA.sub(" ", _JOINED_MARK.sub(" ", words)))
