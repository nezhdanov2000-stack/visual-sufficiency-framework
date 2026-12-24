"""Per-rule held-out check: rules are matched to held-out rows by their conditions, and the lists are nested."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments"))

import rule_holdout_check as r  # noqa: E402
from vsf.free_rules import certification_threshold, rule_candidates  # noqa: E402


def test_held_out_counts_follow_the_conditions() -> None:
    X_train = np.array([[0, 0], [0, 1], [1, 0], [1, 1]] * 5, dtype=np.int64)
    z_train = np.array([1, 1, 0, 0] * 5, dtype=np.int64)
    candidates = rule_candidates(X_train, z_train, 0.7, 1, 2, None)
    keys = {c.key for c in candidates}
    assert ((0,), (0,)) in keys  # column 0 = 0 is pure
    X_test = np.array([[0, 0], [0, 1], [0, 1], [1, 1]], dtype=np.int64)
    z_test = np.array([1, 0, 1, 1], dtype=np.int64)
    n, k = r.held_out_counts(X_test, z_test, candidates)
    by_key = {c.key: (int(a), int(b)) for c, a, b in zip(candidates, n, k)}
    assert by_key[((0,), (0,))] == (3, 2)
    assert by_key[((0, 1), (0, 1))] == (2, 1)


def test_lists_are_nested() -> None:
    rng = np.random.default_rng(0)
    X = rng.integers(0, 3, size=(400, 4)).astype(np.int64)
    z = (rng.random(400) < np.where(X[:, 0] == 0, 0.95, 0.2)).astype(np.int64)
    candidates = rule_candidates(X, z, 0.7, 1, 3, None)
    per_rule = certification_threshold(400, 0.7, 0.05)
    family = certification_threshold(400, 0.7, 0.05 / 500)
    lists = r.lists_of(candidates, per_rule, family)
    assert lists["purity"].all()
    assert not (lists["family"] & ~lists["per_rule"]).any()
    assert lists["family"].sum() < lists["per_rule"].sum() < lists["purity"].sum()
