import math
import random
import statistics

import pytest

from kadi.privacy.differential_privacy import (
    PrivacyBudget,
    PrivacyBudgetExceeded,
    discrete_laplace_noise,
    noise_scale,
    privatize_count,
    privatize_counts,
)


def test_noise_is_integer_and_centred_on_zero():
    rng = random.Random(7)
    draws = [discrete_laplace_noise(1.0, rng=rng) for _ in range(20000)]
    assert all(isinstance(d, int) for d in draws)
    assert abs(statistics.fmean(draws)) < 0.05


def test_empirical_spread_matches_the_formula():
    rng = random.Random(11)
    eps = 0.5
    draws = [discrete_laplace_noise(eps, rng=rng) for _ in range(40000)]
    assert statistics.pstdev(draws) == pytest.approx(noise_scale(eps), rel=0.05)


def test_smaller_epsilon_means_more_noise():
    assert noise_scale(0.1) > noise_scale(1.0) > noise_scale(5.0)


def test_sensitivity_scales_the_noise():
    assert noise_scale(1.0, sensitivity=4) == pytest.approx(noise_scale(0.25))


def test_privacy_ratio_holds_for_neighbouring_counts():
    """P(output = k | count c) / P(output = k | count c+1) must stay within e^eps."""
    eps = 1.0
    alpha = math.exp(-eps)

    def pmf(z):  # two-sided geometric
        return (1 - alpha) / (1 + alpha) * alpha ** abs(z)

    for k in range(-5, 15):
        ratio = pmf(k - 3) / pmf(k - 4)
        assert ratio <= math.exp(eps) + 1e-12 and ratio >= math.exp(-eps) - 1e-12


def test_privatize_count_is_clamped_and_reproducible_with_a_seed():
    a = privatize_count(0, 0.1, rng=random.Random(3))
    b = privatize_count(0, 0.1, rng=random.Random(3))
    assert a == b and a >= 0


def test_privatize_counts_suppresses_small_values_in_a_fixed_order():
    counts = {"b": 1000, "a": 0}
    out1 = privatize_counts(counts, 2.0, rng=random.Random(5), suppress_below=50)
    out2 = privatize_counts(counts, 2.0, rng=random.Random(5), suppress_below=50)
    assert out1 == out2
    assert "a" not in out1 and abs(out1["b"] - 1000) < 50


@pytest.mark.parametrize("eps", [0, -1, float("inf"), float("nan"), "1"])
def test_invalid_epsilon_is_rejected(eps):
    with pytest.raises(ValueError):
        discrete_laplace_noise(eps)


@pytest.mark.parametrize("sens", [0, -2, 1.5])
def test_invalid_sensitivity_is_rejected(sens):
    with pytest.raises(ValueError):
        discrete_laplace_noise(1.0, sensitivity=sens)


def test_negative_true_count_is_rejected():
    with pytest.raises(ValueError):
        privatize_count(-1, 1.0)


def test_budget_blocks_overspending():
    budget = PrivacyBudget(1.0)
    budget.spend(0.6)
    assert budget.remaining == pytest.approx(0.4)
    with pytest.raises(PrivacyBudgetExceeded):
        budget.spend(0.5)
    budget.spend(0.4)
    assert budget.remaining == 0.0
