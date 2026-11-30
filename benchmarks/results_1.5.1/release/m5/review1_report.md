# M5, review 1: the claims of the documents against the records

- **HEAD reviewed:** 00f6209, branch `claude/peaceful-knuth-4q7m4p`, against
  1771664 (the merge of 1.5.0). During the review HEAD moved to a2d4660,
  through four commits made by the coordinator, not by me: 7a33c4e, 98f4921,
  8e1286e and a2d4660. They save snapshots of the reviews' work files and
  change no file outside `results_1.5.1/release/m5/`, so the documents and
  records reviewed are those of 00f6209.
- **Date:** 30 November 2026.
- **Claims checked:** 160, listed one per line with their verdict and
  evidence in `review1/claims_ledger.txt`:
  - `CHANGELOG.md`, the 1.5.1 entry: 25;
  - `CITATION.cff`: 2;
  - the six pages: 18. Each of the 15 claims of `docs/usage.md`,
    `docs/units.md` and `docs/features.md` was checked in English and in
    French, and each pair of pages was compared;
  - `PLAN.md`: 15;
  - `results_1.5.1/README.md`: 32;
  - `release/README.md`: 32;
  - `release/ci_runs.txt`: 16;
  - what this branch added to `results_1.5/release/README.md` (16) and to
    its `ci_runs.txt` (4).
- **Figures recomputed:** 94.
  - **C4:** totals, ratios, job counts and same-formula counts of the two
    runs, from `c4_a3_timing.jsonl` and `release/M1_C4_timing.jsonl` (8).
  - **C2:** 13 configurations, 615 and 400 records, the console and the
    constant models, for the criteria run (`a1_runs/a1_151`, against
    `results_1.5/split/a1/runs/a1_rel2`) and for the M1 run, which is only
    on the machine (`/home/user/a1_151r`) (10).
  - **The units comparison:** from `checks/units_1.5.0.json` and
    `checks/units_1.5.1.json` (6).
  - **Test counts:** from `c1_*`, `c3_pytest_*`, `M1_tests.txt`,
    `m4/pytest_*`, 1.5.0's `candidate2/m4` and `M1_A4.txt`, and the test file
    (10).
  - **CI:** run rows, job ids, summary lines, durations and pytest versions,
    against the GitHub API and the logs of 19 jobs (15).
  - **SHA-256:** the 29 files of `environments.txt` against
    `git show f3eb5d3:…`, and the wheel and source archive still in the
    build folder on the machine (31).
  - **Clock times:** from the logs and `git log` (5).
  - **The publication of 1.5.0:** facts checked outside the repository
    (9).
- **Method:** read-only scripts, run with `python3 -I` and
  `PYTHONDONTWRITEBYTECODE=1`. They never import `gp_elite` and run no fit:
  the code is read as text or with `ast`, the records are read, and the
  history comes from `git log`, `git show` and `git diff`. Each script's
  output is beside it in `review1/`:
  - `c4_timing.py`, `a1_compare.py`, `console_lines.py`, `units_check.py`,
    `truncation.py`: recompute C4, C2, the console comparison, the units
    check and the formula cut;
  - `env_check.py`: the SHA-256 and what the candidate changes;
  - `venv15p_check.py`: the 1.5.0 installed from PyPI;
  - `feature_index_ast.py`: correction 5, read with `ast`;
  - `en_fr.py`: the two languages, sentence by sentence;
  - `ci_runs_check.py`, `ci_logs.sh` and `gh_reads.sh`: the CI and the tags;
  - `claims_ledger.txt`: every claim checked.
- **Read outside the repository** (each one labelled so in the scripts and
  outputs):
  - GitHub, through `gh api` GET requests only, plus one
    `git ls-remote --tags origin`, a read through git whose output was not
    kept;
  - `/home/user/a1_151r`;
  - the files of `/venv15p` (read as bytes);
  - the build folder of the wheel in the scratchpad.

  PyPI was not queried.
