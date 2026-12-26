"""
BillNyay — what a CGHS reference rate is *per*, and what a bill line covers.

CGHS reference rates are per day (room, ICU), per visit (consultation), per session
(dialysis), per shift (PPE kit), per bottle (an IV infusion) or per service (a scan, a
surgical package). A bill line is usually a TOTAL. Comparing "Room Rent (Private Ward)
3 days ₹13,500" with a ₹4,500-per-day rate as if it were one day reports a false +200%.

Rules (no rule guesses):
  * per-service rates (a scan, a test, a surgical package) compare a line as one service,
    unless the line states a count ("x 2", "Qty 2", "2 nos", "2 films"), which multiplies the reference;
  * recurring rates (per day / visit / session / shift / bottle) need the line to state how
    many — "3 days", "2 visits", "Qty 3" — otherwise the line is NOT benchmarked, with the
    reason, rather than compared as if it were one unit;
  * a count the person gives (`given_count`) is used only for a recurring rate whose line states none;
  * an explicit count of the wrong kind (e.g. "3 visits" against a per-day rate) is not
    converted.
"""

import re
from dataclasses import dataclass
from typing import Any, Optional

PER_SERVICE = "per_service"
RECURRING_UNITS = {
    "per_day": ("day", "days", r"days?|nights?"),
    "per_visit": ("visit", "visits", r"visits?"),
    "per_session": ("session", "sessions", r"sessions?|sittings?"),
    "per_shift": ("shift", "shifts", r"shifts?"),
    "per_bottle": ("bottle", "bottles", r"bottles?|vials?|bags?|units?|nos?"),
    "per_hour": ("hour", "hours", r"hours?|hrs?"),
    "per_unit": ("unit", "units", r"units?|bags?|nos?"),
    "per_eye": ("eye", "eyes", r"eyes?"),
    "per_tooth": ("tooth", "teeth", r"tooth|teeth"),
    "per_quadrant": ("quadrant", "quadrants", r"quadrants?"),
    "per_arch": ("arch", "arches", r"arch(?:es)?"),
    "per_site": ("site", "sites", r"sites?"),
    "per_fraction": ("fraction", "fractions", r"fractions?"),
}
# A count above this cannot be right. Three digits is also the most a bill line is read for.
_MOST_COUNTED = 999
_MOST = {"per_eye": 2, "per_arch": 2, "per_quadrant": 4, "per_tooth": 32}
_GENERIC_COUNT = re.compile(r"(?:\bqty\.?\s*[:=\-]?\s*|\bquantity\s*[:=\-]?\s*|(?<![\w.])[x×]\s*)(\d{1,3})\b")


# For a rate per service, any count of pieces or times. Hours are left out: "Holter 24 hours" is one test.
_PIECES_COUNT = re.compile(
    r"(?<![\w.])(\d{1,3})\s*(?:nos?|units?|films?|days?|visits?|sessions?|sittings?|bottles?)\b|\bnos\.?\s*[:=\-]?\s*(\d{1,3})\b"
)


@dataclass(frozen=True)
class LineBenchmark:
    benchmark_total: Optional[float]
    quantity: Optional[float]
    basis: str  # human-readable: "₹4,500 per day × 3 days"
    reason: Optional[str] = None  # set when not benchmarked
    needs_count: bool = False  # the rate is recurring and nobody has said how many
    count_given: bool = False  # the quantity came from the person, not from the bill line


def most_possible(billing_unit: str) -> int:
    return _MOST.get(billing_unit, _MOST_COUNTED)


def count_words(billing_unit: str, count: Optional[int] = None) -> str:
    """"visit" for one or when no count is passed, "3 visits" with one."""
    singular, plural, _ = RECURRING_UNITS.get(billing_unit, ("unit", "units", ""))
    return singular if count is None else f"{count} {singular if count == 1 else plural}"


def _rupees(n: float) -> str:
    return f"₹{n:,.0f}" if float(n).is_integer() else f"₹{n:,.2f}"


def line_quantity(item_name: str, billing_unit: str) -> Optional[float]:
    """The count a bill line states for the rate's unit, or None when it states none.
    Returns 0 for an explicit zero (the caller treats it as invalid)."""
    text = (item_name or "").lower()
    if billing_unit in RECURRING_UNITS:
        words = RECURRING_UNITS[billing_unit][2]
        m = re.search(rf"(?<![\w.])(\d{{1,3}})\s*(?:{words})\b", text)
        if m:
            return float(m.group(1))
    m = _GENERIC_COUNT.search(text)
    if m:
        return float(m.group(1))
    m = _PIECES_COUNT.search(text) if billing_unit == PER_SERVICE else None
    return float(m.group(1) or m.group(2)) if m else None


def _usable_count(value: Any, unit: str) -> Optional[int]:
    return value if type(value) is int and 1 <= value <= most_possible(unit) else None


def benchmark_line(item_name: str, rate: float, billing_unit: Optional[str], given_count: Any = None) -> LineBenchmark:
    """The reference total for this bill line, or a reason it cannot be compared."""
    unit = billing_unit or PER_SERVICE
    qty = line_quantity(item_name, unit)
    if qty is not None and qty <= 0:
        return LineBenchmark(None, qty, "", "The bill line states a zero quantity.")

    if unit == PER_SERVICE:
        n = qty or 1.0
        basis = f"{_rupees(rate)} per service" + (f" × {n:g}" if qty else "")
        return LineBenchmark(round(rate * n, 2), n, basis)

    singular, plural, _ = RECURRING_UNITS.get(unit, ("unit", "units", ""))
    count_given = False
    if qty is None:
        qty = _usable_count(given_count, unit)
        count_given = qty is not None
    if qty is None:
        return LineBenchmark(
            None,
            None,
            f"{_rupees(rate)} per {singular}",
            f"The reference rate is per {singular}, and this bill line does not say how many {plural} it covers, "
            "so it was not compared.",
            needs_count=True,
        )
    basis = f"{_rupees(rate)} per {singular} × {qty:g} {singular if qty == 1 else plural}"
    return LineBenchmark(round(rate * qty, 2), qty, basis, count_given=count_given)
