"""
DawaCheck: the curated NPPA price rows, with the notification each came from.

Data only. `reference_table` reads these rows into separate facts (ingredients, strengths, dosage
form, release form, unit) and `matching` finds the one row that is the same product.
"""

from datetime import date
from typing import Dict, Optional, Tuple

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


def max_price_with_gst(ceiling: float) -> float:
    return round(ceiling * (1 + MEDICINE_GST_MAX), 2)


def reference_is_outdated(today: Optional[date] = None) -> bool:
    return (today or date.today()) >= NEXT_REVISION


# Ceiling prices are PER DOSAGE UNIT of `unit_form` (one tablet, one capsule, one vial) —
# DawaCheck.price_basis converts a billed strip/pack/line total to that unit or refuses
# to compare.
# Each entry is one reference formulation, of the conventional (plain) release form. `active_ingredient`
# gives every ingredient with its own strength; `aliases` are brand names of exactly this formulation.
NPPA_REFERENCE_DATA: Dict[str, dict] = {
    "paracetamol 650mg": {
        "unit_form": "tablet",
        "active_ingredient": "Paracetamol 650mg",
        "ceiling_price": 2.05,
        **_NOTIFICATION,
        "generic_info": "A generic Paracetamol 650mg may be stocked at PMBJP Jan Aushadhi Kendras. Check the current price there.",
        "aliases": ["dolo 650", "dolo 650mg", "crocin 650", "crocin 650mg", "calpol 650", "pacimol 650"],
    },
    "paracetamol 500mg": {
        "unit_form": "tablet",
        "active_ingredient": "Paracetamol 500mg",
        "ceiling_price": 0.93,
        **_NOTIFICATION,
        "generic_info": "A generic Paracetamol 500mg may be stocked at PMBJP Jan Aushadhi Kendras. Check the current price there.",
        "aliases": ["dolo 500", "crocin 500", "calpol 500"],
    },
    "amoxicillin 500mg": {
        "unit_form": "capsule",
        "active_ingredient": "Amoxicillin 500mg",
        "ceiling_price": 7.54,
        **_NOTIFICATION,
        "generic_info": "A generic Amoxicillin 500mg may be stocked at PMBJP Jan Aushadhi Kendras. Check the current price there.",
        "aliases": ["mox 500", "novamox 500", "amoxil 500"],
    },
    "amoxicillin 250mg": {
        "unit_form": "capsule",
        "active_ingredient": "Amoxicillin 250mg",
        "ceiling_price": 2.50,
        **_NOTIFICATION,
        "generic_info": "A generic Amoxicillin 250mg may be stocked at PMBJP Jan Aushadhi Kendras. Check the current price there.",
        "aliases": ["mox 250", "novamox 250"],
    },
    "augmentin 625": {
        "unit_form": "tablet",
        "active_ingredient": "Amoxicillin (500mg) + Clavulanic Acid (125mg)",
        "ceiling_price": 18.74,
        **_NOTIFICATION,
        "generic_info": "A generic Amoxyclav 625mg may be stocked at PMBJP Jan Aushadhi Kendras. Check the current price there.",
        "aliases": ["augmentin 625 duo", "augmentin 625 duo tablet", "moxikind cv 625", "clavum 625"],
    },
    "metformin 500mg": {
        "unit_form": "tablet",
        "active_ingredient": "Metformin 500mg",
        "ceiling_price": 2.07,
        **_NOTIFICATION,
        "generic_info": "A generic Metformin 500mg may be stocked at PMBJP Jan Aushadhi Kendras. Check the current price there.",
        "aliases": ["glycomet 500", "glyciphage 500"],
    },
    "metformin 1000mg": {
        "unit_form": "tablet",
        "active_ingredient": "Metformin 1000mg",
        "ceiling_price": 3.57,
        **_NOTIFICATION,
        "generic_info": "A generic Metformin 1000mg may be stocked at PMBJP Jan Aushadhi Kendras. Check the current price there.",
        "aliases": ["glycomet 1000", "glyciphage 1000"],
    },
    "meropenem 1g": {
        "unit_form": "injection",
        "active_ingredient": "Meropenem 1000mg Powder for Injection",
        "ceiling_price": 975.62,
        **_NOTIFICATION,
        "generic_info": "A generic Meropenem 1g Injection may be stocked at PMBJP Jan Aushadhi Kendras. Check the current price there.",
        "aliases": ["meropenem 1g injection", "meronem 1g", "meromac 1g"],
    },
    "meropenem 500mg": {
        "unit_form": "injection",
        "active_ingredient": "Meropenem 500mg Powder for Injection",
        "ceiling_price": 740.37,
        **_NOTIFICATION,
        "generic_info": "A generic Meropenem 500mg Injection may be stocked at PMBJP Jan Aushadhi Kendras. Check the current price there.",
        "aliases": ["meronem 500", "meromac 500"],
    },
    "azithromycin 500mg": {
        "unit_form": "tablet",
        "active_ingredient": "Azithromycin 500mg",
        "ceiling_price": 24.14,
        **_NOTIFICATION,
        "generic_info": "A generic Azithromycin 500mg may be stocked at PMBJP Jan Aushadhi Kendras. Check the current price there.",
        "aliases": ["azithral 500", "aziwok 500", "zithrox 500"],
    },
    "azithromycin 250mg": {
        "unit_form": "tablet",
        "active_ingredient": "Azithromycin 250mg",
        "ceiling_price": 11.95,
        **_NOTIFICATION,
        "generic_info": "A generic Azithromycin 250mg may be stocked at PMBJP Jan Aushadhi Kendras. Check the current price there.",
        "aliases": ["azithral 250", "aziwok 250"],
    },
}


def find_by_active_ingredient(active_ingredient: str) -> Optional[Tuple[str, dict]]:
    """The current row for a generic recorded earlier (a learned brand mapping)."""
    return next(((k, e) for k, e in NPPA_REFERENCE_DATA.items() if e["active_ingredient"] == active_ingredient), None)