- **Independence:**
  - I read nothing under `results_1.5.1/release/m5/` but my own folder. At
    the start that folder held only `review1/`, and the listing of 7a33c4e
    was filtered (it touches no file outside `review1/`).
  - A `grep` over `results_1.5/release/` printed three lines of the work
    files of 1.5.0's own reviews (`results_1.5/release/m5/…`), which are not
    this release's. I used nothing from them.
  - The scratchpad is shared with the session that made the release.
    `build.sh` and `m4/run.sh` used it. I read only the built wheel and
    archive there, and wrote the job logs there.

## What holds

Every figure I could recompute matches its record: I found no wrong figure.

**C4.** The criteria run gives 693.10 s and 696.08 s, a ratio of 1.004300.
M1 gives 695.05 s and 693.08 s, a ratio of 0.997166. Each run has 205 jobs
(41 equations × 5 seeds). The A/B order alternates as `time_a3.py` says, and
the formula is the same in all 205 jobs, as far as the records keep it.

**C2.** On the committed criteria run, and on the M1 run that is only on
the machine:
- the 13 configurations are identical;
- the 615 and 400 records are identical field by field, and no job is
  missing;
- the console's result lines and formula are identical;
- no model is a constant.

So "no `mse_train` differs" follows.

**The units comparison.** 4,702 texts, of which 4,108 parse with 1.5.0 and
4,078 parse the same with 1.5.1. The other 30 are 2 empty groups and 28
texts with an operator before `)`; 1.5.0 made each of them a dimension `)`.

**The tests.**
- 20 fail on 1.5.0.
- 299 pass under each Python, on the machine and in M4.
- M1 passes 96 tests: the 76 of the door and the 20 of the corrections.
- The suite of 1.5.0 had 279 tests.

**The candidate.** The 29 SHA-256 of `environments.txt` equal those of the
files of f3eb5d3. The wheel and the archive have the listed digests.
f3eb5d3 changes only the version and the CHANGELOG.

**The CI.** The 10 rows of `release/ci_runs.txt` and the 7 rows added to
1.5's agree with the API. All 16 red jobs show "20 failed, 279 passed" or
"5 failed, 294 passed", and the five failing tests are those of the
corrections 5, 7 and 9. Job ids, durations and pytest versions are as
written. The run on main ended before 08:44, and the tag runs are green.

**The order the plan asks.**
- The tests (2ce686a) were committed before the corrections.
- One commit per correction.
- `run_criteria.sh` was committed 2 s before its run began, and the M1 and
  M4 scripts before theirs.

**The code.** The descriptions of the corrections 2, 4, 7 and 9 match the
code, except the malformed `(*)`. So do the defects left for 1.6, and what
`seed=None` gives.

**The two languages.** The English and French pages agree sentence by
sentence and figure by figure. No finding is of the kind "the two
languages differ".

The findings below are of three sorts:
- a guarantee that the code does not give (1);
- records that are not committed (2, 5, 7, 17);
- sentences that say more than their record shows, or are worded loosely.

## Findings, by weight

