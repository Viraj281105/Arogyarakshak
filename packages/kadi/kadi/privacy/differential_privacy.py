"""
Differential-privacy noise for aggregate statistics exports (#93).

Adds noise to COUNTS before they leave the system, so a published aggregate (for
example "how many DawaCheck lookups showed a generic alternative for paracetamol")
reveals little about whether any one case contributed to it.

Mechanism: the two-sided geometric mechanism (the discrete Laplace distribution). It
gives epsilon-differential privacy for integer counts with sensitivity Δ, and, being
integer-valued, avoids the floating-point attacks known against naive continuous
Laplace sampling (Mironov, 2012).

Standard library only, as every module in ``kadi.privacy`` must be (ADR-027).

What the caller must get right — the guarantee is only as good as these:
* ``sensitivity`` is the most any ONE person/case can change a single count. If one case
  can add 5 events to a counter, pass 5 (or cap contributions at 1 before counting).
* Each export spends epsilon. Use ``PrivacyBudget`` to stop repeated exports of the same
  data from adding up to a weak guarantee.
* For a histogram where each case falls in at most one bucket, one epsilon covers the
  whole histogram (parallel composition); otherwise the costs add up.
"""

from __future__ import annotations

import math
import random
from typing import Dict, Mapping, Optional


class PrivacyBudgetExceeded(RuntimeError):
    """Raised when an export would spend more epsilon than the budget has left."""


def _check_epsilon(epsilon: float) -> None:
    if not (isinstance(epsilon, (int, float)) and math.isfinite(epsilon) and epsilon > 0):
        raise ValueError(f"epsilon must be a finite positive number, got {epsilon!r}")


def _check_sensitivity(sensitivity: int) -> None:
    if not (isinstance(sensitivity, int) and sensitivity >= 1):
        raise ValueError(f"sensitivity must be a positive integer, got {sensitivity!r}")


def _geometric(alpha: float, rng: random.Random) -> int:
    """Number of failures before the first success, success probability 1 - alpha."""
    u = 1.0 - rng.random()  # in (0, 1]
    return int(math.floor(math.log(u) / math.log(alpha)))


def discrete_laplace_noise(epsilon: float, sensitivity: int = 1, rng: Optional[random.Random] = None) -> int:
    """One draw from the two-sided geometric distribution with alpha = exp(-epsilon/Δ).

    ``rng`` defaults to ``random.SystemRandom()`` (OS entropy). Pass a seeded
    ``random.Random`` only in tests: a predictable generator voids the guarantee.
    """
    _check_epsilon(epsilon)
    _check_sensitivity(sensitivity)
    rng = rng or random.SystemRandom()
    alpha = math.exp(-epsilon / sensitivity)
    return _geometric(alpha, rng) - _geometric(alpha, rng)


def noise_scale(epsilon: float, sensitivity: int = 1) -> float:
    """Standard deviation of the added noise, for reporting how noisy an export is."""
    _check_epsilon(epsilon)
    _check_sensitivity(sensitivity)
    alpha = math.exp(-epsilon / sensitivity)
    return math.sqrt(2 * alpha) / (1 - alpha)


def privatize_count(
    true_count: int,
    epsilon: float,
    sensitivity: int = 1,
    rng: Optional[random.Random] = None,
    clamp_non_negative: bool = True,
) -> int:
    """``true_count`` plus discrete Laplace noise.

    Clamping a negative result to 0 is post-processing, so it does not weaken the
    guarantee; it does bias very small counts upwards.
    """
    if not isinstance(true_count, int) or true_count < 0:
        raise ValueError(f"true_count must be a non-negative integer, got {true_count!r}")
    noisy = true_count + discrete_laplace_noise(epsilon, sensitivity, rng)
    return max(noisy, 0) if clamp_non_negative else noisy


def privatize_counts(
    counts: Mapping[str, int],
    epsilon: float,
    sensitivity: int = 1,
    rng: Optional[random.Random] = None,
    suppress_below: int = 0,
) -> Dict[str, int]:
    """Noises every count in ``counts`` independently with the same epsilon.

    The keys must come from a fixed, public list (e.g. reference formulations), never
    from user data: a key that only exists because some case produced it leaks that
    case regardless of the noise. Noisy counts below ``suppress_below`` are dropped
    (post-processing, so still private).
    """
    rng = rng or random.SystemRandom()
    noisy: Dict[str, int] = {}
    for key in sorted(counts):  # fixed order, so a seeded rng is reproducible
        value = privatize_count(counts[key], epsilon, sensitivity, rng)
        if value >= suppress_below:
            noisy[key] = value
    return noisy


class PrivacyBudget:
    """Tracks the total epsilon spent on releases of one dataset."""

    def __init__(self, total_epsilon: float) -> None:
        _check_epsilon(total_epsilon)
        self.total_epsilon = float(total_epsilon)
        self.spent = 0.0

    @property
    def remaining(self) -> float:
        return max(self.total_epsilon - self.spent, 0.0)

    def spend(self, epsilon: float) -> None:
        _check_epsilon(epsilon)
        if self.spent + epsilon > self.total_epsilon + 1e-12:
            raise PrivacyBudgetExceeded(
                f"Spending {epsilon} would exceed the budget ({self.remaining:.4f} of {self.total_epsilon} left)"
            )
        self.spent += epsilon
