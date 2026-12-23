"""The paper's summary must not absorb the result files of the other configuration sets."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments"))

from summarize_comparison import paper_result_files  # noqa: E402


def test_other_configuration_sets_are_left_out(tmp_path: Path) -> None:
    names = ["compare_titanic.csv", "compare_synthetic_grid.csv", "compare_synthetic_grid_n20000.csv",
             "compare_grid_titanic.csv", "compare_grid_certified_adult.csv",
             "compare_large_real_fars.csv", "compare_large_real_certified_shuttle.csv", "pairwise_grid.csv"]
    for name in names:
        (tmp_path / name).write_text("dataset\n", encoding="utf-8")
    kept = [Path(f).name for f in paper_result_files(tmp_path)]
    assert kept == ["compare_synthetic_grid.csv", "compare_synthetic_grid_n20000.csv", "compare_titanic.csv"]
