"""
Optimal tree and SSD++ against partial centres on the fixed grid of floors.

Reads the per-dataset files `compare_grid_<dataset>.csv` (observed-purity
selection) and `compare_grid_certified_<dataset>.csv` written by
`run_jobs.py summarize` / `compare_baselines.py --config-set grid[_certified]`
and compares, at B = 32, the held-out coverage and net coverage of partial
centres (`vsf_partial`) with those of the optimal tree (`tree_opt`) and of
SSD++ (`ssdpp`), each on the tables where it was run.

Only tables on which the other method was run for EVERY configuration of the
plan are used; the others (the heavy tables, not run yet) are listed. A
configuration is informative when partial centres or the other method reach 1 %
held-out coverage. Deterministic: it only aggregates stored results.

    python experiments/grid_tree_summary.py
    (writes experiments/results/grid_tree_summary.csv and paper/tables/grid_tree.tex)
"""
from __future__ import annotations

import csv
import sys
from collections import defaultdict
from pathlib import Path
from typing import Dict, List, Tuple

RESULTS = Path(__file__).resolve().parent / "results"
OUT = RESULTS / "grid_tree_summary.csv"
TABLE = Path(__file__).resolve().parents[1] / "paper" / "tables" / "grid_tree.tex"
BUDGET = "32"
PLANS: Tuple[Tuple[str, str], ...] = (("purity", "compare_grid_"), ("certified", "compare_grid_certified_"))
FIELDS = ("against", "selection", "tau", "tables", "configurations", "informative", "coverage_partial_higher",
          "coverage_tree_higher", "coverage_partial", "coverage_tree", "net_partial_higher", "net_tree_higher",
          "net_partial", "net_tree", "tables_left_out")

Key = Tuple[str, str, str, str]


def read_plan(prefix: str) -> Dict[str, Dict[Key, Dict[str, Dict[str, str]]]]:
    """dataset -> configuration -> method -> row at B = 32."""
    out: Dict[str, Dict[Key, Dict[str, Dict[str, str]]]] = defaultdict(lambda: defaultdict(dict))
    for path in sorted(RESULTS.glob(prefix + "*.csv")):
        if prefix == "compare_grid_" and path.name.startswith("compare_grid_certified_"):
            continue
        with path.open(newline="", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                if row["budget"] == BUDGET:
                    key = (row["dataset"], row["positive"], row["tau"], row["min_samples"])
                    out[row["dataset"]][key][row["method"]] = row
    return out


OTHERS: Tuple[str, ...] = ("tree_opt", "ssdpp")
NAMES: Dict[str, str] = {"tree_opt": "optimal tree", "ssdpp": "SSD++"}


def summarise() -> List[Dict[str, object]]:
    rows: List[Dict[str, object]] = []
    for other in OTHERS:
        rows.extend(summarise_against(other))
    return rows


def summarise_against(other: str) -> List[Dict[str, object]]:
    rows: List[Dict[str, object]] = []
    for selection, prefix in PLANS:
        plan = read_plan(prefix)
        complete = sorted(d for d, cfgs in plan.items() if all(other in m and "vsf_partial" in m
                                                              for m in cfgs.values()))
        left_out = sorted(set(plan) - set(complete))
        for tau in ("0.7", "0.9"):
            cfgs = [m for d in complete for key, m in plan[d].items() if key[2] == tau]
            pairs = [(float(m["vsf_partial"]["coverage"]), float(m[other]["coverage"]),
                      float(m["vsf_partial"]["net_coverage"]), float(m[other]["net_coverage"])) for m in cfgs]
            inf = [p for p in pairs if max(p[0], p[1]) >= 0.01]
            n = max(1, len(inf))
            rows.append({
                "against": other, "selection": selection, "tau": tau, "tables": len(complete), "configurations": len(pairs),
                "informative": len(inf),
                "coverage_partial_higher": sum(1 for p in inf if p[0] > p[1] + 1e-9),
                "coverage_tree_higher": sum(1 for p in inf if p[1] > p[0] + 1e-9),
                "coverage_partial": round(sum(p[0] for p in inf) / n, 4),
                "coverage_tree": round(sum(p[1] for p in inf) / n, 4),
                "net_partial_higher": sum(1 for p in inf if p[2] > p[3] + 1e-9),
                "net_tree_higher": sum(1 for p in inf if p[3] > p[2] + 1e-9),
                "net_partial": round(sum(p[2] for p in inf) / n, 4),
                "net_tree": round(sum(p[3] for p in inf) / n, 4),
                "tables_left_out": " ".join(left_out),
            })
    return rows


def main() -> int:
    rows = summarise()
    with OUT.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    lines = [r"\begin{tabular}{lllrrcccc}", r"\toprule",
             r"against & selection & $\tau$ & $n$ & informative & coverage: higher & coverage: mean & net: higher & net: mean\\",
             r"\midrule"]
    for r in rows:
        lines.append(
            f"{NAMES[str(r['against'])]} & {r['selection']} & {r['tau']} & {r['configurations']} & {r['informative']} & "
            f"{r['coverage_partial_higher']} / {r['coverage_tree_higher']} & "
            f"{float(str(r['coverage_partial'])):.2f} / {float(str(r['coverage_tree'])):.2f} & "
            f"{r['net_partial_higher']} / {r['net_tree_higher']} & "
            f"{float(str(r['net_partial'])):.2f} / {float(str(r['net_tree'])):.2f}\\\\")
    lines += [r"\bottomrule", r"\end{tabular}"]
    TABLE.write_text("\n".join(lines) + "\n", encoding="utf-8")
    for r in rows:
        print(r)
    return 0


if __name__ == "__main__":
    sys.exit(main())
