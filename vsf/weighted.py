"""
Level-weighted family certificate.

The family certificate of `vsf.selective` tests every one of the T distinct
row sets of the search at alpha / T. A union bound does not need equal
shares: for any weights w_c >= 0 with sum_c w_c <= 1 that are fixed without
the target, testing cell c at alpha * w_c keeps the family-wise guarantee
(weighted Bonferroni), and with the threshold of
`vsf.centers.min_successes_to_certify_heterogeneous` it stays simultaneous in
tau for the same reason as Theorem 1 of the paper.

The weights used here follow the length of the shortest description:

    level(c)  the fewest columns of a combination of the search whose
              (search or uncoarsened) partition has c as a cell;
    T_l       the number of distinct row sets of level l;
    w_c       1 / (L * T_level(c)),  L the number of levels with T_l > 0.

Every level receives alpha / L. The levels and their counts are functions of
the feature columns only. Short descriptions are few, so they are tested at a
much larger share than alpha / T; a cell of the deepest level pays at most a
factor L (alpha / (L * T_L) against alpha / T, and T_L <= T).

Row sets are identified by the 128-bit additive fingerprint of
`vsf.avr._CandidateFactory.family_cell_sizes`, with the same fixed weights.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Tuple

import numpy as np

from .avr import _FINGERPRINT_SEED, _CandidateFactory, _cell_fingerprints

__all__ = ["LevelFamily", "family_levels", "row_set_key"]

Key = Tuple[int, int, int]


def _weights(n_rows: int) -> Tuple[np.ndarray, np.ndarray]:
    rng = np.random.default_rng(_FINGERPRINT_SEED)
    top = np.iinfo(np.uint64).max
    w1 = rng.integers(0, top, size=n_rows, dtype=np.uint64, endpoint=True)
    w2 = rng.integers(0, top, size=n_rows, dtype=np.uint64, endpoint=True)
    return w1, w2


def row_set_key(rows: np.ndarray, w1: np.ndarray, w2: np.ndarray) -> Key:
    """(size, h1, h2) of one row set, comparable with the keys of `LevelFamily`."""
    rows = np.asarray(rows, dtype=np.int64)
    with np.errstate(over="ignore"):
        h1 = int(np.add.reduce(w1[rows], dtype=np.uint64)) if rows.size else 0
        h2 = int(np.add.reduce(w2[rows], dtype=np.uint64)) if rows.size else 0
    return int(rows.size), h1, h2


@dataclass(frozen=True)
class LevelFamily:
    """
    The family of a search over d <= max_d, split by level.

    `level_of` maps the fingerprint of every distinct row set to its level;
    `counts[l]` is T_l for l = 0 .. max_d (`counts[0]` is 0).
    """

    level_of: Dict[Key, int]
    counts: np.ndarray
    w1: np.ndarray
    w2: np.ndarray

    @property
    def total(self) -> int:
        """T, the number of distinct row sets (the family of the uniform certificate)."""
        return int(self.counts.sum())

    @property
    def n_levels(self) -> int:
        """L, the number of levels that hold at least one row set."""
        return int(np.count_nonzero(self.counts))

    def alpha_of_level(self, alpha: float) -> np.ndarray:
        """Per level l, the level at which its cells are tested: alpha / (L * T_l); 0 for an empty level."""
        out = np.zeros(self.counts.shape[0], dtype=np.float64)
        live = self.counts > 0
        if live.any():
            out[live] = alpha / (self.n_levels * self.counts[live].astype(np.float64))
        return out

    def level(self, rows: np.ndarray) -> int:
        """The level of the row set `rows`; KeyError when it is not in the family."""
        return self.level_of[row_set_key(rows, self.w1, self.w2)]


def family_levels(factory: _CandidateFactory, max_d: int) -> LevelFamily:
    """
    Walk the family of the search over d <= max_d on a fresh copy of
    `factory` and record, for every distinct row set, the smallest number of
    columns of a combination that has it as a cell. The enumeration is in
    increasing d, so the first combination that shows a row set fixes its
    level.
    """
    fresh = _CandidateFactory(
        factory._raw, factory.bin_counts, factory.n_samples,
        ordered=factory.ordered, determined_by=factory.determined_by,
    )
    n = fresh.n_samples
    w1, w2 = _weights(n)
    level_of: Dict[Key, int] = {}
    counts = np.zeros(max_d + 1, dtype=np.int64)
    if n == 0:
        return LevelFamily(level_of, counts, w1, w2)

    def add(codes: np.ndarray, n_cells: int, level: int) -> None:
        if not n_cells:
            return
        prints = _cell_fingerprints(codes, n_cells, w1, w2)
        for size, h1, h2 in zip(prints["size"].tolist(), prints["h1"].tolist(), prints["h2"].tolist()):
            key = (size, h1, h2)
            if key not in level_of:
                level_of[key] = level
                counts[level] += 1

    for combo, codes, n_cells in fresh.iter_candidates(max_d):
        add(codes, n_cells, len(combo))
        if fresh.last_coarsened and fresh.last_raw_codes is not None:
            add(fresh.last_raw_codes, fresh.last_raw_cells, len(combo))
    return LevelFamily(level_of, counts, w1, w2)
