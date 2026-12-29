"""
Which state a typed place means, for the rules that depend on it (MJPJAY, and where AB PM-JAY runs).

Three answers: Maharashtra, somewhere else in India, or "cannot tell". Only a name that is clearly one state gives one of
the first two, so a village, a spelling nobody knows or "Maharashtra or Goa" is asked about again and decides nothing.
"""

from typing import Literal, Optional

from schemesetu.dialect_normalizer import normalize_state_name
from schemesetu.thresholds import MJPJAY

Place = Literal["MAHARASHTRA", "ELSEWHERE"]

_OTHER_STATES = frozenset(
    name.casefold()
    for name in (
        "Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", "Chhattisgarh", "Goa", "Gujarat", "Haryana",
        "Himachal Pradesh", "Jharkhand", "Karnataka", "Kerala", "Madhya Pradesh", "Manipur", "Meghalaya", "Mizoram",
        "Nagaland", "Odisha", "Punjab", "Rajasthan", "Sikkim", "Tamil Nadu", "Telangana", "Tripura", "Uttar Pradesh",
        "Uttarakhand", "West Bengal", "Andaman and Nicobar Islands", "Chandigarh",
        "Dadra and Nagar Haveli and Daman and Diu", "Delhi", "Jammu and Kashmir", "Ladakh", "Lakshadweep", "Puducherry",
    )
)
# FAQ on the AB PM-JAY card for people of 70 (National Health Authority, 2026), page 5, question 23.
_NOT_IN_PMJAY = frozenset({"west bengal"})
# Names of places in more than one state. Aurangabad is also a district of Bihar.
_IN_TWO_STATES = frozenset({"aurangabad"})


def _typed(text: Optional[str]) -> str:
    return " ".join((text or "").casefold().split())


def takes_part_in_pmjay(text: Optional[str]) -> Optional[bool]:
    """Whether the state takes part in AB PM-JAY, or None when the text does not clearly name one."""
    return None if place_of(text) is None else _typed(text) not in _NOT_IN_PMJAY


def place_of(text: Optional[str]) -> Optional[Place]:
    """The state a person means, or None when the text does not clearly name one."""
    typed = _typed(text)
    if not typed or typed in _IN_TWO_STATES:
        return None
    if MJPJAY.applies_to_state(normalize_state_name(typed).normalized):
        return "MAHARASHTRA"
    return "ELSEWHERE" if typed in _OTHER_STATES else None
