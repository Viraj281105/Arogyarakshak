"""
BillNyay: which CGHS rate applies for the hospital's city, its accreditation and the ward (ADR-044).

The CGHS document prints a rate for each city tier and hospital type, so those are looked up, never calculated. Only the ward is a
percentage. The document adds 5% for a private ward and takes off 5% for a general ward, but not for tests, radiotherapy, day care or
minor procedures, and it does not label the last two. So the higher figure is used: 5% is added for a private ward, and nothing is
taken off for a general ward. A comparison that is too kind to the hospital is better than an overcharge that is not one.

What the person has not said is assumed: a Tier I city, an NABH-accredited hospital, a semi-private ward.
"""

import json
import os
import re
from functools import lru_cache
from typing import Any, Dict, Literal, Mapping, NamedTuple, Optional

from billnyay import full_list

_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "cghs_other_cities.json")

Tier = Literal["I", "II", "III"]
# The document: Tier II rates "also apply to the HCO located in North-East region and Union Territories of Jammu & Kashmir and Ladakh".
OTHER_PLACE_TIER_II = "OTHER_NORTH_EAST_JK_LADAKH"
OTHER_PLACE = "OTHER"
ACCREDITATIONS = {
    "NABH": "NABH-accredited hospital",
    "NOT_ACCREDITED": "hospital without NABH accreditation",
    "SUPER_SPECIALITY": "super-speciality hospital",
}
WARDS = {
    "GENERAL": "general ward (the semi-private rate is shown, without the 5% reduction)", "SEMI_PRIVATE": "semi-private ward", "PRIVATE": "private ward",
    "NO_ADMISSION": "no admission to a ward",
}
_COLUMN = {"NABH": "nabh", "NOT_ACCREDITED": "non_nabh", "SUPER_SPECIALITY": "super_speciality"}
_VERSION = {"NABH": "NABH", "NOT_ACCREDITED": "NON-NABH", "SUPER_SPECIALITY": "SUPER-SPECIALITY"}
_SAME_IN_EVERY_WARD = re.compile("investigation|radiotherapy", re.I)


class PrintedRate(NamedTuple):
    code: str
    non_nabh: int
    nabh: int
    super_speciality: int
    page: int


class Hospital(NamedTuple):
    """The person's answers. None is "not said"."""

    city: Optional[str] = None
    accreditation: Optional[str] = None
    ward: Optional[str] = None

    @property
    def tier(self) -> Tier:
        if self.city == OTHER_PLACE:
            return "III"
        return "II" if self.city == OTHER_PLACE_TIER_II or self.city in other_cities()["cities"]["II"] else "I"


@lru_cache(maxsize=1)
def other_cities() -> Dict[str, Any]:
    """{"cities": {"I": [...], "II": [...]}, "II": {code: PrintedRate}, "III": {...}}"""
    with open(_PATH, encoding="utf-8") as f:
        data = json.load(f)
    return {"cities": data["cities"], **{tier: {row[0]: PrintedRate(*row) for row in data[tier]} for tier in ("II", "III")}}


def is_known_place(city: Any) -> bool:
    cities = other_cities()["cities"]
    return city in (OTHER_PLACE, OTHER_PLACE_TIER_II) or city in cities["I"] or city in cities["II"]


def from_answers(answers: Mapping[str, Any]) -> Hospital:
    """An answer that is not one of the known ones counts as not given."""
    city, accreditation, ward = answers.get("city"), answers.get("accreditation"), answers.get("ward")
    return Hospital(
        city if is_known_place(city) else None,
        accreditation if accreditation in ACCREDITATIONS else None,
        ward if ward in WARDS else None,
    )


@lru_cache(maxsize=1)
def _rows() -> Dict[str, full_list.Row]:
    return {row.code: row for row in full_list.load_rows()}


def _ward_can_matter(row: full_list.Row) -> bool:
    # ICU, consultations, blood and implants have one rate for every kind of hospital, and the document gives one for every ward too.
    return row.non_nabh != row.nabh and not _SAME_IN_EVERY_WARD.search(row.speciality)


def entry_at(entry: Any, hospital: Hospital) -> Any:
    """A copy of the rate entry with the figure for this hospital. Nothing is added when the person has said nothing."""
    if hospital == Hospital() or not isinstance(entry, dict) or entry.get("bundled") or entry.get("benchmark_rate") is None:
        return entry
    row = _rows().get(entry.get("code") or "")
    if row is None:
        # Room rent and ICU come from the text of the document, which gives one figure.
        return {**entry, "rate_is_for": "every city and hospital type (the document gives one figure)"}
    printed = row if hospital.tier == "I" else other_cities()[hospital.tier][row.code]
    accreditation = hospital.accreditation or "NABH"
    rate = float(getattr(printed, _COLUMN[accreditation]))
    place = f"Tier {hospital.tier} city, {ACCREDITATIONS[accreditation]}"
    out = {**entry, "benchmark_rate": rate, "source": {**(entry.get("source") or {}), "page": printed.page}}
    if not _ward_can_matter(row):
        return {**out, "rate_is_for": f"{place}, any ward"}
    if hospital.ward == "PRIVATE":
        return {
            **out, "benchmark_rate": round(rate * 1.05, 2), "rate_is_for": f"{place}, private ward",
            "ward_note": "including 5% for a private ward",
        }
    if hospital.ward == "GENERAL":
        return {**out, "rate_is_for": (
            f"{place}, semi-private ward. CGHS pays 5% less for a general ward, except for day care and minor procedures. The list does "
            "not say which these are, so nothing was taken off"
        )}
    return {**out, "rate_is_for": f"{place}, semi-private ward"}


def rate_version(base: Optional[str], hospital: Hospital) -> Optional[str]:
    """The version label with the hospital type and city tier that were used."""
    if base is None:
        return None
    label = f"{_VERSION[hospital.accreditation or 'NABH']}-TIER{len(hospital.tier)}"
    return base.replace("NABH-TIER1", label)


def describe(hospital: Hospital) -> str:
    """One English sentence for the claim pack and the explanation: what was used, and what is only assumed."""
    where = f"a Tier {hospital.tier} city" + (f" ({hospital.city})" if hospital.city and not hospital.city.startswith(OTHER_PLACE) else "")
    parts = [
        where + ("" if hospital.city else " (assumed)"),
        (f"{ACCREDITATIONS[hospital.accreditation]}" if hospital.accreditation else f"{ACCREDITATIONS['NABH']} (assumed)"),
        (f"{WARDS[hospital.ward]}" if hospital.ward else f"{WARDS['SEMI_PRIVATE']} (assumed)"),
    ]
    return "; ".join(parts)
