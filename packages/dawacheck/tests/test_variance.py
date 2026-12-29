import math
import statistics

import pytest

from dawacheck.reference_data import max_price_with_gst
from dawacheck.reference_table import current_table
from dawacheck.variance import RunningPriceStats, price_variance_stats, variance_for_formulation


def test_basic_statistics_match_hand_computed_values():
    s = price_variance_stats([2.0, 4.0, 4.0, 4.0, 5.0, 5.0, 7.0, 9.0])
    assert s.count == 8
    assert s.mean == 5.0
    assert s.median == 4.5
    assert s.minimum == 2.0 and s.maximum == 9.0
    assert s.std_dev == pytest.approx(statistics.stdev([2, 4, 4, 4, 5, 5, 7, 9]), abs=1e-4)
    assert s.coefficient_of_variation == pytest.approx(s.std_dev / 5.0, abs=1e-4)


def test_single_price_has_no_spread_fields():
    s = price_variance_stats([3.5])
    assert s.std_dev is None and s.coefficient_of_variation is None
    assert s.q1 is None and s.iqr is None and s.outlier_indices == []


def test_tukey_outlier_is_reported_by_position():
    s = price_variance_stats([2.0, 2.1, 2.0, 2.2, 2.1, 9.5])
    assert s.outlier_indices == [5]


def test_ceiling_comparison_uses_gst_allowance():
    ceiling = 2.0
    threshold = max_price_with_gst(ceiling)  # 2.10
    s = price_variance_stats([2.0, 2.1, 2.11, 3.0], ceiling_per_unit=ceiling)
    assert s.max_price_with_gst == threshold
    # 2.10 is within ceiling + GST; 2.11 and 3.0 are above it.
    assert s.share_above_ceiling_with_gst == 0.5
    assert s.mean_deviation_from_ceiling_pct == pytest.approx((2.3025 - 2.0) / 2.0 * 100, abs=0.01)


@pytest.mark.parametrize("bad", [[], [0.0], [-1.0], [float("nan")], [float("inf")]])
def test_invalid_inputs_raise_instead_of_being_dropped(bad):
    with pytest.raises(ValueError):
        price_variance_stats(bad)


def test_variance_for_formulation_reads_the_reference_ceiling():
    row = current_table().rows[0]
    key, ceiling = row.key, float(row.price)
    s = variance_for_formulation(key, [ceiling, ceiling * 2])
    assert s.formulation == key
    assert s.ceiling_per_unit == pytest.approx(ceiling, abs=1e-4)


def test_unknown_formulation_is_not_guessed():
    with pytest.raises(KeyError):
        variance_for_formulation("not a real formulation", [1.0])


def test_running_stats_agree_with_batch_statistics():
    prices = [1.2, 1.5, 1.1, 2.4, 1.9, 1.3]
    running = RunningPriceStats(ceiling_per_unit=1.5)
    for p in prices:
        running.add(p)
    assert running.count == 6
    assert running.mean == pytest.approx(statistics.fmean(prices))
    assert running.std_dev == pytest.approx(statistics.stdev(prices))
    assert running.minimum == 1.1 and running.maximum == 2.4
    assert running.above_ceiling_with_gst == sum(p > max_price_with_gst(1.5) for p in prices)


def test_merging_two_accumulators_equals_one_over_all_prices():
    a_prices, b_prices = [1.0, 2.0, 3.0], [10.0, 11.0]
    a, b = RunningPriceStats(), RunningPriceStats()
    for p in a_prices:
        a.add(p)
    for p in b_prices:
        b.add(p)
    a.merge(b)
    allp = a_prices + b_prices
    assert a.count == 5
    assert a.mean == pytest.approx(statistics.fmean(allp))
    assert a.variance == pytest.approx(statistics.variance(allp))
    assert a.minimum == 1.0 and a.maximum == 11.0


def test_merge_into_empty_accumulator():
    a, b = RunningPriceStats(), RunningPriceStats()
    b.add(4.0)
    b.add(6.0)
    a.merge(b)
    assert a.count == 2 and a.mean == 5.0 and math.isclose(a.variance, 2.0)


def test_running_stats_empty_and_invalid():
    r = RunningPriceStats()
    assert r.mean is None and r.variance is None and r.std_dev is None
    with pytest.raises(ValueError):
        r.add(-3)