| # | document and line | the claim | what the record or the code shows (with the file) | kind |
|---|---|---|---|---|
| 1 | `CHANGELOG.md` L24-25; `PLAN.md` L54-55; docstring `gp_elite/dimensions.py` L200-201 | "a key that names no feature raises `ValueError`, where the feature was taken as dimensionless" | `_feature_index` (`dimensions.py` L153-174) checks no upper bound. It returns as is: an integer ≥ 0 (L159-162), `X[i]` (L164-165), `Xi` (L168-169) and a digit string (L170-171). It never uses the number of features, not even when `audit_pareto` passes the result's names (L227). So a key past the last column is accepted without error, for instance `{2: "kg"}` or `{"X2": "kg"}` for a 2-column problem. The feature it was meant for stays dimensionless through `_leaf_dim` (L90, `feat_dims.get(…, DIMENSIONLESS)`). Point 5 of the audit thus remains for such keys, and no test covers them: the only test of refusal passes a name without `feature_names` (`tests/test_corrections_1_5_1.py` L107-109). Evidence: `review1/feature_index_ast.txt`. | says more than the records show (the code contradicts it) |
| 2 | `release/README.md` L24-29; `PLAN.md` L123-124 ("Records: … the runs of C2 and their comparisons") | M1: C2 "all identical", the 13 configurations, the 615, the 400 and the console (`M1_C2.txt`) | Only the summary `M1_C2.txt` is committed. The raw run it compares, `/home/user/a1_151r` (`run_m1.sh` L20-21), is in no committed file (`git ls-files`). So the main measurement of the release cannot be recomputed from a committed record. Both of the precedents are committed: the criteria run (`a1_runs/a1_151`) and the M1 run of 1.5.0 (`results_1.5/split/a1/runs/a1_rel2`). Recomputed from the copy on the machine, outside the repository, the claim holds (`review1/a1_compare.txt`). | no committed record |
| 3 | `docs/units.md` L24-25 and L27-28; `docs/fr/unites.md` L25-26 and L28-29; also `results_1.5.1/README.md` L23-26 | "A malformed string … raises an error instead of being guessed"; since 1.5.1, a number "raises an error like the others"; "4,078 parse the same" | The check of correction 4 records `"(*)"` → `{"*": 1.0}` under 1.5.1 as under 1.5.0 (`checks/units_1.5.1.json`, key `"(*)"`). It is the one text of the 4,106 that 1.5.1 parses whose dimension is not a name (`review1/units_check.txt`). It is malformed, still becomes a dimension of its own, and is counted among the "4,078 [that] parse the same". By the code, `"(/)"` and `"(^)"` take the same path: `factor()` in `dim_search.py` reads an operator after `(` as a unit through `unit()`, which makes any unknown token a dimension (`dimensions.py` L274-281). | says more than the records show |
| 4 | `CHANGELOG.md` L32-33; `release/README.md` L18-19; `PLAN.md` L89-90 | "Measured beside 1.5.0 from PyPI, the models are the same"; "The comparison is 1.5.0 installed from PyPI (`/venv15p`)"; C2 "Against 1.5.0 from PyPI" | The models of C2, in the criteria and in M1, were compared with `a1_rel2`. That is the run of 24 November, of the wheel of 1.5.0's second candidate, in `/venv15r2` (`a1_rel2/engine.txt`; `started.txt` 2026-11-24T16:56:14Z; `run_criteria.sh` L5-8; `run_m1.sh` L7-9). Only C4 ran 1.5.0 from PyPI. `results_1.5.1/README.md` L41-43 says so; the CHANGELOG does not. No record says that this deviation from the plan went to the author (`PLAN.md` L10). The files are the same: the 29 files of `/venv15p` equal those of 96ce1b6 (outside the repository, `review1/venv15p_check.txt`). But the repository's record of that link is finding 5. | imprecise or stale wording |
| 5 | Added by this branch to `results_1.5/release/README.md`: L184-190, L191-192, L199-200 and L203-204. `results_1.5/release/ci_runs.txt` L101-103. Relied on by `results_1.5.1/README.md` L41-43 and `release/README.md` L25-26 | Each of these: published on PyPI at 08:44 UTC "after the run on `main` had ended green"; "Their SHA-256 on PyPI are those of" `publish/files.txt`; the page's description is the README; the 29 files of `/venv15p` are "identical to those of `main`"; the release's two files have those SHA-256; runs 46386903922 and 46386903846 are green; the removal was refused (HTTP 403) | None of these has a committed record. `publish/files.txt` records the local build only. `ci_runs.txt` was read at 08:57, before the tag v1.5.0 existed. Its rows for 46385176224, 46378472116 and 46376811655 lack the "updated" column of its header, so the end of the run on main is not recorded. What I could check outside the repository holds (`review1/gh_tags_release.txt`, `ci_runs_check.txt`, `venv15p_check.txt`): main's run ended at 08:09:59Z; the release, published at 08:50:40Z, carries the digests of `files.txt`; both runs on v1.5.0 are green, created at 09:02:48Z; the 29 files of `/venv15p` equal those of 1771664. PyPI was not queried. The 1.5.1 sentence "whose 29 files of `gp_elite/` are those published on PyPI" rests on these. | no committed record |
| 6 | `CHANGELOG.md` L9-11 (also `PLAN.md` L30-34) | "`mse_train` of a model that is a constant … it was 1,000 too large" | This holds only when the engine does not rescale the target. `_pure_mse` adds 1,000 in the units of the search (`scoring.py` L222-223). The API then multiplies `mse_train` by `y_scale`² (`api.py` L1008 at HEAD, L965 at 1771664), where `y_scale` is 10^k for a target whose spread (or \|y\|, if constant) is outside [1e-3, 1e3] (`scoring.py` L236-253). For a constant target of 5,000 the excess in 1.5.0 was 1,000 × 10^8 = 1e11. Also, the condition is that the predictions vary by less than 1e-6 (standard deviation) on the training rows (`api.py` L989), which is wider than "a model that is a constant". | imprecise or stale wording |
| 7 | `PLAN.md` L79-80; `release/README.md` L53-54; `release/ci_runs.txt` L23 | the corrections "one commit each, after which its tests pass and the whole suite passes"; the two red runs are "as the plan wants them" | No record shows a run of the suite after 1dc3886, 792e24e, 0cad0c4, cedd715 or 6a34791. The seven corrections were committed at 09:07:34, 09:07:52, 09:08:11, 09:08:47, 09:09:23, 09:09:37 and 09:12:51 (`git log`), 14 to 36 s apart for the first six. The suite takes 166 to 221 s on the machine (`c3_pytest_*.txt`). The CI ran only on 2c258f2 (5 failed) and 3cae5f7 (green). The plan says nothing of CI runs. Its step 2 asks for the whole suite to pass after each correction, which the red run on 2c258f2 does not show. | no committed record |
| 8 | `results_1.5.1/README.md` L39 | C4: "the same formula in all 205" | The records keep the first 160 characters of a formula (`phase1_bench.py` L312), and `time_a3.py` compares those. In 25 of the 205 jobs the formula reaches that length, in 6 problems: I.11.19, I.37.4, I.50.26, III.10.19, III.17.37 and III.9.52 (`review1/truncation.txt`). `release/README.md` L33-34 says it precisely: "the same first 160 characters". | says more than the records show |
| 9 | `CITATION.cff` L14-15 | `version: 1.5.1`, `date-released: 2026-11-30` | Gate 16 decides the date of 1.5.1 (`PLAN.md` L118). The message of f3eb5d3 says "The date of CITATION.cff … come[s] at gate 16". Yet the file already states a release date, the one of 1.5.0, and no document says that it is provisional. | imprecise or stale wording |
| 10 | Added by this branch to `results_1.5/release/README.md`: L200-201 and L194 | "GitHub's pages and its API list the tags without regard to case, so they show `v1.5.0` alone"; "the earlier tags are `v0.9.0` to `v1.4.0`" | The REST API lists V1.5.0. `GET repos/…/git/refs/tags` gives `refs/tags/V1.5.0` → 1771664 as its first entry. `GET repos/…/tags?per_page=100` lists V1.5.0 last, after v0.2.0. Read outside the repository at 12:36 UTC (`review1/gh_tags_release.txt`); the web pages were not checked. The earlier tags go back to v0.2.0: 17 tags, all with a lowercase v. | says more than the records show |
| 11 | `results_1.5.1/README.md` L9-11 | on 1.5.0 "all 20 fail, each for the reason the audit gives" | `test_5_audit_pareto_reads_units_as_text_and_the_names_of_the_result` fails with "AttributeError: 'str' object has no attribute 'get'" (`c1_new_tests_on_1.5.0.txt` L35). The cause: 1.5.0's `_eq` reads the target unit given as text, `"kg*m/s"`, as if it were a dict (`dimensions.py` at 1771664, L38-40). The audit's point 5 is about names; units given as text to `check_dimensions` and `audit_pareto` were added by the plan (`PLAN.md` L53). | says more than the records show |
| 12 | `CHANGELOG.md` L28-29 | "option 7 of the console (forecasting) runs once GP_ELITE is installed" | The record is `test_9` (`tests/test_corrections_1_5_1.py` L137-155). It shows that option 7 reaches `api.symbolic_regression`, replaced there by a stub that raises, with `extrapolate_feature="t"`. No record shows option 7 run to its end, with the fit and the forecast it prints. `results_1.5.1/README.md` L21 says what was checked: "imports the API of the package". | says more than the records show |
| 13 | `CHANGELOG.md` L16-17 | "out of range, it was ignored without a word with one restart, and raised `IndexError` after every restart with several" | Take -1, which 1.5.1 also refuses. With `restarts=2`, 1.5.0 ran and returned a model: the choice among restarts read -1 as the last column (`results_1.5/release/audit/check_api.txt`, D: "extrapolate_feature=-1 restarts=2: ran, X1 * \|X0\|"; audit README point 3). | imprecise or stale wording |
| 14 | `docs/units.md` L27-28; `docs/fr/unites.md` L29-30 | "`check_dimensions` and `audit_pareto` read the same forms, and a feature given by its name" | `check_dimensions` reads a name only through the new argument `feature_names=` (`dimensions.py` L166-167). Without it, a name raises `ValueError` (L172-174; test at `tests/test_corrections_1_5_1.py` L107-109). The pages do not name the argument, which the CHANGELOG (L23) does. Nor do they say that an empty group is now refused (CHANGELOG L20). | imprecise or stale wording |
| 15 | `docs/features.md` L55; `docs/fr/caracteristiques.md` L57 | "Up to 1.5.1 the import has no effect" / "Jusqu'à la 1.5.1, l'import n'a pas d'effet" | "Up to 1.5.1" can be read as "until 1.5.1", that is, corrected in 1.5.1. In fact 1.5.1 keeps the defect (`CHANGELOG.md` L38-41, `PLAN.md` L68-71). "In 1.5.1 and before" or "jusqu'à la 1.5.1 incluse" would not be ambiguous. The two languages agree with each other. | imprecise or stale wording |
| 16 | `results_1.5.1/README.md` L37; `release/README.md` L28; `c2_a1.txt` and `M1_C2.txt` L20 | the console: "same result" | `compare_a1.py` keeps only the group its pattern captures (`results_1.5/split/compare_a1.py` L68, L76), here "force =" and "Deduced constant". It does not compare the formula and the constant printed after them, although its docstring says it does (L10-11). The formula is compared through `gp_elite_best.txt`; the deduced constant (250, [kg / s^2]) is not. The full lines are identical in `a1_rel2`, `a1_151` and `a1_151r` (`review1/console_lines.txt`). So the claim holds on the raw runs, but not on the comparison that records it. | says more than the records show |
| 17 | `results_1.5.1/README.md` L39; `release/README.md` L30, L35 and L46-47 | "alone on the machine"; the import, "median of 20"; M4 "to 11:36 UTC (its last file written at 11:36:54)" | No record gives the load of the machine: `criteria.log` and `M1.log` give the start, the steps and the boot time only. `time_a3.py` keeps the median of the 20 import times, not the times themselves. `m4/summary.txt` gives the start of M4 (11:27) and no end, and file times are not committed. On disk, `summary.txt` was last written at 11:36:54, which agrees. | no committed record |
