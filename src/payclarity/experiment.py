"""A/B test sizing for a payments experiment (standard library only)."""

from __future__ import annotations

import math
from statistics import NormalDist


def sample_size_per_arm(baseline: float, relative_lift: float, alpha: float = 0.05, power: float = 0.8) -> int:
    """Users needed in each arm to detect ``relative_lift`` on a proportion (two-sided test).

    Example: baseline abandonment of 0.40 and a 15% relative reduction -> 0.34.
    """
    if not 0 < baseline < 1:
        raise ValueError("baseline must be between 0 and 1")
    p1 = baseline
    p2 = baseline * (1 - relative_lift)
    if not 0 < p2 < 1 or p1 == p2:
        raise ValueError("lift gives an invalid treatment rate")
    z_a = NormalDist().inv_cdf(1 - alpha / 2)
    z_b = NormalDist().inv_cdf(power)
    p_bar = (p1 + p2) / 2
    num = (z_a * math.sqrt(2 * p_bar * (1 - p_bar)) + z_b * math.sqrt(p1 * (1 - p1) + p2 * (1 - p2))) ** 2
    return math.ceil(num / (p1 - p2) ** 2)


def weeks_to_run(n_per_arm: int, eligible_per_week: int, arms: int = 2) -> int:
    """How many weeks of eligible traffic the test needs."""
    if eligible_per_week <= 0:
        raise ValueError("eligible_per_week must be positive")
    return math.ceil(n_per_arm * arms / eligible_per_week)
