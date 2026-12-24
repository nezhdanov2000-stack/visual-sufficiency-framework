"""
Build the flat submission folder for a Springer Nature journal from paper/main_readable.tex.

The article is written once, in paper/main_readable.tex (article class), which
experiments/check_numbers.py reads. This script derives the submission
sources from it, so the two cannot drift:

* the preamble is replaced by the Springer Nature class (`sn-jnl`, numbered
  citations in the `sn-basic` style);
* title, authors, affiliation, abstract and keywords go into the class's
  front-matter commands;
* every `\\input{tables/<name>}` is replaced by the table itself, set small enough
  for the narrower text block (the journal accepts no subfolders);
* the figures are copied as Fig1.pdf, Fig2.pdf, ... in the order they appear;
* the Reproducibility and Declarations sections become the class's back
  matter ("Statements and Declarations"), with the statements that only the
  authors can give marked by `\\authorinput{...}`, which prints in red.

    python experiments/make_submission.py --template /path/to/sn-article-template

writes paper/submission/. Build there with
`pdflatex sn-article && bibtex sn-article && pdflatex sn-article && pdflatex sn-article`.
The script prints the open `\\authorinput` items; a submission is ready only
when it prints none.
"""
from __future__ import annotations

import argparse
import re
import shutil
import sys
from pathlib import Path
from typing import Dict, List, Tuple

ROOT = Path(__file__).resolve().parents[1]
PAPER = ROOT / "paper"
OUT = PAPER / "submission"
ARTICLE = "sn-article.tex"

TITLE = "Certified Free Rules"
SUBTITLE = "A Guarantee That Survives the Search, and How Much of It One Partition Holds"
KEYWORDS = ("Subgroup discovery", "Statistically sound pattern mining", "Family-wise error rate",
            "Data cube", "Rule sets", "Interpretable descriptions")

PREAMBLE = r"""\documentclass[pdflatex,sn-basic,Numbered]{sn-jnl}
\usepackage{graphicx}
\usepackage{amsmath,amssymb,amsfonts}
\usepackage{amsthm}
\usepackage{xcolor}
\usepackage{booktabs}
\usepackage{array}
\usepackage{enumitem}
\usepackage{tikz}
\usepackage{pgfplots}
\pgfplotsset{compat=1.18}
\usepgfplotslibrary{groupplots}
\theoremstyle{thmstyleone}
\newtheorem{theorem}{Theorem}
\newtheorem{proposition}{Proposition}
\theoremstyle{thmstylethree}
\newtheorem{definition}{Definition}
\newcommand{\cov}{\mathrm{cov}}
\newcommand{\ds}[1]{\texttt{#1}}
\newcommand{\authorinput}[1]{\textcolor{red}{[TO BE SUPPLIED BY THE AUTHORS: #1]}}
\setlist{itemsep=2pt,topsep=4pt}
\raggedbottom
"""

FRONT = r"""
\begin{document}

\title[%(title)s]{%(title)s}
\subtitle{%(subtitle)s}

\author*[1]{\fnm{Gleb} \sur{Nezhdanov}}\email{\authorinput{corresponding e-mail}}
\author[1]{\fnm{Thinzar} \sur{Aung Win}}

\affil[1]{\orgname{Stamford International University}, \orgaddress{\city{Bangkok}, \country{Thailand}}}

\abstract{%(abstract)s}

\keywords{%(keywords)s}

\maketitle
"""

