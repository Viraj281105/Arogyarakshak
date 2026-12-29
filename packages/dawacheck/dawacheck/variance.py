"""
DawaCheck — pricing variance statistics (#76).

Summarises how the per-unit prices billed for one formulation spread around each other
and around its NPPA ceiling. Two entry points:

* ``price_variance_stats`` — a one-shot summary of a list of observed per-unit prices.
* ``RunningPriceStats`` — the same mean/variance kept up to date one observation at a
  time (Welford's algorithm), for the "real-time" case where prices arrive as bills are
  checked and the whole history should not be kept.

Inputs must already be PER DOSAGE UNIT (one tablet, capsule or vial), the same basis as
the NPPA ceiling: convert pack or line totals with ``dawacheck.price_basis`` first.
Nothing here guesses a unit or a ceiling.
"""

from __future__ import annotations

import math
import statistics
from typing import Iterable, List, Optional, Sequence

from pydantic import BaseModel, Field

from dawacheck.reference_data import max_price_with_gst
from dawacheck.reference_table import current_table


def _validate_prices(prices: Iterable[float]) -> List[float]:
    cleaned: List[float] = []
    for p in prices:
        value = float(p)
        if not math.isfinite(value) or value <= 0:
            raise ValueError(f"Per-unit prices must be finite and positive, got {p!r}")
        cleaned.append(value)
    return cleaned


class PriceVarianceStats(BaseModel):
    formulation: str = Field("", description="Reference key the prices belong to, if known.")
    count: int
    mean: float
    median: float
    minimum: float
    maximum: float
    std_dev: Optional[float] = Field(None, description="Sample standard deviation; None for fewer than 2 prices.")
    coefficient_of_variation: Optional[float] = Field(None, description="std_dev / mean; None when std_dev is None.")
    q1: Optional[float] = Field(None, description="First quartile; None for fewer than 4 prices.")
    q3: Optional[float] = Field(None, description="Third quartile; None for fewer than 4 prices.")
    iqr: Optional[float] = None
    outlier_indices: List[int] = Field(
        default_factory=list,
        description="Positions (in the input order) outside the Tukey fences Q1 - 1.5*IQR and Q3 + 1.5*IQR.",
    )
    ceiling_per_unit: Optional[float] = None
    max_price_with_gst: Optional[float] = None
    mean_deviation_from_ceiling_pct: Optional[float] = Field(
        None, description="(mean - ceiling) / ceiling * 100, against the pre-tax ceiling."
    )
    share_above_ceiling_with_gst: Optional[float] = Field(
        None,
        description="Fraction of prices above the ceiling plus the GST allowance — the same "
        "threshold DawaCheck uses before calling a single price overcharged.",
    )


def price_variance_stats(
    unit_prices: Sequence[float],
    ceiling_per_unit: Optional[float] = None,
    formulation: str = "",
) -> PriceVarianceStats:
    """Summary statistics for observed per-unit prices of one formulation.

    Raises ValueError on an empty list or on a non-finite / non-positive price, rather
    than silently dropping it.
    """
    prices = _validate_prices(unit_prices)
    if not prices:
        raise ValueError("At least one price is needed")

    n = len(prices)
    mean = statistics.fmean(prices)
    std_dev = statistics.stdev(prices) if n >= 2 else None
    cv = (std_dev / mean) if std_dev is not None else None

    q1 = q3 = iqr = None
    outliers: List[int] = []
    if n >= 4:
        q1, _, q3 = statistics.quantiles(prices, n=4, method="inclusive")
        iqr = q3 - q1
        low, high = q1 - 1.5 * iqr, q3 + 1.5 * iqr
        outliers = [i for i, p in enumerate(prices) if p < low or p > high]

    ceiling_fields = {}
    if ceiling_per_unit is not None:
        if not math.isfinite(ceiling_per_unit) or ceiling_per_unit <= 0:
            raise ValueError(f"Ceiling must be finite and positive, got {ceiling_per_unit!r}")
        threshold = max_price_with_gst(ceiling_per_unit)
        ceiling_fields = {
            "ceiling_per_unit": round(ceiling_per_unit, 4),
            "max_price_with_gst": threshold,
            "mean_deviation_from_ceiling_pct": round((mean - ceiling_per_unit) / ceiling_per_unit * 100, 2),
            "share_above_ceiling_with_gst": round(sum(p > threshold for p in prices) / n, 4),
        }

    def r(x: Optional[float]) -> Optional[float]:
        return None if x is None else round(x, 4)

    return PriceVarianceStats(
        formulation=formulation,
        count=n,
        mean=round(mean, 4),
        median=round(statistics.median(prices), 4),
        minimum=round(min(prices), 4),
        maximum=round(max(prices), 4),
        std_dev=r(std_dev),
        coefficient_of_variation=r(cv),
        q1=r(q1),
        q3=r(q3),
        iqr=r(iqr),
        outlier_indices=outliers,
        **ceiling_fields,
    )


def variance_for_formulation(reference_key: str, unit_prices: Sequence[float]) -> PriceVarianceStats:
    """``price_variance_stats`` against the ceiling of one row of the list ("S.O. 1575(E) no. 569").

    Raises KeyError for a key that is not in the list — a formulation
    with no notified ceiling is not compared with anything.
    """
    ceiling = {row.key: row.price for row in current_table().rows}[reference_key]
    return price_variance_stats(unit_prices, ceiling_per_unit=float(ceiling), formulation=reference_key)


class RunningPriceStats:
    """Streaming count / mean / variance / min / max for one formulation (Welford).

    Keeps O(1) state, so prices can be added as each bill is checked without storing
    them. Median and quartiles need the full list and are only in ``price_variance_stats``.
    """

    def __init__(self, ceiling_per_unit: Optional[float] = None) -> None:
        self.ceiling_per_unit = ceiling_per_unit
        self.count = 0
        self._mean = 0.0
        self._m2 = 0.0
        self.minimum: Optional[float] = None
        self.maximum: Optional[float] = None
        self.above_ceiling_with_gst = 0

    def add(self, unit_price: float) -> None:
        (price,) = _validate_prices([unit_price])
        self.count += 1
        delta = price - self._mean
        self._mean += delta / self.count
        self._m2 += delta * (price - self._mean)
        self.minimum = price if self.minimum is None else min(self.minimum, price)
        self.maximum = price if self.maximum is None else max(self.maximum, price)
        if self.ceiling_per_unit is not None and price > max_price_with_gst(self.ceiling_per_unit):
            self.above_ceiling_with_gst += 1

    def merge(self, other: "RunningPriceStats") -> None:
        """Combines another accumulator (e.g. from a second worker) into this one."""
        if other.count == 0:
            return
        if self.count == 0:
            self.__dict__.update({k: v for k, v in other.__dict__.items() if k != "ceiling_per_unit"})
            return
        total = self.count + other.count
        delta = other._mean - self._mean
        self._m2 += other._m2 + delta * delta * self.count * other.count / total
        self._mean += delta * other.count / total
        self.count = total
        self.minimum = min(self.minimum, other.minimum)  # type: ignore[type-var]
        self.maximum = max(self.maximum, other.maximum)  # type: ignore[type-var]
        self.above_ceiling_with_gst += other.above_ceiling_with_gst

    @property
    def mean(self) -> Optional[float]:
        return self._mean if self.count else None

    @property
    def variance(self) -> Optional[float]:
        """Sample variance; None for fewer than 2 prices."""
        return self._m2 / (self.count - 1) if self.count >= 2 else None

    @property
    def std_dev(self) -> Optional[float]:
        v = self.variance
        return math.sqrt(v) if v is not None else None
