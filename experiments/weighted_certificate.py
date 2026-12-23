"""
Level-weighted certificate against the uniform family certificate.

Pre-registered in docs/DECISIONS.md (2026-12-23, "Level-weighted
certificate") before the first run on data.

The uniform certificate tests each of the T distinct row sets of the search
at alpha / T. The level-weighted certificate (`vsf.weighted`) gives every
description length the same share: a row set whose shortest description has
l columns is tested at alpha / (L * T_l). Both are valid family-wise and
simultaneously in tau; they differ in which cells they favour.

Part 1, real tables (`python experiments/weighted_certificate.py`): for
every (dataset, target value) of the paper set, on ALL rows, at its size
floor m and max_d, for every floor of `tau_curves.TAUS`, the share of the
positives in the union of every certified free cell under each certificate
(no budget), the number of certified cells, and the number certified per
level. Restartable; writes experiments/results/weighted_certificate.csv.

Part 2, noise (`--null RUNS`): tables whose target is independent of the
columns (the design of `null_certificate.py`); the share of runs in which
each certificate certifies at least one cell. Writes
experiments/results/weighted_certificate_null.csv.

    python experiments/weighted_certificate.py --only mlc_churn,wa_churn,credit
    python experiments/weighted_certificate.py --skip connect_4
    python experiments/weighted_certificate.py --null 1000
    python experiments/weighted_certificate.py --summary
"""
from __future__ import annotations

import argparse
import csv
import sys
import time
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from tau_curves import ALPHA, TAUS, load, targets  # noqa: E402
from vsf.avr import _prepare_search  # noqa: E402
from vsf.centers import CenterSpec  # noqa: E402
from vsf.free_rules import certification_threshold, rule_candidates  # noqa: E402
from vsf.weighted import LevelFamily, family_levels  # noqa: E402

RESULTS = Path(__file__).resolve().parent / "results"
OUT_CSV = RESULTS / "weighted_certificate.csv"
NULL_CSV = RESULTS / "weighted_certificate_null.csv"
MAX_LEVELS = 4

FIELDS = (
    "dataset", "positive", "m", "max_d", "n_rows", "n_positive", "base_rate", "study_tau", "T",
    "T_1", "T_2", "T_3", "T_4", "tau", "coverage_uniform", "coverage_weighted", "cells_uniform",
    "cells_weighted", "weighted_by_level", "uniform_by_level", "seconds",
)
NULL_FIELDS = ("run", "seed", "n_rows", "n_features", "n_levels", "prevalence", "tau", "max_d", "T",
               "cells_uniform", "cells_weighted")


def certified_unions(
    X_all: np.ndarray, z: np.ndarray, tau: float, m: int, max_d: int, family: LevelFamily, alpha: float,
) -> Tuple[Dict[str, float], Dict[str, int], Dict[str, List[int]]]:
    """
    Coverage of the union, number of certified cells and their count per
    level, under the uniform ("uniform") and the level-weighted ("weighted")
    certificate. Candidates are enumerated once at the looser of the two
    thresholds for every size and then checked against each certificate.
    """
    n = int(z.shape[0])
    uniform = certification_threshold(n, tau, alpha / max(1, family.total))
    alphas = family.alpha_of_level(alpha)
    by_level = [certification_threshold(n, tau, float(a)) if a > 0 else np.full(n + 1, n + 1, dtype=np.int64)
                for a in alphas]
    loosest = np.minimum(uniform, np.min(np.stack(by_level[1:]), axis=0))
    covered = {"uniform": np.zeros(n, dtype=bool), "weighted": np.zeros(n, dtype=bool)}
    cells = {"uniform": 0, "weighted": 0}
    per_level: Dict[str, List[int]] = {"uniform": [0] * (max_d + 1), "weighted": [0] * (max_d + 1)}
    for cand in rule_candidates(X_all, z, tau, m, max_d, loosest):
        if cand.negatives is None:
            raise ValueError("rule_candidates returned a candidate without its negative rows")
        k = int(cand.positives.shape[0])
        size = k + int(cand.negatives.shape[0])
        level = family.level(np.concatenate((cand.positives, cand.negatives)))
        for name, need in (("uniform", int(uniform[size])), ("weighted", int(by_level[level][size]))):
            if k >= need:
                covered[name][cand.positives] = True
                cells[name] += 1
                per_level[name][level] += 1
    n_pos = max(1, int(z.sum()))
    return ({name: float(mask.sum()) / n_pos for name, mask in covered.items()}, cells, per_level)


