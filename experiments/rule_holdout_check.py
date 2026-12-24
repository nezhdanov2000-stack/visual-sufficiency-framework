"""
What the certificate changes in a list of free rules: a per-rule held-out check.

Pre-registered in docs/DECISIONS.md (2026-12-24, "Per-rule held-out check")
before the first run on data.

For a configuration (table, target value, tau, m, max_d) of the study and
each split of its repeated stratified 5-fold cross-validation (the folds of
the study, seed 0), every conjunction of at most max_d conditions that
occurs in the training rows and has at least m of them is put in up to three
nested lists:

    purity     its observed share of the target value is at least tau;
    per_rule   it also passes the one-sided test of "mean probability <= tau"
               at level alpha on its own, with no correction for the search;
    family     it also passes that test at alpha / T, the family certificate.

Each rule is then applied to the held-out fold. Per list the script reports,
pooled over the splits: the number of rules per split, the share of the
rules with at least one held-out row whose held-out share is below tau, the
same share among the rules with at least `MIN_HELD_OUT` held-out rows, and
the pooled held-out share of the target value over the rules (rows counted
once per rule).

A held-out share is a check, not a test of the certificate: a rule whose
mean probability is just above tau falls below tau on a fold about half the
time.

    python experiments/rule_holdout_check.py                 # the three observational tables
    python experiments/rule_holdout_check.py --only titanic
    (writes experiments/results/rule_holdout_check.csv)
"""
from __future__ import annotations

import argparse
import csv
import sys
import time
from collections import defaultdict
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from compare_baselines import N_SPLITS, Config  # noqa: E402
from tau_curves import ALPHA, load, targets  # noqa: E402
from vsf.avr import _CandidateFactory, resolve_center_spec  # noqa: E402
from vsf.centers import CenterSpec, stratified_repeated_kfold  # noqa: E402
from vsf.free_rules import Candidate, certification_threshold, rule_candidates  # noqa: E402

RESULTS = Path(__file__).resolve().parent / "results"
OUT_CSV = RESULTS / "rule_holdout_check.csv"
TABLE = Path(__file__).resolve().parents[1] / "paper" / "tables" / "rule_holdout.tex"
LIST_NAMES: Dict[str, str] = {"purity": "observed purity", "per_rule": "per-rule test at 0.05",
                              "family": "family certificate"}
#: The observational tables of the study on which the certificate is non-empty at the study floor.
TABLES: Tuple[str, ...] = ("titanic", "adult", "hmda")
LISTS: Tuple[str, ...] = ("purity", "per_rule", "family")
MIN_HELD_OUT = 10
SEED = 0
FIELDS = ("dataset", "positive", "tau", "m", "max_d", "n_splits", "list", "rules_per_split", "rules_with_held_out",
          "share_below_tau", "rules_with_min_held_out", "share_below_tau_min_held_out", "pooled_held_out_share",
          "median_train_size", "T_mean", "seconds")


def held_out_counts(X_test: np.ndarray, z_test: np.ndarray,
                    candidates: Sequence[Candidate]) -> Tuple[np.ndarray, np.ndarray]:
    """Held-out rows and held-out positives of every candidate, in the order given."""
    n = np.zeros(len(candidates), dtype=np.int64)
    k = np.zeros(len(candidates), dtype=np.int64)
    by_combo: Dict[Tuple[int, ...], List[int]] = defaultdict(list)
    for i, cand in enumerate(candidates):
        combo, _ = cand.key  # type: ignore[misc]
        by_combo[tuple(combo)].append(i)
    for combo, members in by_combo.items():
        block = X_test[:, list(combo)]
        for i in members:
            _, values = candidates[i].key  # type: ignore[misc]
            inside = np.all(block == np.asarray(values, dtype=block.dtype), axis=1)
            n[i] = int(inside.sum())
            k[i] = int(z_test[inside].sum())
    return n, k


def lists_of(candidates: Sequence[Candidate], per_rule: np.ndarray, family: np.ndarray) -> Dict[str, np.ndarray]:
    """Boolean membership of every purity-qualifying candidate in the three nested lists."""
    k = np.array([c.positives.shape[0] for c in candidates], dtype=np.int64)
    size = k + np.array([0 if c.negatives is None else c.negatives.shape[0] for c in candidates], dtype=np.int64)
    return {"purity": np.ones(len(candidates), dtype=bool), "per_rule": k >= per_rule[size], "family": k >= family[size]}


