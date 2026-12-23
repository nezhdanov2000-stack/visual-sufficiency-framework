# Decisions and results

Dated entries: conclusion, then what was not verified. Newest first.

## 2026-12-23 Pre-registration: optimal tree and SSD++ on the fixed grid of floors, small tables first

Fixed before the run (this commit precedes any result):

- Purpose: Section 6.3 says the comparisons with the optimal tree and SSD++ "were not repeated on the fixed grid and remain conditional on the hand-set floors". This run removes that condition or shows that it matters.
- Tables, in this order: `mlc_churn`, `wa_churn`, `credit` (the small tables named in the project rules). Nothing else is run in the cloud.
- Configurations: the committed plans of `experiments/run_jobs.py`, unchanged: plan `grid` (observed purity, tau in {0.7, 0.9} x m in {1, 20}) and plan `grid_certified` (tau in {0.7, 0.9}, the table's own m). Folds, repeats, D=4 and budgets as committed. Seed 0.
- Methods added to the existing per-split cache: `ssdpp` and `tree_opt`, with the committed settings of `experiments/baselines.py` (SSD++: beam 30, at most 40 rules, depth <= 4, minimum support m; DL8.5: depth <= 4, class weights 1 : tau/(1-tau), 600 s limit per fit). Core methods already cached are not recomputed.
- Commands: `python experiments/run_jobs.py plan --stage core,ssdpp,tree_opt` (and `--plan grid_certified`), then `run --stage ssdpp,tree_opt --only mlc_churn,wa_churn,credit` for each plan.
- Reported whatever the outcome, per configuration at B=32: held-out coverage and net coverage of partial centres, the optimal tree and SSD++, the share of tree fits that hit the time limit, and whether the sign of the difference agrees with the hand-set-floor result of Table "baselines" (optimal tree and SSD++ ahead on net coverage; partial centres ahead or level on coverage).
- Rule for the heavy run on the Linux desktop (all 19 pairs): it is proposed to Gleb if the three small tables finish within the time limits on most fits. The decision is Gleb's. A reversal of sign on a small table is reported as such, not tuned away.

## 2026-12-23 Result: partial centres on the planted designs; a reproducibility bug in the summary

Computed today in a cloud container (seed 0, setup of the entry below, committed before the run):

- The 360 previously committed rows of the six `compare_synthetic_*.csv` files (old methods, both rules) were recomputed from scratch, because the cache format version had changed since they were made, and reproduce exactly (0 differences).
- `two_rules`, N=20000, B=32, held-out coverage: full grid 48 %, overlapping rules 90 % (4 conditions), partial centres 90 % (16 conditions), disjoint rules 90 % (16 conditions). Certified: 48 / 90 / 83 / 83 %. Partial centres and disjoint rules coincide at every budget under both rules.
- `grid` and `xor`, both N: partial centres equal the full grid at every budget.
- Conclusion: the old sentence "both rules are partial centres of that schema at two conditions each" described the candidates, not the selection. The two planted rules overlap, so no disjoint method can take both; partial centres need 16 conditions, not 4, and lose 7 points to overlapping rules under the certificate. This is a loss and is now reported in Section 6.3 (EN and RU).
- Deviation from the entry below: the holdout-split selection was also run on the planted designs, because `compare_baselines.py --synthetic` writes its csv only when all three selection rules are complete. No number in the paper uses those rows.
- Bug found and fixed: `summarize_comparison.py` read every `compare_*.csv`, including the files of the fixed grid of floors and of fars/shuttle (`compare_grid_*`, `compare_large_real_*`). Rerunning the pipeline of PAPER.md therefore produced a different `comparison_summary.csv` and 7 failures in `check_numbers.py`. The script now skips those prefixes (test: `tests/test_summarize_files.py`); the regenerated summary equals the committed one on all 3492 old rows and adds 396 planted-design rows. Paper tables are unchanged.

Not verified: nothing here was run on the Linux desktop; float formatting of `pairwise_partial.csv` differs in the last digits between machines (values equal within 1e-9), so the committed file was kept.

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
