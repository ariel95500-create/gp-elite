# M5, first independent review: the documents against the records (30 November 2026)

An agent that had seen neither the work nor the other review checked 160
claims about 1.5.1 in the CHANGELOG, `CITATION.cff`, the six pages this
branch changed, the plan, the two READMEs of `results_1.5.1/`, the CI record,
and what this branch added to the records of 1.5.0, HEAD 00f6209. It
recomputed 94 figures from their raw records with read-only scripts that
import nothing of the engine and run no fit (`m5/review1/`, with a ledger of
every claim checked), compared the French pages with the English ones
sentence by sentence, and read GitHub through GET requests only. It
disclosed that a `grep` over the records of 1.5 printed three lines of the
work files of the reviews of 1.5.0, which are not this release's, and that
it read nothing of the other review. No figure is wrong when recomputed from
its record, and the two languages agree. It reported 17 findings
(`m5/review1_report.md`). Each was checked against the record or the code it
names, and holds. Each is corrected, in the commits of the round after M5,
or answered below.

| # | Finding | What was done |
|---|---|---|
| 1 | "A key that names no feature raises `ValueError`": a key past the last column is taken without a word, even with the names known (`_feature_index` has no upper bound) | The code (4606ce4; the second review, finding 2): refused when the number of features is known. The CHANGELOG, the units pages and the docstring say when it is known |
| 2 | The raw run behind M1's C2 (`/home/user/a1_151r`) was not committed | 1280b71: `a1_runs/a1_151r`. The runs of the second candidate are committed in `candidate2/a1_runs/` |
| 3 | A malformed text is still accepted: `(*)` gives a dimension `*`, counted among the texts that parse the same | The code (9e903ee; the second review, finding 7): an operator where a unit is expected is refused. `m5/after/units_round.*` reads the texts again |
| 4 | "Measured beside 1.5.0 from PyPI": C2 compared 1.5.1 with the run of 24 November of the wheel of 1.5.0, not with 1.5.0 installed from PyPI, and no record said that this deviation went to the author | The deviation was reported to the author and is in the plan ("After M5"). The M1 of the second candidate compares the wheel with a run of A1 made with 1.5.0 installed from PyPI, as the plan writes C2, and with the run of 24 November, and the two runs of 1.5.0 with each other: all three identical (`candidate2/M1_C2.txt`, `candidate2/M1_C2_against_a1_rel2.txt`, `candidate2/M1_C2_two_runs_of_1.5.0.txt`). The CHANGELOG says what was compared |
| 5 | The facts of the publication of 1.5.0 that this branch recorded had no committed record | 1280b71: `../../results_1.5/release/publish/after/`, the publication read back from PyPI, GitHub and `/venv15p` (`publication.txt`, by `read_publication.sh`), and the two refusals, word for word (`refusals.txt`); the missing times of the CI runs added to that `ci_runs.txt` |
| 6 | "`mse_train` was 1,000 too large" holds only when the target is not rescaled; the condition is wider than "a constant" | The CHANGELOG: 1,000 in the units of the search, 1,000 × 10^(2k) for a target the search divides by 10^k, and the condition, predictions that vary by less than 1e-6 on the training rows |
| 7 | No record showed the suite run after each correction, as step 2 of the plan asks; the corrections were committed 14 to 36 s apart | Reported to the author as a deviation, and in the plan. The suite was run afterwards at each of the eight commits, the tests first included: at each, the only failures are the tests of the corrections not yet made (`m5/after/suite_at_each_commit.*`). In the round after M5, the suite ran after each correction (`m5/after/suite_after_each_m5_correction.txt`), and the CI failed the same tests at each commit, in each of its 8 jobs (`candidate2/ci_runs.txt`) |
| 8 | C4: "the same formula in all 205"; the records keep the first 160 characters | `results_1.5.1/README.md`: the same first 160 characters |
| 9 | `CITATION.cff` states the date of 1.5.0 as the date of 1.5.1, before gate 16 decides it | The release README says that the date is set at gate 16 |
| 10 | "GitHub's pages and its API list the tags without regard to case, so they show `v1.5.0` alone"; "the earlier tags are `v0.9.0` to `v1.4.0`" | 1280b71: the release on `v1.5.0` is listed once; git and the API of the tags list both tags; the 17 earlier tags, `v0.2.0` to `v1.4.0` |
| 11 | "All 20 fail, each for the reason the audit gives": units given as text to `audit_pareto` were added by the plan | `results_1.5.1/README.md`: for the reason the audit or the plan gives |
| 12 | "Option 7 runs once GP_ELITE is installed": the record shows only that it reaches the API | The second review found it failing after the fit under 30 rows (its finding 1). The code (6429c80), and a test that runs option 7 to its end with a real fit |
| 13 | `extrapolate_feature` out of range: with several restarts, -1 ran and returned a model, read from the end | The CHANGELOG and the comment of the code (d787b85) say it |
| 14 | The units pages do not name `feature_names=`, nor say that an empty group is refused | fe9153a: both pages name it, and say that an empty group, an operator and a key past the last column (when the names are known) raise |
| 15 | "Up to 1.5.1 the import has no effect" can read as corrected in 1.5.1 | fe9153a: "In 1.5.1 and before" / "jusqu'à la 1.5.1 incluse" |
| 16 | The console, "same result": `compare_a1.py` compares only the labels of the lines of the result, not the formula and the constant printed after them | The READMEs say what `compare_a1.py` compares. `candidate2/console_lines.py` compares the lines whole; it finds them identical in `a1_rel2`, `a1_151` and `a1_151r`, and in the two runs of the M1 of the second candidate, `a1_150p` and `a1_151r2` (`candidate2/M1_C2_console_lines.txt`) |
| 17 | "Alone on the machine", "median of 20" and the end of M4 have no committed record | The READMEs say what the records show: the median of 20 imports is the only figure kept, the end of M4 is the time of its last file on disk. The M1 of the second candidate writes the load of the machine and the Python processes running before C4, and the load after it (`candidate2/M1.log`): before, 3.07 over the last minute, A1 having run its fits four at a time until it ended at 14:32, and no Python process running (the one listed had ended, `<defunct>`); after, 1.00, C4 running one fit at a time |
