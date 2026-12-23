"""Level-weighted family certificate (`vsf.weighted`)."""
from __future__ import annotations

import itertools

import numpy as np

from vsf.avr import _prepare_search, family_cell_count
from vsf.centers import CenterSpec
from vsf.weighted import family_levels, row_set_key


def _factory(X: np.ndarray, Z: np.ndarray):
    prep = _prepare_search(X, Z, None, "1", CenterSpec(tau=0.999, min_samples=1), "presence")
    assert prep is not None
    return prep[0]


def _table(seed: int = 0, n: int = 300, features: int = 5, levels: int = 3):
    rng = np.random.default_rng(seed)
    X = rng.integers(0, levels, size=(n, features)).astype(str)
    Z = np.where(rng.random(n) < 0.4, "1", "0")
    return X, Z


def test_levels_partition_the_family() -> None:
    X, Z = _table()
    factory = _factory(X, Z)
    family = family_levels(factory, 3)
    assert family.total == family_cell_count(factory, 3)
    assert family.counts[0] == 0
    assert len(family.level_of) == family.total


def test_level_is_the_shortest_description() -> None:
    X, Z = _table(seed=1, n=200, features=4)
    # column 3 copies column 0, so its cells have level 1 and add no row set
    X[:, 3] = X[:, 0]
    factory = _factory(X, Z)
    family = family_levels(factory, 2)
    raw = factory._raw
    brute: dict = {}
    for d in (1, 2):
        for combo in itertools.combinations(range(raw.shape[1]), d):
            cells: dict = {}
            for row, values in enumerate(map(tuple, raw[:, combo].tolist())):
                cells.setdefault(values, []).append(row)
            for rows in cells.values():
                brute.setdefault(frozenset(rows), d)
    assert family.total == len(brute)
    for rows, level in brute.items():
        assert family.level(np.array(sorted(rows))) == level


def test_weights_sum_to_alpha() -> None:
    X, Z = _table(seed=2)
    family = family_levels(_factory(X, Z), 3)
    alphas = family.alpha_of_level(0.05)
    assert np.isclose(float((alphas * family.counts).sum()), 0.05)
    # a one-column cell is tested at a larger share than under the uniform split
    assert alphas[1] > 0.05 / family.total


def test_row_set_key_ignores_order() -> None:
    X, Z = _table(seed=3)
    family = family_levels(_factory(X, Z), 2)
    rows = np.array([5, 1, 9])
    assert row_set_key(rows, family.w1, family.w2) == row_set_key(rows[::-1], family.w1, family.w2)
