"""
Optimal tree, SSD++ and the WRAcc lists against partial centres on the fixed grid of floors.

Reads the per-dataset files `compare_grid_<dataset>.csv` (observed-purity
selection) and `compare_grid_certified_<dataset>.csv` written by
`run_jobs.py summarize` / `compare_baselines.py --config-set grid[_certified]`
and compares, at B = 32, the held-out coverage and net coverage of partial
centres (`vsf_partial`) with those of the optimal tree (`tree_opt`), of
SSD++ (`ssdpp`) and of the WRAcc-ranked list with and without the purity
filter (`wracc`, `wracc_raw`), each on the tables where it was run. It also
gives the mean share of splits whose held-out union reaches the floor.

Only tables on which the other method was run for EVERY configuration of the
plan are used; the others (the heavy tables, not run yet) are listed. A
configuration is informative when partial centres or the other method reach 1 %
held-out coverage. Deterministic: it only aggregates stored results.

    python experiments/grid_tree_summary.py
    python experiments/grid_tree_summary.py --sentences   # also print the sentences of the article (EN, RU)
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
          "net_partial", "net_tree", "reaches_tau_partial", "reaches_tau_tree", "tables_left_out")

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


OTHERS: Tuple[str, ...] = ("tree_opt", "ssdpp", "wracc", "wracc_raw")
NAMES: Dict[str, str] = {"tree_opt": "optimal tree", "ssdpp": "SSD++", "wracc": "WRAcc list (with floor)",
                         "wracc_raw": "WRAcc list (no floor)"}


def _share(text: str) -> float:
    """Share of splits whose held-out union reaches the floor; NaN when no split selected a group."""
    return float(text) if text.strip() else float("nan")


def _mean(values: List[float]) -> float:
    """Mean over the configurations where the share is defined (NaN when there is none)."""
    kept = [v for v in values if v == v]
    return round(sum(kept) / len(kept), 4) if kept else float("nan")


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
                      float(m["vsf_partial"]["net_coverage"]), float(m[other]["net_coverage"]),
                      _share(m["vsf_partial"]["purity_reaches_tau"]), _share(m[other]["purity_reaches_tau"]))
                     for m in cfgs]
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
                "reaches_tau_partial": _mean([p[4] for p in inf]),
                "reaches_tau_tree": _mean([p[5] for p in inf]),
                "tables_left_out": " ".join(left_out),
            })
    return rows


DS_TEX: Dict[str, str] = {"chess_krkp": "chess", "connect_4": r"connect\_4"}


def _join(names: List[str], last: str) -> str:
    items = [rf"\ds{{{DS_TEX.get(n, n)}}}" for n in names]
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + f" {last} " + items[-1]


def sentences(rows: List[Dict[str, object]]) -> Tuple[str, str]:
    """The sentences of Section 6.3 of the article (English, Russian), written from the summary rows."""
    by = {(str(r["against"]), str(r["selection"]), str(r["tau"])): r for r in rows}

    def tot(other: str, sel: str, col: str) -> int:
        return sum(int(str(by[(other, sel, t)][col])) for t in ("0.7", "0.9"))

    def pct(other: str, tau: str) -> int:
        return round(100 * float(str(by[(other, "purity", tau)]["reaches_tau_tree"])))

    t7, t9 = by[("tree_opt", "purity", "0.7")], by[("tree_opt", "purity", "0.9")]
    left = str(t7["tables_left_out"]).split()
    v = dict(
        n=t7["tables"],
        tc=tot("tree_opt", "purity", "coverage_partial_higher"), ti=tot("tree_opt", "purity", "informative"),
        tl=tot("tree_opt", "purity", "coverage_tree_higher"),
        n7=t7["net_tree_higher"], i7=t7["informative"], n9=t9["net_partial_higher"], i9=t9["informative"],
        cc=tot("tree_opt", "certified", "coverage_tree_higher"), ci=tot("tree_opt", "certified", "informative"),
        sc=tot("ssdpp", "purity", "coverage_partial_higher"), si=tot("ssdpp", "purity", "informative"),
        scc=tot("ssdpp", "certified", "coverage_partial_higher"), sci=tot("ssdpp", "certified", "informative"),
        sn=tot("ssdpp", "purity", "net_tree_higher"),
        wm=tot("wracc", "purity", "coverage_tree_higher"), wi=tot("wracc", "purity", "informative"),
        wl=tot("wracc", "purity", "coverage_partial_higher"), wn=tot("wracc", "purity", "net_partial_higher"),
        r7=pct("wracc_raw", "0.7"), r9=pct("wracc_raw", "0.9"),
    )
    if left:
        en_tables = (f"The optimal tree, SSD++ and the WRAcc lists were repeated on the fixed grid on {v['n']} tables, "
                     f"all but {_join(left, 'and')} (Online Resource~1, Section~S14). ")
        ru_tables = (f"Оптимальное дерево, SSD++ и списки WRAcc повторены на фиксированной сетке на {v['n']} таблицах, "
                     f"всех, кроме {_join(left, 'и')} (приложение~\\ref{{app:gridtree}}). ")
    else:
        en_tables = ("The optimal tree, SSD++ and the WRAcc lists were repeated on the fixed grid on every table "
                     "(Online Resource~1, Section~S14). ")
        ru_tables = ("Оптимальное дерево, SSD++ и списки WRAcc повторены на фиксированной сетке на всех таблицах "
                     "(приложение~\\ref{app:gridtree}). ")
    en = en_tables + (
        "Under observed-purity selection partial centres cover more than the tree on {tc} of the {ti} informative "
        "configurations and less on {tl}; in net coverage the tree is ahead on {n7} of {i7} configurations at "
        "$\\tau=0.7$ and behind on {n9} of {i9} at $\\tau=0.9$. Under certified selection, where the tree's threshold "
        "is only a filter, the tree covers more on {cc} of the {ci} informative configurations. SSD++ covers less than "
        "partial centres on {sc} of {si} informative configurations under observed-purity selection and on {scc} of "
        "{sci} under certified selection, and it keeps its lead in net coverage without the certificate ({sn} of {si}). "
        "A WRAcc-ranked list with the floor applied covers more than partial centres on {wm} of {wi} configurations "
        "and less on {wl}, and partial centres have the higher net coverage on {wn}; without the floor the union of "
        "the list reaches $\\tau$ in {r7}\\,\\% of the splits at $\\tau=0.7$ and in {r9}\\,\\% at $\\tau=0.9$."
    ).format(**v)
    ru = ru_tables + (
        "При отборе по наблюдаемой чистоте частичные центры покрывают больше дерева на {tc} из {ti} информативных "
        "конфигураций и меньше на {tl}; по чистому покрытию дерево впереди на {n7} из {i7} конфигураций при "
        "$\\tau=0{{,}}7$ и позади на {n9} из {i9} при $\\tau=0{{,}}9$. При сертифицированном отборе, где порог для "
        "дерева~--- лишь фильтр, дерево покрывает больше на {cc} из {ci} информативных конфигураций. SSD++ покрывает "
        "меньше частичных центров на {sc} из {si} информативных конфигураций при отборе по наблюдаемой чистоте и на "
        "{scc} из {sci} при сертифицированном отборе и сохраняет преимущество по чистому покрытию без сертификата "
        "({sn} из {si}). Список по WRAcc с применённым порогом покрывает больше частичных центров на {wm} из {wi} "
        "конфигураций и меньше на {wl}, а чистое покрытие выше у частичных центров на {wn}; без порога объединение "
        "списка достигает $\\tau$ в {r7}\\,\\% разбиений при $\\tau=0{{,}}7$ и в {r9}\\,\\% при $\\tau=0{{,}}9$."
    ).format(**v)
    return en, ru


def main() -> int:
    rows = summarise()
    with OUT.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    lines = [r"\begin{tabular}{lllrrccccc}", r"\toprule",
             r"against & selection & $\tau$ & $n$ & informative & coverage: higher & coverage: mean & net: higher & net: mean & reaches $\tau$\\",
             r"\midrule"]
    for r in rows:
        lines.append(
            f"{NAMES[str(r['against'])]} & {r['selection']} & {r['tau']} & {r['configurations']} & {r['informative']} & "
            f"{r['coverage_partial_higher']} / {r['coverage_tree_higher']} & "
            f"{float(str(r['coverage_partial'])):.2f} / {float(str(r['coverage_tree'])):.2f} & "
            f"{r['net_partial_higher']} / {r['net_tree_higher']} & "
            f"{float(str(r['net_partial'])):.2f} / {float(str(r['net_tree'])):.2f} & "
            f"{float(str(r['reaches_tau_partial'])):.2f} / {float(str(r['reaches_tau_tree'])):.2f}\\\\")
    lines += [r"\bottomrule", r"\end{tabular}"]
    TABLE.write_text("\n".join(lines) + "\n", encoding="utf-8")
    for r in rows:
        print(r)
    if "--sentences" in sys.argv[1:]:
        for text in sentences(rows):
            print()
            print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
