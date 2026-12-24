"""
The family certificate against trees and rule lists certified by a holdout split.

Under certified selection the threshold alpha / T is a certificate for the
grid and rule methods and only a filter for the trees and SSD++. The
exploratory/holdout split (`baselines.run_split`, selection "split") is a
valid certificate for every method. This script reads
`results/pairwise_partial.csv` and compares, at B = 32 and on the
configurations where the family certificate of partial centres is non-empty,
the held-out coverage of partial centres under the family certificate with
that of the optimal tree, SSD++ and CART certified by the split.

Deterministic: it only aggregates stored results.

    python experiments/split_methods_summary.py
    (writes experiments/results/split_methods_summary.csv and paper/tables/split_methods.tex)
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path
from typing import Dict, List, Tuple

RESULTS = Path(__file__).resolve().parent / "results"
SOURCE = RESULTS / "pairwise_partial.csv"
OUT = RESULTS / "split_methods_summary.csv"
TABLE = Path(__file__).resolve().parents[1] / "paper" / "tables" / "split_methods.tex"
BUDGET = "32"
OTHERS: Tuple[Tuple[str, str], ...] = (("tree_opt", "optimal tree"), ("ssdpp", "SSD++"), ("tree", "CART"))
FIELDS = ("against", "configurations", "family_higher", "equal", "split_higher", "coverage_family_partial",
          "coverage_split_other", "net_family_partial", "net_split_other", "reaches_tau_family_partial",
          "reaches_tau_split_other")
Key = Tuple[str, str, str]


def read_rows() -> Tuple[Dict[Key, Dict[str, str]], Dict[Key, Dict[str, str]]]:
    """(configuration -> row) under the family certificate and under the split, at B = 32."""
    family: Dict[Key, Dict[str, str]] = {}
    split: Dict[Key, Dict[str, str]] = {}
    with SOURCE.open(newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if row["budget"] != BUDGET:
                continue
            key = (row["dataset"], row["positive"], row["tau"])
            if row["selection"] == "certified":
                family[key] = row
            elif row["selection"] == "split":
                split[key] = row
    return family, split


def _value(text: str) -> float:
    return float(text) if text.strip() else 0.0


def summarise(family: Dict[Key, Dict[str, str]], split: Dict[Key, Dict[str, str]]) -> List[Dict[str, object]]:
    rows: List[Dict[str, object]] = []
    for other, _ in OTHERS:
        keys = sorted(k for k, r in family.items()
                      if _value(r["cov_partial"]) > 0 and k in split and split[k][f"cov_{other}"].strip())
        n = max(1, len(keys))
        pairs = [(_value(family[k]["cov_partial"]), _value(split[k][f"cov_{other}"])) for k in keys]
        rows.append({
            "against": other, "configurations": len(keys),
            "family_higher": sum(1 for a, b in pairs if a > b + 0.005),
            "equal": sum(1 for a, b in pairs if abs(a - b) <= 0.005),
            "split_higher": sum(1 for a, b in pairs if b > a + 0.005),
            "coverage_family_partial": round(sum(a for a, _ in pairs) / n, 4),
            "coverage_split_other": round(sum(b for _, b in pairs) / n, 4),
            "net_family_partial": round(sum(_value(family[k]["net_partial"]) for k in keys) / n, 4),
            "net_split_other": round(sum(_value(split[k][f"net_{other}"]) for k in keys) / n, 4),
            "reaches_tau_family_partial": round(sum(_value(family[k]["purity_ok_partial"]) for k in keys) / n, 4),
            # CART has no such column in the source file: left empty, not zero
            "reaches_tau_split_other": (round(sum(_value(split[k][f"purity_ok_{other}"]) for k in keys) / n, 4)
                                        if keys and f"purity_ok_{other}" in split[keys[0]] else ""),
        })
    return rows


def table(family: Dict[Key, Dict[str, str]], split: Dict[Key, Dict[str, str]]) -> str:
    """Per configuration: partial centres under the family certificate, the other methods under the split."""
    lines = [r"\begin{tabular}{llrrrr}", r"\toprule",
             r"& & family certificate & \multicolumn{3}{c}{holdout split}\\",
             r"dataset & $\tau$ & partial centres & optimal tree & SSD++ & CART\\", r"\midrule"]
    for key in sorted(k for k, r in family.items() if _value(r["cov_partial"]) > 0 and k in split):
        name = key[0].replace("_", r"\_")
        if sum(1 for k in family if k[0] == key[0]) > 1:
            name += f" ({key[1]})".replace("_", r"\_")
        cells = []
        for other, _ in OTHERS:
            text = split[key][f"cov_{other}"]
            cells.append(f"{100 * float(text):.0f}" if text.strip() else "--")
        lines.append(f"{name} & {key[2]} & {100 * _value(family[key]['cov_partial']):.0f} & " + " & ".join(cells) + r"\\")
    lines += [r"\bottomrule", r"\end{tabular}"]
    return "\n".join(lines) + "\n"


def main() -> int:
    family, split = read_rows()
    rows = summarise(family, split)
    with OUT.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    TABLE.write_text(table(family, split), encoding="utf-8")
    for r in rows:
        print(r)
    return 0


if __name__ == "__main__":
    sys.exit(main())
