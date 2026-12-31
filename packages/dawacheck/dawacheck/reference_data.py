"""
DawaCheck: how old the price list is, and the tax that may be added to a ceiling.

The prices themselves are in `data/nppa_ceilings.json` (see `price_list`).
"""

from datetime import date
from typing import Optional

from dawacheck.price_list import in_force_from, latest_order, next_revision, price_list


def in_words(day: date) -> str:
    return f"{day.day} {day:%B %Y}"


def source_line(start: date, latest: Optional[date]) -> str:
    return f"NPPA ceiling prices effective {in_words(start)}" + (f", with later orders up to {in_words(latest)}" if latest else "")


# All from the list itself, so a new list brings its own dates. Ceilings are per unit and EXCLUDE taxes.
PRICES_FROM = in_force_from(price_list())
LATEST_ORDER = latest_order(price_list())
NEXT_REVISION = next_revision(PRICES_FROM)
REFERENCE_SOURCE = source_line(PRICES_FROM, LATEST_ORDER)
OUTDATED_NOTE = (
    "These prices are out of date: NPPA sets new ceilings every 1 April. A price called above the ceiling here "
    "may be within the new one, so check it on Pharma Sahi Daam first."
)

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
