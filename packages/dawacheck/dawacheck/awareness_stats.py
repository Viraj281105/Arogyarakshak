"""
DawaCheck — generic-medicine awareness delivery statistics (#91).

Counts how often a DawaCheck lookup told the patient where to ask for a generic,
so the team can report how much awareness the module delivers. Aggregate counts only:

* no brand name as typed, price, case id, user id or timestamp is stored or logged —
  only the event type and the reference formulation's active ingredient, which comes
  from the fixed NPPA reference table, never from user input;
* counts live in process memory (zero retention, in line with the BYOD rule) and reset
  on restart; ``snapshot`` is for internal monitoring;
* anything published outside the team goes through ``export_private``, which adds
  differential-privacy noise (#93, ``kadi.privacy.differential_privacy``).
"""

from __future__ import annotations

import logging
import random
import threading
from collections import Counter
from enum import Enum
from typing import Dict, Optional

from kadi.privacy.differential_privacy import PrivacyBudget, privatize_counts

logger = logging.getLogger("DawaCheck.Awareness")

_ALL = "_all"


class AwarenessEvent(str, Enum):
    GENERIC_SHOWN = "generic_shown"  # matched, and the answer said where to ask for a generic (ADR-081)
    NO_GENERIC_RECORDED = "no_generic_recorded"  # matched, but the answer said nothing about generics
    NOT_MATCHED = "not_matched"  # no reference entry, so nothing could be shown


class AwarenessStats:
    """Thread-safe, in-memory aggregate counters."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._counts: Counter = Counter()

    def record(self, event: AwarenessEvent, active_ingredient: Optional[str] = None) -> None:
        keys = [f"{event.value}:{_ALL}"]
        if active_ingredient and event is not AwarenessEvent.NOT_MATCHED:
            keys.append(f"{event.value}:{active_ingredient.strip().lower()}")
        with self._lock:
            for key in keys:
                self._counts[key] += 1
        logger.info("[DawaCheck] awareness event=%s", event.value)

    def snapshot(self) -> Dict[str, int]:
        with self._lock:
            return dict(self._counts)

    def totals(self) -> Dict[str, int]:
        """Per-event totals plus the delivery rate among matched lookups."""
        snap = self.snapshot()
        out = {e.value: snap.get(f"{e.value}:{_ALL}", 0) for e in AwarenessEvent}
        return out

    def delivery_rate(self) -> Optional[float]:
        """Share of matched lookups that showed a generic; None before any matched lookup."""
        t = self.totals()
        matched = t[AwarenessEvent.GENERIC_SHOWN.value] + t[AwarenessEvent.NO_GENERIC_RECORDED.value]
        return round(t[AwarenessEvent.GENERIC_SHOWN.value] / matched, 4) if matched else None

    def export_private(
        self,
        epsilon: float,
        budget: Optional[PrivacyBudget] = None,
        sensitivity: int = 1,
        suppress_below: int = 0,
        rng: Optional[random.Random] = None,
    ) -> Dict[str, int]:
        """Noisy copy of the counters for publication.

        ``sensitivity`` must bound how many events one case can add to any single
        counter; the default of 1 is only right if each case is counted once.
        """
        if budget is not None:
            budget.spend(epsilon)
        return privatize_counts(self.snapshot(), epsilon, sensitivity, rng=rng, suppress_below=suppress_below)

    def reset(self) -> None:
        with self._lock:
            self._counts.clear()


# Process-wide counters used by dawacheck.checker.benchmark_medicine.
AWARENESS_STATS = AwarenessStats()


def record_benchmark_outcome(benchmark, stats: AwarenessStats = AWARENESS_STATS) -> None:
    """Records one ``benchmark_medicine`` result (a MedicineBenchmark or None).

    Never raises: statistics must not break a price check.
    """
    try:
        if benchmark is None:
            stats.record(AwarenessEvent.NOT_MATCHED)
        elif benchmark.generic_substitute_store_info:
            stats.record(AwarenessEvent.GENERIC_SHOWN, benchmark.active_ingredient)
        else:
            stats.record(AwarenessEvent.NO_GENERIC_RECORDED, benchmark.active_ingredient)
    except Exception:  # pragma: no cover - defensive
        logger.exception("[DawaCheck] failed to record awareness statistics")
