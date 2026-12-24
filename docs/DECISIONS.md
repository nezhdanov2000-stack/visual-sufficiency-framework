# Decisions and results

Dated entries: conclusion, then what was not verified. Newest first.

## 2026-12-23 The paper in the Springer Nature class: 28 pages, the limit is 25

Template: `springer-nature-latex-template-2024-12.zip` from the project files (SHA-256 812e76dc...3ecae checked). `experiments/make_submission.py` derives `paper/submission/` from `paper/main_readable.tex`: class `sn-jnl` with options `pdflatex,sn-basic,Numbered` (numbered citations in square brackets, DOIs printed as https://doi.org/ links), flat folder, tables as `tab_*.tex`, figures as `Fig1.pdf`..., a "Statements and Declarations" block. The single source stays `main_readable.tex`, which `check_numbers.py` reads together with the Online Resource (126 found, 0 missing).

Declarations: Gleb said on 2026-12-23 that there is no university support and no competing interest; the paper now says "No funding was received" and "no competing interests". The co-author has to confirm both in the final version. Still open, printed in red in the PDF: corresponding e-mail, Zenodo DOI, author contributions. ORCIDs are optional and absent.

Moved to Online Resource 1 in two further rounds, text kept verbatim: Tarone's proposition and proof; the power figure and the n80 table; the max-D table; the table of the two large recorded tables; the two tables of the fixed grid of floors; the observed-purity coverage table; the notation table; the coverage-against-budget figure; the paragraphs on CART and the greedy chain, on WRAcc lists and on net coverage and the size floor (replaced in the article by a three-line summary). The abstract and the Introduction were not touched.

Page counts measured today: article class 23 pages; Springer class 28 pages, of which the references take 3; Online Resource 9 pages. The Springer page holds about a fifth less text than the article-class page.

Not done: three more pages must go to reach 25 in the Springer class, and what is left is content (the datasets table, the example figure, parts of Related work, of the validity experiments and of Limitations). Three tables are wider than the Springer text block (n_min, counts, across-table tests). Captions still end with a full stop; the journal asks for none. Whether the 25 pages are counted in the journal's class is an assumption. The Russian version has the declarations but not the moves.

## 2026-12-23 Page limit of the journal: appendices moved to Online Resource 1

Source: the Linux thread's summary of the journal's submission guidelines (read from the desktop; the page text itself was not seen in this thread): 25 pages including references, tables and figures; supplementary files allowed as "Online Resource"; numbered citations; a "Statements and Declarations" block; LaTeX sources without subfolders.

Done: the six appendices of `paper/main_readable.tex` are now `paper/online_resource_1.tex` (sections S1-S6, tables S1-S4); the article refers to them as "Online Resource 1". `check_numbers.py` reads both files (126 found, 0 missing). The article is 26 pages in the present `article` class (was 31), the Online Resource 5 pages.

Not done: the Russian version still carries the appendices inside the paper. The article is still one page over the limit in this class, and its length in the Springer class is unknown until the template is available; the next cuts (tables of the fixed grid of floors, the n80 table, the two-large-tables table) wait for that count. The abstract and Introduction were not touched. Numbered citations, DOI links, flattening `tables/` and the figure rules also wait for the template.

## 2026-12-23 Decision (Gleb): target journal is the Journal of Intelligent Information Systems (Springer); backup Advances in Data Analysis and Classification

Gleb's priorities, in their words on a call: journal level first, then speed of review and realistic chances; open access is secondary; budget at most about USD 1000-1200.

Done on this branch for the submission:

- Keywords line after the abstract and a Declarations block (data availability, code availability, ethics, use of AI) in both versions. Only statements that follow from the repository were written.
- CI: `tests/test_table_level_tests.py` imported scipy at module level, so collection failed in the locked CI environment on every branch, `main` included. It now skips without scipy. The GitHub run on commit 4e7303a is green in all five jobs.

Checked today: the journal's scope page lists "machine learning, knowledge discovery, and data mining" and "uncertainty management" among its topics, which covers this paper; the journal page reports a median of 5 days to first decision.

Not verified, because the journal's submission-guidelines page could not be read from the cloud (it redirects to a Springer sign-in address that fails): whether review is single- or double-blind, any length limit, the abstract word limit (the abstract has 254 words; the usual Springer limit is 150-250), and the exact list of required declarations. The Springer Nature LaTeX class (`sn-jnl.cls`) is not in TeX Live and its official download host is blocked in the cloud, so the paper is still in the `article` class.

Missing and needed from Gleb: funding statement, competing-interests statement, author contributions, corresponding author's e-mail and ORCID iDs, the Zenodo DOI, and the Springer Nature LaTeX template zip (or network access to resource-cms.springernature.com).

## 2026-12-23 Decision (Gleb): no user study before submission

There will be no study on people. The paper keeps its present position: it does not claim that one partition is easier to read, lists this under Limitations and leaves a reading study as future work. No text was changed for this decision. Consequence for the venue: the contribution rests on the certificate and the measurements alone, so a Q2 journal is the realistic target; this assessment is a judgement, not a checked fact.

## 2026-12-23 Result: optimal tree and SSD++ on the fixed grid, three small tables

Computed today in a cloud container (4 cores, 13 minutes of wall time for all 76 jobs, 0 failed), setup of the entry below. Held-out means at B=32, in points, written as partial centres / optimal tree / SSD++. No paired test was run on these rows yet.

| table | tau | m | coverage | net coverage |
|---|---|---|---|---|
| mlc_churn | 0.7 | 1 | 29.4 / 39.0 / 37.7 | 12.3 / 17.6 / 15.1 |
| mlc_churn | 0.7 | 20 | 24.6 / 37.5 / 35.5 | 9.5 / 17.5 / 13.0 |
| mlc_churn | 0.9 | 1 | 18.0 / 14.1 / 15.9 | -4.1 / -5.7 / 0.2 |
| mlc_churn | 0.9 | 20 | 14.0 / 14.2 / 14.0 | 5.5 / 4.5 / 2.6 |
| wa_churn | 0.7 | 1 | 33.4 / 26.2 / 26.0 | -0.6 / 5.8 / 4.6 |
| wa_churn | 0.7 | 20 | 33.4 / 26.3 / 26.0 | -0.4 / 6.0 / 4.6 |
| wa_churn | 0.9 | 1 | 3.4 / 2.9 / 0.9 | -3.6 / -7.3 / -1.7 |
| wa_churn | 0.9 | 20 | 2.9 / 2.3 / 0.9 | -2.9 / -1.8 / -1.7 |
| credit | 0.7 | 1 | 26.6 / 18.8 / 17.3 | 1.3 / 1.8 / 2.7 |
| credit | 0.7 | 20 | 23.8 / 18.6 / 17.3 | 1.7 / 2.2 / 2.7 |
| credit | 0.9 | 1 | 8.4 / 6.4 / 3.4 | -12.8 / -16.3 / -7.3 |
| credit | 0.9 | 20 | 5.1 / 4.8 / 3.4 | -9.9 / -7.9 / -7.3 |

Certified selection: one informative configuration of six (mlc_churn, tau=0.7): coverage 8.6 / 11.7 / 2.4, net 6.8 / 9.9 / 1.6. The other five certify nothing for any method.

Conclusions:

- The hand-set-floor picture holds at tau=0.7 on all three tables: the optimal tree and SSD++ are ahead on net coverage in 6 of 6 configurations each; on coverage partial centres are ahead on wa_churn and credit and behind on mlc_churn, as in the main study.
- At tau=0.9 it does not hold uniformly: partial centres have higher net coverage than the optimal tree in 4 of 6 configurations and than SSD++ in 1 of 6. Most net coverages there are negative, so every method breaks its floor on held-out rows; this is a statement about tau=0.9 on small tables, not a win.
- No fit came near the 600 s limit (the slowest job, 25 splits, took 150 s).
- The committed rows of `compare_grid_certified_{mlc_churn,wa_churn,credit}.csv` are unchanged (0 of 324 differ); the two methods were added. `compare_grid_{mlc_churn,wa_churn,credit}.csv` are new files. `pairwise_grid*.csv` and the paper text were not touched: the sentence in Section 6.3 stays until the full run.
- Correction to the entry below: the planning option is `--stages`, not `--stage`.

Not done: the other 16 (table, target) pairs. Estimates of `run_jobs.py status` for the two stages, both plans: small and medium tables about 7 core-hours; adult, chess_krkp and splice about 110 core-hours; connect_4 about 215 core-hours. The estimates are rough; SSD++ on adult took up to 15 h per split in the main study.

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

## 2026-12-23 Pre-registration: level-weighted certificate (written before any run on data)

Reason: at the floors of the study the certificate is empty on 9 of 19 configurations. The uniform certificate tests every distinct row set at alpha / T, and T is dominated by four-column cells. A union bound allows unequal shares that are fixed without the target.

- Rule (fixed): a row set whose shortest description in the search has l columns is tested at alpha / (L * T_l), where T_l is the number of distinct row sets of level l and L the number of non-empty levels (`vsf/weighted.py`). Every level gets alpha / L. No other weighting will be tried on these data.
- Data and settings (fixed): the 19 (table, target value) pairs of `tau_curves.targets()`, each at its own m and max_d, all rows, alpha = 0.05, floors 0.50, 0.55, ..., 0.95. Seeds: none needed (deterministic). Order: the three small tables first (`mlc_churn`, `wa_churn`, `credit`), then every table except `connect_4`. `connect_4` (about 6 hours for the uniform curve) is run only on the Linux desktop and only if the rest shows a gain.
- Noise check (fixed): 1 000 tables of pure noise in the design of `null_certificate.py` (3 000 rows, 12 columns of 4 levels, prevalence 0.45, tau 0.5, max_d 4, seeds 0..999); share of runs with at least one certified cell under each certificate. Expected at most 5 %.
- Commands: `python experiments/weighted_certificate.py --only mlc_churn,wa_churn,credit`, then `--skip connect_4`, then `--null 1000`, then `--summary`.
- Reported whatever the outcome: coverage of the union of certified free cells under both certificates at the study floor of every pair; the number of pairs empty under each; over all (pair, floor) points the counts weighted higher / equal / lower, the mean difference, the largest gain and the largest loss.
- "Gain" that justifies the next step (held-out comparison under a budget, text in the paper): the weighted certificate is non-empty at the study floor on at least 2 of the 9 pairs that are empty now, or the mean difference over the non-empty points is at least +2 points. Otherwise the result goes to the Online Resource as a negative finding and the paper keeps the uniform certificate.

## 2026-12-23 Springer-class article cut from 28 to 25 pages (JIIS limit)

Checked now: `paper/submission/sn-article.pdf` is 25 pages with no undefined reference; `check_numbers.py` 126 found, 0 missing; `pytest` 609 passed, 2 skipped.

Moved word for word from `main_readable.tex` to Online Resource 1, Section S12 (only references to items now inside the Online Resource were changed):

- Table of datasets and settings (now Table S12); Table of held-out coverage under certified selection (Table S13); Compactness table (Table S14); the schematic figure of partial centres (Figure S3).
- Paragraphs: "Why a union bound", "Planted signal", "A permutation null answers a different question", "The certificate certifies more than a holdout split", "More than four columns are rarely needed" with its list, "Two large recorded tables" (both paragraphs), "The result does not depend on the hand-set floors" with its list, "Where the loss of a full grid comes from", "Numerical safety", the second paragraph on Tarone's reduction, "The right to move the floor costs little".

Each moved paragraph left a shorter paragraph in the article that keeps its headline numbers, including the losses (adult falling with more columns, connect_4 unknown at D=5, the caveat on the two large tables, 7 losses on the fixed grid, 83 % against 90 % under disjointness). Not moved: abstract, introduction, Theorem 1 and its proof, Limitations.

Other changes of the same date:

- Section 6.4 and the Discussion now open with what the certificate gives that the compared methods do not; the numbers are those of Tables "counts", "tests" and "baselines".
- Related work: added Reeve, Cannings and Samworth (2023) and Mueller et al. (2025) on subgroup selection with Type I error control, and Bach (2025). Not verified: the page range of the Annals paper and the DOI of the JRSSB paper (left out).
- `make_submission.py` writes the tables into the article in a smaller size; the n_min table still exceeds the line by about 19 pt, centred into the margins.

## 2026-12-23 Result: level-weighted certificate (pre-registered above)

Checked now, cloud container, commands as registered (`connect_4` not run):

- Noise: 1 000 runs, no certified cell under either certificate.
- 17 pairs, 169 (pair, floor) points: non-empty 90 (uniform) and 94 (weighted). Over the 94 points where either is non-empty: weighted higher 26, equal 48, lower 20; mean +1.73 points; largest gain +82.4 (`thyroid_recurrence`, tau 0.85), largest loss -7.1 (`credit`, tau 0.55).
- At the study floors (16 pairs on the grid; `resume` at 0.3 is not on it): 8 empty under both. The three small tables run first showed no gain.
- Registered criterion NOT met (0 of the empty pairs became non-empty; mean gain below 2 points). Decision as registered: the paper keeps the uniform certificate; the result is reported in Online Resource 1, Section S13, with one sentence in Section 4.4.
- Exploratory, chosen after seeing the results: on the four tables with N < 1000 weighted is higher at 16 of 23 points and never lower (mean +7.2); on larger tables higher at 10, lower at 20.
- Not done: held-out comparison under a budget with the weighted rule; `connect_4`.

## 2026-12-23 Reviewer read of the 25-page version; Russian version

- Fixed after the read: the pure-noise design is now stated in Section 6.1 (3 000 rows, twelve four-level columns, prevalence 0.45, tau 0.5); the Discussion no longer says the partition "costs no coverage" (it costs little, with the exceptions of Section 6.3); a sentence on running time and the M^4 growth was added to Limitations (the article did not mention cost at all); two Limitations bullets on large tables were merged.
- Also moved word for word to Online Resource 1, Section S12, to stay at 25 pages: the across-table compactness numbers and "Why a disjoint baseline is needed".
- Left for Gleb: the subtitle of the article is long and does not mention the guarantee; a shorter title was proposed in the thread, not applied.
- Russian version: it keeps the whole text in one file with its appendices (it is a reading copy, not submitted). New content of the English body was mirrored (related work, Section 6.4, Discussion, Conclusion, the weighted certificate as an appendix); nothing was moved out of it, and its abstract and introduction were not touched.

## 2026-12-23 Optimal tree on the fixed grid of floors (small and medium tables)

Run on Gleb's Linux desktop by the thread there (branch `runs/grid-small-medium`, commit 79a2ad2, fast-forwarded into this branch): grid 108 jobs ok, grid_certified 54 ok, 0 failed, 1 140 new cache files, tree_opt only. Summarised here with `run_jobs.py summarize` (both plans) and the new `experiments/grid_tree_summary.py`.

- Covered: 13 tables. Left out because the tree has not run on all their configurations: adult, chess_krkp, connect_4, splice.
- Observed-purity selection: partial centres cover more than the tree on 35 of 53 informative configurations, less on 14. Net coverage: tree ahead on 22 of 27 at tau 0.7; partial centres ahead on 15 of 26 at tau 0.9.
- Certified selection (the tree's threshold is only a filter): tree covers more on 7 of 11 informative configurations, partial centres on 3.
- Paper: Section 6.3 and Limitations updated, Online Resource 1 Section S14 with Table S15. SSD++ and WRAcc lists are still not repeated on the fixed grid (SSD++ run waits for the rulelist install on the desktop).
- `pairwise_grid*.csv` rewritten by the summary step differed only in the 16th decimal and were restored to the committed files.
- The paragraph "Rule length" of Section 5.2 was removed as a repetition (D = 4 is stated in Section 3.1, the three-column cap on splice in Section 5.1) to stay at 25 pages.

## 2026-12-23 Abstract, introduction, subtitle; SSD++ on the fixed grid

- Abstract (250 words) and three introduction edits applied in English and Russian after Gleb saw the text and said to do everything needed (commit "new abstract ... and three introduction edits"). Subtitle changed in a separate commit to "A Guarantee That Survives the Search, and How Much of It One Partition Holds". Either commit can be reverted on its own.
- SSD++ on the fixed grid, run on the Linux desktop (branch `runs/grid-small-medium`, commit 309b623, merged here): 13 tables, the same as for the optimal tree. Observed-purity selection: partial centres cover more on 41 of 51 informative configurations (SSD++ on 10); SSD++ has the higher net coverage on 41 of 51. Certified selection: partial centres cover more on 9 of 10 and never less; net coverage 6 against 3.
- Still not repeated on the fixed grid: WRAcc lists; the tree and SSD++ on adult, chess_krkp, connect_4 and splice (heavy).
- Checked now: `check_numbers.py` 139 found, 0 missing; Springer-class PDF 25 pages, no undefined reference. The last page is nearly full: about four more lines of body text push it to 26.
- Shortened to keep 25 pages: the Discussion paragraph on what the certificate gives, one Conclusion sentence, the lead of Section 6.4, and the sentence "A reader whose question is the cleanest small description should prefer the rule list" (the Discussion says the same).

## 2026-12-23 Pre-registration: WRAcc lists on the fixed grid of floors (before the run)

- Same plans as before (`grid`, `grid_certified`), same floors, size floors, splits and seeds; stage `wracc` (methods `wracc` and `wracc_raw`, settings of the main study). Nothing is tuned.
- Cloud container: small and medium tables (13 tables, estimate about 2.3 core-hours). Linux desktop: adult, chess_krkp, splice (about 28 core-hours) and connect_4 (about 57 core-hours).
- Commands: `python experiments/run_jobs.py run --stage wracc --size small,medium --workers 4` and the same with `--plan grid_certified`.
- Reported whatever the outcome, on the tables where every configuration has run: informative configurations on which partial centres / the filtered WRAcc list have the higher held-out coverage and net coverage at B = 32, and the share of splits in which the union of the unfiltered list reaches the floor.

## 2026-12-23 Result: WRAcc lists, and splice, on the fixed grid of floors

- WRAcc lists (with and without the purity filter) were run on the 13 small and medium tables in the cloud (162 jobs, 0 failed); splice for the optimal tree, SSD++ and the WRAcc lists came from the Linux desktop (runs/grid-small-medium, 1046f1b; no tree hit the time limit). 14 tables are complete for all three methods; adult, chess_krkp and connect_4 are still running on the desktop.
- On the 14 tables at B = 32 (`experiments/grid_tree_summary.py`, Table S15): partial centres cover more than the optimal tree on 39 of 57 informative configurations (less on 14); SSD++ covers less on 43 of 55 (purity) and 10 of 11 (certified). The WRAcc list with the floor covers more than partial centres on 32 of 57 and less on 25 (a small loss in coverage for partial centres), while partial centres have the higher net coverage on 43. Without the floor the union of the list reaches tau in 20 % of the splits at tau = 0.7 and 9 % at 0.9.
- The count of comparisons under observed-purity selection on the fixed grid is now 375, not 373: two (configuration, budget) pairs became informative once the WRAcc lists were in the files. Wins and losses did not change.
- The sentences of Section 6.3 are written by `grid_tree_summary.py --sentences` and checked by `check_numbers.py`. The roadmap sentence at the start of Results was removed from the English article to stay at 25 pages.
- Not verified: the three remaining tables.

## 2026-12-24 Result: every table on the fixed grid of floors for the optimal tree, SSD++ and the WRAcc lists

- adult, chess_krkp and connect_4 were computed on the Linux desktop (runs/grid-small-medium, head 667296c; splice 270, adult 180, chess_krkp 270, connect_4 180 jobs, none failed; one connect_4 WRAcc job was killed for memory and repeated with the same settings). All 17 tables are now complete.
- At B = 32 (`experiments/grid_tree_summary.py`, Table S15): partial centres cover more than the optimal tree on 51 of 73 informative configurations under observed-purity selection (less on 18); the tree leads in net coverage on 32 of 37 at tau = 0.7 and 19 of 36 at 0.9; under certified selection the tree covers more on 9 of 19 and partial centres on 8. SSD++ covers less than partial centres on 55 of 71 (purity) and 16 of 18 (certified) and leads in net coverage on 57 of 71. Partial centres cover more than the WRAcc list with the floor on 39 of 73 and less on 34, with higher net coverage on 56; without the floor the list reaches tau in 26 % / 9 % of the splits.
- Time limit of the optimal tree (600 s, wall-clock, four jobs in parallel on a desktop in use): reached on connect_4 on 78 % of the splits (purity plan) and 70 % (certified plan), on no other table. The trees on connect_4 are the best found, and a rerun may return different ones; this is stated in Section 6.3 and in Online Resource 1, Section S14.
- The limitation "the comparison with the tree, SSD++ and WRAcc lists is conditional on the hand-set floors" is removed from the paper.
- Not verified: a rerun of the connect_4 trees on another machine.

## 2026-12-24 Version sent for proofreading

- The PDFs built from commit 9230dc5 were sent to the co-author for proofreading. That commit is kept as branch `journal/jiis` (a tag could not be pushed from the cloud thread). Changes after it: `git log origin/journal/jiis..claude/project-thread-pwy9bx` and `git diff origin/journal/jiis -- paper/main_readable.tex`.

## 2026-12-24 Pre-registration: per-rule held-out check (before the run)

- Question (mock review, "where does the guarantee change what is reported"): of the free rules that an uncorrected search returns on a recorded table, how many fall below the floor on held-out rows, and how many of the certified ones do?
- Script: `experiments/rule_holdout_check.py`. Tables: the three observational tables of the study on which the certificate is non-empty at the study floor, with the study settings: titanic (tau 0.7, m 1), adult (tau 0.7, m 20), hmda (tau 0.5, m 20); max_d and repeats of the study, folds of the study (seed 0), alpha 0.05.
- Lists, nested: observed purity >= tau; per-rule test at alpha with no correction; family certificate at alpha / T (T on the training fold).
- Reported whatever the outcome, per table and list: rules per split, share of rules below tau on held-out rows (rules with at least one held-out row, and rules with at least 10), pooled held-out share. Nothing is tuned after the run; the threshold of 10 held-out rows is fixed here.
- Stated with the result: a held-out share is a check, not a test; a rule just above tau falls below it on a fold about half the time.

## 2026-12-24 Result: per-rule held-out check, and trees and rule lists certified by a holdout split

- Per-rule held-out check (`experiments/rule_holdout_check.py`, pre-registered above; titanic, adult, hmda). Share of rules below tau on held-out rows: observed purity 22 %, 24 %, 40 %; per-rule test at 0.05 without correction 6 %, 9 %, 19 %; family certificate 0 of 332, 14 of 4 707 (0.3 %), 0 of 151. The certified lists are small (13, 471, 6 rules per fold against 907, 4 906, 235). In the paper: Section 6.1 and Online Resource 1, Section S15 (Table S16).
- Split-certified competitors (`experiments/split_methods_summary.py`, stored results of the "split" selection, no new run): on the ten configurations with a non-empty family certificate, partial centres under the family certificate cover more than the split-certified optimal tree on 7 and less on 3, more than split-certified SSD++ on 6 and less on 3 (means 40 against 37 and 37 points). The tree and SSD++ keep the higher net coverage (0.30, 0.34 against 0.28). In the paper: Section 6.2 and Online Resource 1, Section S16 (Table S17).
- Text after the mock review: novelty sentence in Related work; a bullet "It keeps what holds up" in the Discussion (net coverage against free disjoint rules, 16 of 19 tables, Holm p = 0.010, already in Table 4); fixed-grid paragraph shortened. To stay at 25 pages these sentences moved word for word to Online Resource 1, Section S12: the floors at which the certificate becomes empty, two bullets on what governs the share, the limits of the two large tables, the maximum D on adult, the permutation design, the excluded expression tables.
- Not verified: the check on tables other than the three; no reading study exists, so the case for one partition still rests on compactness and net coverage.

## 2026-12-24 Revision after the mock review: theory, summary, plainer text

- Literature check on novelty. Valid confidence bounds for the AVERAGE success probability of independent non-identical trials are prior work: Mattner and Tasto (2015), "Confidence intervals for average success probabilities" (arXiv:1403.0229; journal data Probability and Mathematical Statistics 35(2), pages not verified), and Bancal and Sekatski (arXiv:2212.12558). So element (b) of the certificate is not new by itself, and the paper no longer calls the three elements "new". Read from the arXiv texts through a summariser, not from the journal pages: the authors should check the citation before submission.
- What this gives the paper: (1) a statement that the per-cell threshold cannot be lowered (for k* >= 2 it is the Clopper-Pearson threshold, which Mattner and Tasto show to be valid and optimal among monotone bounds at these levels; the extra condition binds only where the binomial test would accept one success, checked numerically in `tests/test_threshold_properties.py`), so only the union bound over the family is improvable; (2) a short corollary in Section 4.1: Theorem 1 is equivalent to simultaneous lower confidence bounds for every cell of every grid, valid after any selection.
- No new theorem beyond that was found within reach. Tried earlier and negative: a level-weighted union bound (Section S13). The novelty of the paper stays in the family of row sets, the simultaneity in tau, the measurement of one partition, and the experiments.
- Text: a four-sentence plain summary opens Results; the densest sentences moved word for word to Online Resource 1, Section S12 (connect_4 losses, untestable pairs, tree gains and losses, SSD++ on splice, Holm family rule, union bound against permutation, Tarone detail, fifth column, planted designs); Supplementary-information and reproducibility statements shortened, with the wall-clock note for connect_4. The article stays at 25 pages.
- The case for one partition still rests on measured compactness and net coverage; readability is not measured and is stated as a limitation.
