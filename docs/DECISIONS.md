# Decisions and results

Dated entries: conclusion, then what was not verified. Newest first.

## 2026-12-23 Pre-registration: partial centres and disjoint rules on the planted designs

Fixed before the run (this commit precedes any result):

- Designs: `grid`, `two_rules`, `xor` of `experiments/compare_baselines.py::synthetic`, seed 0, at N=2000 and N=20000. Unchanged.
- Configuration: unchanged from the committed one: tau=0.9, m=5, 5 repeats of stratified 5-fold CV, D=4, budgets 1..32.
- Selection rules: observed purity and certified. The holdout split is not run on the planted designs (it never was).
- Methods added to the existing per-split cache: `vsf_partial` (partial centres) and `rules_disjoint` (free disjoint rules). Methods already cached (`vsf`, `vsf_greedy`, `rules`, `rules_pure`, `tree`) are not recomputed.
- Commands, for each design and each N:
  `python experiments/compare_baselines.py --synthetic <design> [--n 20000] --selection purity --methods vsf,vsf_greedy,rules,rules_pure,tree,vsf_partial,rules_disjoint`
  and the same with `--selection certified`.
- What will be reported whatever the outcome: held-out coverage of partial centres, disjoint rules and the full grid at B=32 on the three N=20000 designs under both rules, and on `two_rules` the conditions spent. The sentence "partial centres were not run on the planted designs" is replaced by the measurement, win or loss.

## 2026-12-23 Submission-readiness audit of `paper/main_readable.tex` (branch `claude/project-thread-pwy9bx`, based on `paper/intro-rewrite`)

Checked in a cloud container on this date:

- `pytest`: 598 passed, 4 skipped.
- `experiments/check_numbers.py`: 122 statements found, 0 missing (before and after the text edits below).
- English PDF (pdflatex, 30 pages) and Russian PDF (xelatex, 31 pages) rebuilt without undefined references; both PDFs are committed.
- References `beyer1999` and `han2001`: title, authors and venue confirmed by a web search (SIGMOD 1999 and SIGMOD 2001). `pellegrina2026`: the arXiv preprint 2606.11235 exists; the KDD page range and DOI were not verified.

Text edits made (awaiting Gleb's approval; one commit, revertible):

- The method definitions use `D` instead of a hard-coded four (notation table, Definition 1, full-grid search, "free in three respects", the family of the certificate, Conclusion). Section 3.1 now introduces `D` and states that the experiments use `D=4`. Experimental statements (methods table, max-D paragraph, Limitations) keep the literal four. Same edits in the Russian version.
- Introduction, third weakness: "so they cannot be brought into one contingency table" became "so in general they cannot ...". Reason: the paper itself reports that free disjoint rules fit one grid on 18 % (observed purity) and 53 % (certified) of the splits.
- `aglin2020`: removed the `number` field that BibTeX warned about.

Confirmed from the committed results, not recomputed: on `adult` certified coverage peaks at D=4 (51.8 %) and falls to 48.6 % with all twelve columns. This is already stated in the paper next to Table "max D"; it is a property of the family size, not an error.

Open before submission (not done, need Gleb):

- Target journal and its template; the paper is still in `article` class with "Draft of December 2, 2026" as the date.
- `[Zenodo DOI]` placeholder in the Reproducibility section.
- Readability is not measured (no user-study results); the paper says so. Stimuli exist under `experiments/user_study/`.
- Partial centres were never run on the planted designs (Section 6.3 says so); a small run would turn a statement about the construction into a measurement.
- Comparisons with the optimal tree, SSD++ and WRAcc lists are not repeated on the fixed grid of floors.
- Heavy experiments were not started in the cloud.
