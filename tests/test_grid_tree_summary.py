"""The fixed-grid summary: shares that are undefined are skipped, and the article sentences follow the rows."""
from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Dict, List

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments"))

import grid_tree_summary as g  # noqa: E402


def _rows(left_out: str) -> List[Dict[str, object]]:
    rows: List[Dict[str, object]] = []
    for other in g.OTHERS:
        for selection in ("purity", "certified"):
            for tau in ("0.7", "0.9"):
                rows.append({"against": other, "selection": selection, "tau": tau, "tables": 3, "configurations": 6,
                             "informative": 5, "coverage_partial_higher": 3, "coverage_tree_higher": 2,
                             "coverage_partial": 0.5, "coverage_tree": 0.4, "net_partial_higher": 1,
                             "net_tree_higher": 4, "net_partial": 0.1, "net_tree": 0.2,
                             "reaches_tau_partial": 0.8, "reaches_tau_tree": 0.254, "tables_left_out": left_out})
    return rows


def test_undefined_shares_are_skipped() -> None:
    assert math.isnan(g._share(""))
    assert g._share("0.25") == 0.25
    assert g._mean([0.5, float("nan"), 1.0]) == 0.75
    assert math.isnan(g._mean([float("nan")]))


def test_sentences_name_the_tables_left_out() -> None:
    english, russian = g.sentences(_rows("adult chess_krkp"))
    assert r"on 3 tables, all but \ds{adult} and \ds{chess}" in english
    assert "more than the tree on 6 of the 10 informative configurations and more than SSD++ on 6 of 10" in english
    assert r"reaches $\tau$ in at most 25\,\% of the splits" in english
    assert r"кроме \ds{adult} и \ds{chess}" in russian


def test_sentences_when_every_table_is_complete() -> None:
    english, russian = g.sentences(_rows(""))
    assert "on every table" in english and "all but" not in english
    assert "на всех таблицах" in russian
