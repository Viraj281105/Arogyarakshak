import logging
import random

import pytest

from dawacheck import checker
from dawacheck.awareness_stats import (
    AWARENESS_STATS,
    AwarenessEvent,
    AwarenessStats,
    record_benchmark_outcome,
)
from dawacheck.reference_data import NPPA_REFERENCE_DATA
from kadi.privacy.differential_privacy import PrivacyBudget, PrivacyBudgetExceeded


@pytest.fixture(autouse=True)
def _clean_global_stats():
    AWARENESS_STATS.reset()
    yield
    AWARENESS_STATS.reset()


def test_counts_per_event_and_per_ingredient():
    s = AwarenessStats()
    s.record(AwarenessEvent.GENERIC_SHOWN, "Paracetamol")
    s.record(AwarenessEvent.GENERIC_SHOWN, "paracetamol ")
    s.record(AwarenessEvent.NO_GENERIC_RECORDED, "Amoxicillin")
    s.record(AwarenessEvent.NOT_MATCHED, "should be ignored")
    snap = s.snapshot()
    assert snap["generic_shown:_all"] == 2
    assert snap["generic_shown:paracetamol"] == 2
    assert snap["no_generic_recorded:amoxicillin"] == 1
    assert snap["not_matched:_all"] == 1
    assert not any("ignored" in k for k in snap)
    assert s.delivery_rate() == pytest.approx(2 / 3, abs=1e-4)


def test_delivery_rate_is_none_before_any_match():
    s = AwarenessStats()
    s.record(AwarenessEvent.NOT_MATCHED)
    assert s.delivery_rate() is None


def _entry_with_generic():
    for key, entry in NPPA_REFERENCE_DATA.items():
        if entry.get("generic_info"):
            return key, entry
    pytest.skip("reference table records no generic alternative")


def test_benchmark_medicine_records_a_generic_shown_event_without_brand_or_price(caplog):
    key, entry = _entry_with_generic()
    with caplog.at_level(logging.INFO, logger="DawaCheck.Awareness"):
        result = checker.benchmark_medicine(key, 999.0, price_basis="per_unit")
    assert result is not None and result.generic_substitute_available
    totals = AWARENESS_STATS.totals()
    assert totals["generic_shown"] == 1
    awareness_logs = " ".join(r.getMessage() for r in caplog.records if r.name == "DawaCheck.Awareness")
    assert "999" not in awareness_logs and key not in awareness_logs


def test_unmatched_lookup_is_counted():
    assert checker.benchmark_medicine("Zzqxwvy Imaginarycillin", 10.0) is None
    assert AWARENESS_STATS.totals()["not_matched"] == 1


def test_record_benchmark_outcome_never_raises_on_odd_input():
    record_benchmark_outcome(object(), stats=AwarenessStats())  # missing attributes: swallowed


def test_private_export_noises_counts_and_spends_budget():
    s = AwarenessStats()
    for _ in range(500):
        s.record(AwarenessEvent.GENERIC_SHOWN, "paracetamol")
    budget = PrivacyBudget(1.0)
    out = s.export_private(0.5, budget=budget, rng=random.Random(1))
    assert set(out) == set(s.snapshot())
    assert abs(out["generic_shown:_all"] - 500) < 40
    assert budget.remaining == pytest.approx(0.5)
    s.export_private(0.5, budget=budget, rng=random.Random(2))
    with pytest.raises(PrivacyBudgetExceeded):
        s.export_private(0.1, budget=budget)
