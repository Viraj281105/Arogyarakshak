"""
Which state a typed place means, for the one rule that depends on it (MJPJAY).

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
# Names of places in more than one state. Aurangabad is also a district of Bihar.
_IN_TWO_STATES = frozenset({"aurangabad"})


def place_of(text: Optional[str]) -> Optional[Place]:
    """The state a person means, or None when the text does not clearly name one."""
    typed = " ".join((text or "").casefold().split())
    if not typed or typed in _IN_TWO_STATES:
        return None
    if MJPJAY.applies_to_state(normalize_state_name(typed).normalized):
        return "MAHARASHTRA"
    return "ELSEWHERE" if typed in _OTHER_STATES else None