def run_real(only: Sequence[str], skip: Sequence[str], out: Path) -> None:
    study_tau: Dict[Tuple[str, str], float] = {(c.dataset, c.positive): c.tau for c in targets()}
    done: set = set()
    if out.exists():
        with out.open(newline="") as fh:
            for r in csv.DictReader(fh):
                done.add((r["dataset"], r["positive"], float(r["tau"])))
    new = not out.exists()
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("a", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=FIELDS)
        if new:
            writer.writeheader()
        for cfg in targets():
            if (only and cfg.dataset not in only) or cfg.dataset in skip:
                continue
            if all((cfg.dataset, cfg.positive, tau) in done for tau in TAUS):
                continue
            factory, z, _ = load(cfg)
            z = z.astype(np.int64)
            X_all = factory._raw.astype(np.int64, copy=False)
            n, n_pos = int(z.shape[0]), int(z.sum())
            max_d = min(cfg.max_d, factory.n_features)
            t0 = time.perf_counter()
            family = family_levels(factory, max_d)
            counts = family.counts.tolist() + [0] * (MAX_LEVELS + 1 - family.counts.shape[0])
            print(f"{cfg.dataset} {cfg.positive}: N={n} P={n_pos} T={family.total} levels={counts[1:]} "
                  f"({time.perf_counter() - t0:.1f} s)", flush=True)
            for tau in TAUS:
                if (cfg.dataset, cfg.positive, tau) in done or tau <= n_pos / n:
                    continue
                s = time.perf_counter()
                cov, cells, per_level = certified_unions(X_all, z, tau, cfg.min_samples, max_d, family, ALPHA)
                writer.writerow({
                    "dataset": cfg.dataset, "positive": cfg.positive, "m": cfg.min_samples, "max_d": max_d,
                    "n_rows": n, "n_positive": n_pos, "base_rate": round(n_pos / n, 6),
                    "study_tau": study_tau[(cfg.dataset, cfg.positive)], "T": family.total,
                    "T_1": counts[1], "T_2": counts[2], "T_3": counts[3], "T_4": counts[4], "tau": tau,
                    "coverage_uniform": round(cov["uniform"], 6), "coverage_weighted": round(cov["weighted"], 6),
                    "cells_uniform": cells["uniform"], "cells_weighted": cells["weighted"],
                    "weighted_by_level": "/".join(str(v) for v in per_level["weighted"][1:]),
                    "uniform_by_level": "/".join(str(v) for v in per_level["uniform"][1:]),
                    "seconds": round(time.perf_counter() - s, 2),
                })
                fh.flush()
                print(f"  tau={tau}: uniform={cov['uniform']:.3f} weighted={cov['weighted']:.3f}", flush=True)


def run_null(runs: int, out: Path, n_rows: int = 3000, n_features: int = 12, n_levels: int = 4,
             prevalence: float = 0.45, tau: float = 0.5, max_d: int = 4) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=NULL_FIELDS)
        writer.writeheader()
        for run in range(runs):
            rng = np.random.default_rng(run)
            X = rng.integers(0, n_levels, size=(n_rows, n_features)).astype(str)
            Z = np.where(rng.random(n_rows) < prevalence, "1", "0")
            prep = _prepare_search(X, Z, None, "1", CenterSpec(tau=0.999, min_samples=1), "presence")
            if prep is None:
                raise ValueError("no feature columns in the noise table")
            factory, z, _ = prep
            z = z.astype(np.int64)
            family = family_levels(factory, max_d)
            _, cells, _ = certified_unions(factory._raw.astype(np.int64, copy=False), z, tau, 1, max_d,
                                           family, ALPHA)
            writer.writerow({"run": run, "seed": run, "n_rows": n_rows, "n_features": n_features,
                             "n_levels": n_levels, "prevalence": prevalence, "tau": tau, "max_d": max_d,
                             "T": family.total, "cells_uniform": cells["uniform"],
                             "cells_weighted": cells["weighted"]})
            fh.flush()


def summary(path: Path, null_path: Path) -> int:
    import pandas as pd
    pd.set_option("display.width", 250)
    if path.exists():
        d = pd.read_csv(path)
        d["gain"] = 100 * (d.coverage_weighted - d.coverage_uniform)
        at = d[np.isclose(d.tau, d.study_tau)]
        print("At the floor of the study, coverage (%) uniform / weighted:")
        for r in at.itertuples():
            print(f"  {r.dataset:26s} {r.positive:18s} tau={r.tau:.2f}  {100 * r.coverage_uniform:5.1f} / "
                  f"{100 * r.coverage_weighted:5.1f}   cells {r.cells_uniform} / {r.cells_weighted}")
        print(f"pairs at the study floor: {len(at)}; empty uniform {int((at.cells_uniform == 0).sum())}, "
              f"empty weighted {int((at.cells_weighted == 0).sum())}")
        print(f"(pair, floor) points: {len(d)}; non-empty uniform {int((d.cells_uniform > 0).sum())}, "
              f"non-empty weighted {int((d.cells_weighted > 0).sum())}")
        both = d[(d.cells_uniform > 0) | (d.cells_weighted > 0)]
        print(f"points where either is non-empty: {len(both)}; weighted higher {int((both.gain > 1e-9).sum())}, "
              f"equal {int((both.gain.abs() <= 1e-9).sum())}, lower {int((both.gain < -1e-9).sum())}; "
              f"mean gain {both.gain.mean():+.2f} points, largest gain {both.gain.max():+.1f}, "
              f"largest loss {both.gain.min():+.1f}")
    if null_path.exists():
        z = pd.read_csv(null_path)
        print(f"noise: {len(z)} runs; runs with a certified cell: uniform {int((z.cells_uniform > 0).sum())}, "
              f"weighted {int((z.cells_weighted > 0).sum())}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--only", default="", help="comma-separated dataset names")
    ap.add_argument("--skip", default="", help="comma-separated dataset names to leave out")
    ap.add_argument("--null", type=int, default=0, metavar="RUNS", help="run the noise part with RUNS tables")
    ap.add_argument("--out", type=Path, default=OUT_CSV)
    ap.add_argument("--null-out", type=Path, default=NULL_CSV)
    ap.add_argument("--summary", action="store_true")
    args = ap.parse_args()
    if args.summary:
        return summary(args.out, args.null_out)
    if args.null:
        run_null(args.null, args.null_out)
        return 0
    run_real([s for s in args.only.split(",") if s], [s for s in args.skip.split(",") if s], args.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
