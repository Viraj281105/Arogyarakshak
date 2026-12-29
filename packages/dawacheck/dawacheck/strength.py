"""
DawaCheck: reading a printed strength exactly.

A strength is an amount of one ingredient: in one tablet, vial or dose ("500 mg"), in one
millilitre ("250 mg/5 ml" is 50 mg in each ml), or a percentage ("2%"). Two strengths agree only
when both the amount and the kind are the same. Units are converted (1 g is 1000 mg); nothing
else is, so a percentage is never turned into mg per ml, and no price is ever scaled.
"""

import re
from fractions import Fraction
from typing import List, NamedTuple, Optional, Tuple

NUMBER = r"(?:\d{1,3}(?:,\d{2,3}){1,3}|\d{1,9})(?:\.\d{1,6})?"

_UNIT = r"(?:mcg|µg|μg|ug|mg|gms?|g|iu|meq|%)"
_PER = r"(?:ml|metered\s+dose|dose|puff|vial|ampoule|amp|tablet|tab|capsule|cap)"
STRENGTH_RE = re.compile(
    rf"(?<![\d.,])(?P<amount>{NUMBER})\s{{0,3}}(?P<unit>{_UNIT})(?![a-z])"
    rf"(?:\s{{0,3}}(?:/|per\s|in\s)\s{{0,3}}(?P<per_amount>{NUMBER})?\s{{0,3}}(?P<per>{_PER})(?![a-z]))?"
)
# "500/125 mg" and "500+125mg": the unit is printed once, for both.
_SHARED_UNIT_RE = re.compile(
    rf"(?<![\d.,/])(?P<a>{NUMBER})\s{{0,3}}[/+]\s{{0,3}}(?P<b>{NUMBER})\s{{0,3}}(?P<unit>mcg|mg)(?![a-z])"
)
_TO_MG = {"mcg": Fraction(1, 1000), "µg": Fraction(1, 1000), "μg": Fraction(1, 1000), "ug": Fraction(1, 1000),
          "mg": Fraction(1), "g": Fraction(1000), "gm": Fraction(1000), "gms": Fraction(1000)}


class Strength(NamedTuple):
    amount: Fraction
    kind: str  # "mg", "IU", "meq", "%", or one of the first three followed by "/ml"


def number(text: str) -> Fraction:
    return Fraction(text.replace(",", ""))


# "2% w/v": how the percentage was measured is printed on the pack and never tells two rows of the list apart.
_PER_CENT_REMARK_RE = re.compile(r"(?<=%)\s{0,3}\(?[wv]\s?/\s?[wv]\)?(?![a-z])")
# "12 lac units", "6 lakh IU". Plain "units" stay unread: they are not always international units.
_LAC_RE = re.compile(rf"(?<![\d.,])(?P<amount>{NUMBER})\s{{0,3}}(?:lacs?|lakhs?)\s{{0,3}}(?:units?|iu|i\.u\.)(?![a-z])")


def one_way_of_writing(text: str) -> str:
    text = _LAC_RE.sub(lambda m: f"{float(number(m['amount']) * 100000):.0f} iu", _PER_CENT_REMARK_RE.sub("", text))
    return _SHARED_UNIT_RE.sub(lambda m: f"{m['a']}{m['unit']} + {m['b']}{m['unit']}", text)


class PrintedStrength(NamedTuple):
    """One strength as printed, before the "/5 ml" that may close a whole combination is shared out."""

    amount: Fraction
    kind: str
    per_ml: Optional[Fraction]  # how many ml hold the amount; None when no volume is printed
    in_grams: bool  # printed in grams, which on a tube of cream is the size of the tube


def printed_strength(match: "re.Match[str]") -> Optional[PrintedStrength]:
    unit = match["unit"]
    amount = number(match["amount"])
    kind = {"iu": "IU", "meq": "meq", "%": "%"}.get(unit, "mg")
    if kind == "mg":
        amount *= _TO_MG[unit]
    per_amount = number(match["per_amount"]) if match["per_amount"] else Fraction(1)
    if amount <= 0 or per_amount <= 0:
        return None
    if match["per"] == "ml":
        return PrintedStrength(amount, kind, per_amount, False)
    if match["per"] and per_amount != 1:
        return None  # "500 mg per 2 tablets" is not a strength we can use
    return PrintedStrength(amount, kind, None, unit in ("g", "gm", "gms") and not match["per"])


def finish(printed: List[PrintedStrength]) -> Tuple[Strength, ...]:
    """In "200 mg + 28.5 mg/5 ml" the volume belongs to every ingredient, not only to the last one."""
    volume = printed[-1].per_ml if printed else None
    if volume is not None and any(p.per_ml is not None for p in printed[:-1]):
        volume = None  # each ingredient prints its own volume
    out = []
    for p in printed:
        per_ml = p.per_ml if p.per_ml is not None else (volume if p.kind != "%" else None)
        out.append(Strength(p.amount / per_ml, f"{p.kind}/ml") if per_ml else Strength(p.amount, p.kind))
    return tuple(out)
