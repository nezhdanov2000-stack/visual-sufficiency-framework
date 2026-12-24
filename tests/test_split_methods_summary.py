"""Family certificate against split-certified methods: only configurations with a non-empty family certificate count."""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Dict

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments"))

import split_methods_summary as s  # noqa: E402


def _row(cov_partial: str, **others: str) -> Dict[str, str]:
    row = {"cov_partial": cov_partial, "net_partial": "0.2", "purity_ok_partial": "1.0"}
    for name in ("tree_opt", "ssdpp", "tree"):
        row[f"cov_{name}"] = others.get(name, "0.1")
        row[f"net_{name}"] = "0.1"
    row["purity_ok_tree_opt"] = "1.0"
    row["purity_ok_ssdpp"] = "0.5"
    return row


def test_counts_and_empty_configurations() -> None:
    family = {("a", "y", "0.7"): _row("0.40"), ("b", "y", "0.7"): _row("0.30"), ("c", "y", "0.7"): _row("0.0")}
    split = {("a", "y", "0.7"): _row("0.1", tree_opt="0.30", ssdpp="0.402"),
             ("b", "y", "0.7"): _row("0.1", tree_opt="0.50", ssdpp=""),
             ("c", "y", "0.7"): _row("0.1", tree_opt="0.90")}
    rows = {r["against"]: r for r in s.summarise(family, split)}
    assert rows["tree_opt"]["configurations"] == 2  # the empty family certificate on "c" is left out
    assert (rows["tree_opt"]["family_higher"], rows["tree_opt"]["split_higher"]) == (1, 1)
    assert rows["ssdpp"]["configurations"] == 1 and rows["ssdpp"]["equal"] == 1  # not run on "b"; 0.2 points is a tie
    assert rows["tree"]["reaches_tau_split_other"] == ""  # no such column for CART


def test_table_lists_only_certified_configurations() -> None:
    family = {("a_b", "y", "0.7"): _row("0.40"), ("c", "y", "0.7"): _row("0.0")}
    split = {k: _row("0.1") for k in family}
    text = s.table(family, split)
    assert r"a\_b & 0.7 & 40 & 10 & 10 & 10\\" in text
    assert "\nc &" not in text