BACK = r"""
\backmatter

\bmhead{Supplementary information}
Online Resource 1 (ESM\_1.pdf) contains the description of the interactive tool, the ablations of the capacity rule and the size floor, the comparison of the greedy packings with the exact optimum, the computational cost, the method comparisons on the two large recorded tables, the per-configuration tables, Tarone's reduction with its proof, the power of the certificate, the dataset table, further text and tables of the article, a level-weighted variant of the certificate, the optimal tree, SSD++ and the WRAcc lists on the fixed grid of floors, a per-rule held-out check, and trees and rule lists certified by a holdout split.

\section*{Statements and Declarations}

\begin{itemize}
\item \textbf{Funding.} %(funding)s
\item \textbf{Competing interests.} %(competing)s
\item \textbf{Ethics approval and consent to participate.} %(ethics)s
\item \textbf{Data availability.} %(data)s
\item \textbf{Code availability.} %(code)s
\item \textbf{Author contributions.} \authorinput{contribution of each author}
\item \textbf{Use of AI assistance.} %(ai)s
\end{itemize}

\bibliography{references}

\end{document}
"""

ZENODO = "[Zenodo DOI]"


def _one(pattern: str, text: str, what: str) -> "re.Match[str]":
    found = list(re.finditer(pattern, text, flags=re.S))
    if len(found) != 1:
        raise SystemExit(f"main_readable.tex: expected exactly one {what}, found {len(found)}")
    return found[0]


def _paragraph(body: str, head: str) -> str:
    """The text of `\\paragraph{<head>.}` up to the next blank line."""
    match = _one(r"\\paragraph\{" + re.escape(head) + r"\.\}\s*(.*?)(?:\n\s*\n|\Z)", body, f"paragraph {head!r}")
    return match.group(1).strip()


def _captions_without_final_stop(body: str) -> str:
    """The journal wants no closing punctuation in a caption: drop the final full stop of each."""
    out: List[str] = []
    pos = 0
    for match in re.finditer(r"\\caption\{", body):
        depth, i = 1, match.end()
        while depth:
            depth += {"{": 1, "}": -1}.get(body[i], 0)
            i += 1
        text = body[match.end():i - 1]
        out.append(body[pos:match.end()] + (text[:-1] if text.endswith(".") else text))
        pos = i - 1
    out.append(body[pos:])
    return "".join(out)


def convert(source: str) -> Tuple[str, Dict[str, str], Dict[str, str]]:
    """
    Returns the submission article, the table files to copy (new name ->
    path under paper/) and the figure files to copy (new name -> old name).
    """
    abstract = _one(r"\\begin\{abstract\}\s*(.*?)\s*\\end\{abstract\}", source, "abstract").group(1)
    start = _one(r"\\section\{Introduction\}", source, "Introduction heading").start()
    back = _one(r"\\section\*\{Reproducibility\}", source, "Reproducibility heading").start()
    body, tail = source[start:back], source[back:]

    reproducibility = _one(r"\\section\*\{Reproducibility\}\s*(.*?)\s*\\section\*\{Declarations\}", tail,
                           "Reproducibility section").group(1).strip()
    if ZENODO not in reproducibility:
        raise SystemExit("the Reproducibility section no longer holds the Zenodo marker; update make_submission.py")
    reproducibility = reproducibility.replace("Code: " + ZENODO + ".", "").strip()
    code = (r"The library, the experiment scripts and the cached per-split results are archived at "
            r"\authorinput{Zenodo DOI of the code archive} under the MIT licence. " + reproducibility)

    # Tables are written into the article itself (no subfolder, no extra
    # file). The text block of the class is narrower than the article's, so
    # every tabular is set in a smaller size with tighter columns (the class
    # redefines tabular, so a scaling box cannot be used).
    tables: Dict[str, str] = {}

    def table(match: "re.Match[str]") -> str:
        return (PAPER / "tables" / f"{match.group(1)}.tex").read_text(encoding="utf-8").strip()

    body = re.sub(r"\\input\{tables/([A-Za-z0-9_]+)\}", table, body)

    def fit(match: "re.Match[str]") -> str:
        columns = re.match(r"\\begin\{tabular\}\{([^}]*)\}", match.group(0))
        wide = columns is not None and len(re.findall(r"[lcr]", columns.group(1))) >= 8
        size = "\\fontsize{6.8}{8.2}\\selectfont\\setlength{\\tabcolsep}{1.5pt}" if wide else \
            "\\fontsize{7.5}{9}\\selectfont\\setlength{\\tabcolsep}{2.5pt}"
        # the widest table still exceeds the line by about 19pt: centre the excess
        shift = "\\hspace*{-10pt}" if wide else ""
        return size + "%\n" + shift + match.group(0)

    body = re.sub(r"\\begin\{tabular\}.*?\\end\{tabular\}", fit, body, flags=re.S)

    body = _captions_without_final_stop(body)

    figures: Dict[str, str] = {}
    number = 0

    def figure(match: "re.Match[str]") -> str:
        nonlocal number
        block = match.group(0)
        number += 1
        graphic = re.search(r"\\includegraphics(\[[^\]]*\])?\{([^}]+)\}", block)
        if graphic is None:
            return block  # a figure drawn by LaTeX code (pgfplots)
        new = f"Fig{number}{Path(graphic.group(2)).suffix}"
        figures[new] = graphic.group(2)
        return block.replace(graphic.group(0), f"\\includegraphics{graphic.group(1) or ''}{{{new}}}")

    body = re.sub(r"\\begin\{figure\}.*?\\end\{figure\}", figure, body, flags=re.S)
    if "tables/" in body or re.search(r"\\includegraphics(\[[^\]]*\])?\{[^}]*/", body):
        raise SystemExit("a subfolder path is left in the article")

    front = FRONT % {"title": TITLE, "subtitle": SUBTITLE, "abstract": abstract, "keywords": ", ".join(KEYWORDS)}
    backmatter = BACK % {
        "funding": _paragraph(tail, "Funding"),
        "competing": _paragraph(tail, "Competing interests"),
        "ethics": _paragraph(tail, "Ethics approval"),
        "data": _paragraph(tail, "Data availability"),
        "code": code,
        "ai": _paragraph(tail, "Use of AI assistance"),
    }
    return PREAMBLE + front + "\n" + body.rstrip() + "\n" + backmatter, tables, figures


