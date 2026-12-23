"""The submission sources derived from paper/main_readable.tex are flat and complete."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "experiments"))

from make_submission import convert, open_items  # noqa: E402


def _converted() -> tuple[str, dict[str, str], dict[str, str]]:
    return convert((ROOT / "paper" / "main_readable.tex").read_text(encoding="utf-8"))


def test_no_subfolder_is_left_and_every_copied_file_exists() -> None:
    article, tables, figures = _converted()
    assert "tables/" not in article
    for name in re.findall(r"\\input\{(tab_[A-Za-z0-9_]+)\}", article):
        assert f"{name}.tex" in tables
    for old in list(tables.values()) + list(figures.values()):
        assert (ROOT / "paper" / old).is_file(), old


def test_figures_are_numbered_in_order_of_appearance() -> None:
    article, _, figures = _converted()
    used = re.findall(r"\\includegraphics(?:\[[^\]]*\])?\{(Fig\d+\.[a-z]+)\}", article)
    assert used == sorted(used, key=lambda n: int(re.search(r"\d+", n).group()))  # type: ignore[union-attr]
    assert set(used) == set(figures)


def test_front_and_back_matter_use_the_class_commands() -> None:
    article, _, _ = _converted()
    assert article.startswith("\\documentclass[pdflatex,sn-basic,Numbered]{sn-jnl}")
    for command in ("\\title[", "\\abstract{", "\\keywords{", "\\maketitle", "\\backmatter",
                    "\\section*{Statements and Declarations}", "\\bibliography{references}"):
        assert article.count(command) == 1, command
    assert "\\begin{abstract}" not in article and "plainnat" not in article
    for statement in ("Funding.", "Competing interests.", "Data availability.", "Code availability.",
                      "Author contributions.", "Ethics approval"):
        assert statement in article


def test_open_items_are_only_those_the_authors_must_supply() -> None:
    article, _, _ = _converted()
    assert open_items(article) == ["corresponding e-mail", "Zenodo DOI of the code archive", "contribution of each author"]


def test_captions_have_no_final_full_stop() -> None:
    article, _, _ = _converted()
    captions = re.findall(r"\\caption\{(.*?)\}(?:\\label|\n)", article, flags=re.S)
    assert captions
    assert not [c for c in captions if c.rstrip().endswith(".")]
