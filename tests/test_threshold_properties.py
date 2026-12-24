"""Properties of the certification threshold that the article states in Section 4.1."""
from __future__ import annotations

import math

import numpy as np
from scipy.stats import binom

from vsf.free_rules import certification_threshold

N_MAX = 120


def _binomial_threshold(n: int, tau: float, level: float) -> int:
    """Smallest k with Pr(Bin(n, tau) >= k) <= level (n + 1 when there is none)."""
    for k in range(0, n + 1):
        if binom.sf(k - 1, n, tau) <= level:
            return k
    return n + 1


def test_threshold_is_monotone_in_the_floor() -> None:
    # monotonicity in tau is what makes the lower bound of every cell well defined
    previous = certification_threshold(N_MAX, 0.05, 1e-4)
    for tau in np.linspace(0.1, 0.95, 18):
        current = certification_threshold(N_MAX, float(tau), 1e-4)
        assert np.all(current[1:] >= previous[1:])
        previous = current


def test_first_condition_binds_only_where_one_success_would_pass() -> None:
    # for k* >= 2 the threshold is the plain binomial (Clopper-Pearson) one, unless the binomial test accepts k <= 1
    for level in (0.05, 1e-3, 1e-6):
        for tau in (0.01, 0.1, 0.3, 0.5, 0.7, 0.9):
            ours = certification_threshold(N_MAX, tau, level)
            for n in range(1, N_MAX + 1):
                plain = _binomial_threshold(n, tau, level)
                if plain >= 2:
                    assert min(int(ours[n]), n + 1) == plain, (level, tau, n)
                else:
                    assert int(ours[n]) >= math.ceil(n * tau - 1e-12) + 1