def run_config(cfg: Config) -> List[Dict[str, object]]:
    t0 = time.perf_counter()
    factory, z, _ = load(cfg)
    X_all = factory._raw.astype(np.int64, copy=False)
    z64 = z.astype(np.int64, copy=False)
    splits = stratified_repeated_kfold(z, N_SPLITS, cfg.n_repeats, SEED)
    acc: Dict[str, Dict[str, List[float]]] = {name: defaultdict(list) for name in LISTS}
    family_sizes: List[float] = []
    for train, test in splits:
        z_train = z64[train]
        fit = _CandidateFactory(X_all[train], factory.bin_counts, int(train.size), ordered=factory.ordered)
        spec = resolve_center_spec(
            fit, CenterSpec(tau=cfg.tau, min_samples=max(1, cfg.min_samples), rule="certified",
                            multiplicity="family", alpha=ALPHA),
            min(cfg.max_d, fit.n_features),
        )
        alpha_family = float(spec.effective_alpha(0))
        family_sizes.append(ALPHA / alpha_family)
        per_rule = certification_threshold(int(train.size), cfg.tau, ALPHA)
        family = certification_threshold(int(train.size), cfg.tau, alpha_family)
        candidates = rule_candidates(X_all[train], z_train, cfg.tau, cfg.min_samples, cfg.max_d, None)
        n_out, k_out = held_out_counts(X_all[test], z64[test], candidates)
        sizes = np.array([c.positives.shape[0] + (0 if c.negatives is None else c.negatives.shape[0])
                          for c in candidates], dtype=np.int64)
        for name, member in lists_of(candidates, per_rule, family).items():
            seen = member & (n_out > 0)
            large = member & (n_out >= MIN_HELD_OUT)
            below = k_out < cfg.tau * n_out
            a = acc[name]
            a["rules"].append(float(member.sum()))
            a["seen"].append(float(seen.sum()))
            a["seen_below"].append(float((seen & below).sum()))
            a["large"].append(float(large.sum()))
            a["large_below"].append(float((large & below).sum()))
            a["n_out"].append(float(n_out[member].sum()))
            a["k_out"].append(float(k_out[member].sum()))
            a["sizes"].extend(float(s) for s in sizes[member])
    seconds = time.perf_counter() - t0
    rows: List[Dict[str, object]] = []
    for name in LISTS:
        a = acc[name]
        seen, large, n_tot = sum(a["seen"]), sum(a["large"]), sum(a["n_out"])
        rows.append({
            "dataset": cfg.dataset, "positive": cfg.positive, "tau": cfg.tau, "m": cfg.min_samples, "max_d": cfg.max_d,
            "n_splits": len(splits), "list": name,
            "rules_per_split": round(sum(a["rules"]) / len(splits), 1),
            "rules_with_held_out": int(seen),
            "share_below_tau": "" if seen == 0 else round(sum(a["seen_below"]) / seen, 4),
            "rules_with_min_held_out": int(large),
            "share_below_tau_min_held_out": "" if large == 0 else round(sum(a["large_below"]) / large, 4),
            "pooled_held_out_share": "" if n_tot == 0 else round(sum(a["k_out"]) / n_tot, 4),
            "median_train_size": "" if not a["sizes"] else float(np.median(a["sizes"])),
            "T_mean": round(float(np.mean(family_sizes)), 1), "seconds": round(seconds, 1),
        })
    return rows


def table(rows: Sequence[Dict[str, object]]) -> str:
    """LaTeX table of the stored rows, one line per (table, list)."""
    lines = [r"\begin{tabular}{lllrrrrr}", r"\toprule",
             r"dataset & $\tau$ & list & rules per split & with held-out rows & below $\tau$ (\%) & "
             r"below $\tau$, $\ge 10$ rows (\%) & pooled share\\", r"\midrule"]
    for r in sorted(rows, key=lambda x: (TABLES.index(str(x["dataset"])), LISTS.index(str(x["list"])))):
        def pct(text: object) -> str:
            return "--" if str(text) == "" else f"{100 * float(str(text)):.1f}"
        lines.append(f"{r['dataset']} & {r['tau']} & {LIST_NAMES[str(r['list'])]} & "
                     f"{float(str(r['rules_per_split'])):.0f} & {r['rules_with_held_out']} & {pct(r['share_below_tau'])} & "
                     f"{pct(r['share_below_tau_min_held_out'])} & {float(str(r['pooled_held_out_share'])):.2f}\\\\")
    lines += [r"\bottomrule", r"\end{tabular}"]
    return "\n".join(lines) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--only", default=",".join(TABLES), help="comma-separated dataset names")
    ap.add_argument("--table", action="store_true", help="only rewrite the LaTeX table from the stored results")
    args = ap.parse_args()
    if args.table:
        with OUT_CSV.open(newline="", encoding="utf-8") as fh:
            TABLE.write_text(table(list(csv.DictReader(fh))), encoding="utf-8")
        return 0
    wanted = [d.strip() for d in args.only.split(",") if d.strip()]
    done: List[Dict[str, object]] = []
    if OUT_CSV.exists():
        with OUT_CSV.open(newline="", encoding="utf-8") as fh:
            done = [dict(r) for r in csv.DictReader(fh) if r["dataset"] not in wanted]
    for cfg in targets():
        if cfg.dataset not in wanted:
            continue
        rows = run_config(cfg)
        done.extend(rows)
        for r in rows:
            print(r, flush=True)
    with OUT_CSV.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(done)
    TABLE.write_text(table(done), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