def open_items(article: str) -> List[str]:
    return re.findall(r"\\authorinput\{([^}]*)\}", article.split("\\begin{document}", 1)[1])


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--template", type=Path, required=True,
                    help="unpacked Springer Nature template folder (holds sn-jnl.cls and bst/sn-basic.bst)")
    ap.add_argument("--out", type=Path, default=OUT)
    args = ap.parse_args()

    cls, bst = args.template / "sn-jnl.cls", args.template / "bst" / "sn-basic.bst"
    for needed in (cls, bst):
        if not needed.exists():
            raise SystemExit(f"missing template file: {needed}")

    article, tables, figures = convert((PAPER / "main_readable.tex").read_text(encoding="utf-8"))
    if args.out.exists():
        shutil.rmtree(args.out)
    args.out.mkdir(parents=True)
    (args.out / ARTICLE).write_bytes(article.encode("utf-8"))
    shutil.copyfile(cls, args.out / cls.name)
    shutil.copyfile(bst, args.out / bst.name)
    shutil.copyfile(PAPER / "refs_readable.bib", args.out / "references.bib")
    for new, old in {**tables, **figures}.items():
        shutil.copyfile(PAPER / old, args.out / new)
    for extra in re.findall(r"\\input\{(fig_[A-Za-z0-9_]+)\}", article):
        shutil.copyfile(PAPER / f"{extra}.tex", args.out / f"{extra}.tex")
        data = PAPER / f"{extra}.dat"
        if data.exists():
            shutil.copyfile(data, args.out / data.name)
    if any(p.is_dir() for p in args.out.iterdir()):
        raise SystemExit("the submission folder holds a subfolder")

    print(f"wrote {args.out} ({len(list(args.out.iterdir()))} files, {len(tables)} tables, {len(figures)} figure files)")
    items = open_items(article)
    for item in items:
        print(f"OPEN: {item}")
    print(f"{len(items)} item(s) still to be supplied by the authors")
    return 0


if __name__ == "__main__":
    sys.exit(main())
