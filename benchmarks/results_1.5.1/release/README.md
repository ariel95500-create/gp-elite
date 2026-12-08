# Measurements of the release 1.5.1

What `../PLAN.md` asks before gate 16 ("The release of 1.5.1"), as it was
measured. The machine has 4 cores of an Intel Xeon (`M1.log`). Every fit
runs in its own process with `PYTHONHASHSEED=0` and one BLAS thread, but
configuration M_twice of A1, which runs two fits in one process by design.

## The release candidate

Commit f3eb5d3 carries the engine measured by the criteria (3cae5f7, the
seven corrections) and changes only the version number, in
`pyproject.toml`, the version `gp_elite` gives when it runs from the
sources, and `CITATION.cff`, and opens the CHANGELOG. Its wheel and source
archive were built with `uv build` from a clean export (`build.sh`, 30
November at 10:26 UTC). `environments.txt` gives their SHA-256, the SHA-256
of each of the 29 files of `gp_elite/` in the wheel, each equal to the file
of the commit, and the packages of `/venv151r`, the wheel alone with the
packages of `/venv14p` (Python 3.11.18). C4 compares it with 1.5.0
installed from PyPI (`/venv15p`); C2 with the run of 24 November of the
wheel of 1.5.0, whose files are those on PyPI, a deviation from the plan
reported to the author (`../PLAN.md`, "After M5"). `CITATION.cff` keeps the
date of 1.5.0 until gate 16 sets the date of 1.5.1.

## M1, C2 and C4 on the wheel (30 November 2026, 10:26 to 11:27 UTC)

`run_m1.sh`, one step after the other (`M1.log`):
- **C2, the same models:** A1 of 1.5 in full, compared with the run of the
  wheel of 1.5.0 (`../../results_1.5/split/a1/runs/a1_rel2`, whose 29 files
  of `gp_elite/` are those published on PyPI): all identical, the 13
  configurations, the 615 fits of F41, U41 and F41N1 with the defaults, the
  400 of the TP diagnostic and the console (`M1_C2.txt`; the raw run,
  `a1_runs/a1_151r`). `compare_a1.py` compares the 13 configurations whole,
  the records field by field with their formulas to the first 160
  characters, and the labels of the lines of the result of the console with
  the formula it writes; those lines are identical whole too
  (`candidate2/console_lines.py`). No model is a constant, so no
  `mse_train` differs.
- **C4, the speed, with no other work of the release running (the load of
  the machine was not recorded):** F41 with the defaults, 205 fits
  per engine, the two engines interleaved fit by fit: 695.0 s for 1.5.0,
  693.1 s for the wheel, a ratio of 0.9972, within the 3 % of the
  criterion; the same first 160 characters of the formula in all 205 jobs,
  which is what the records keep (`M1_C4.txt`, `M1_C4_timing.jsonl`). The
  import of `gp_elite`, beside: 0.107 s and 0.114 s (median of 20); on the
  working tree, an hour earlier, 0.098 s and 0.099 s (`../c4_a3.txt`).
- **The tests of the door and of the corrections,** from the tests of the
  candidate, against the installed wheel: 96 passed (`M1_tests.txt`).

## M4, tests

`m4/run.sh`, as for 1.5.0: the test suite of f3eb5d3, copied alone into an
empty folder, against the wheel of the candidate, installed in a fresh
environment for each of Python 3.9.25, 3.11.18 and 3.14.6 with the pins of
the M4 of 1.4 (`m4/requirements_*.txt`), each importing the installed
1.5.1, from 11:27 UTC (`m4/summary.txt` records the start; its last file
was written at 11:36:54, by its time on disk, which is not committed): 299
tests pass under each of the three, the 279 of 1.5.0 and the 20 of the
corrections (`m4/summary.txt`, `m4/pytest_*.txt`). `twine check --strict`
passes for the wheel and the source archive (`m4/twine_check.txt`).

The **Tests** workflow of the repository is green from 3cae5f7, the last
correction, to 9f16d56, on every commit of the branch that has a run, the
candidate f3eb5d3 included. Two earlier runs are red, as the order of the
plan makes them, the tests before the corrections: on 2ce686a, the tests of
the corrections committed before any correction, and on 2c258f2, pushed
with the corrections 1 to 4 only, where under Python 3.11 the five tests of
the corrections 5, 7 and 9, not yet made, fail and the 294 others pass.
`ci_runs.txt` lists the runs of the branch since its restart on main,
read after the last of them had ended (9f16d56, green), with the summary
lines of the red jobs; the runs after it are in `candidate2/ci_runs.txt`
("The second candidate", below).

## M5, two independent reviews

Both ran on HEAD 00f6209, each by an agent that had seen neither the work
nor the other review, as since 0.9; both stopped on a usage limit of the
session at about 11:59 UTC and were resumed at 12:32 UTC, each from where it
stopped:
- the claims of the documents against the records (`M5_review1.md`): 160
  claims checked and 94 figures recomputed, none wrong, and the two
  languages agree; 17 findings, among them two guarantees the code did not
  give, records not committed (the raw run of M1, the facts of the
  publication of 1.5.0), and sentences that said more than their record;
- the corrections themselves (`M5_review2.md`): no correction changes a
  model at equal inputs, and the `gp_elite/` of 1771664 is the 1.5.0 on
  PyPI; 12 findings, among them option 7 of the console failing after the
  fit under 30 rows, a key past the last column taken without a word, an
  operator read as a unit, the warning of an inexact formula moved into the
  package by the wrapper of correction 2, and tests that would pass 9 of 14
  wrong corrections.

The findings that touch the code were corrected in a round of their own,
below; the documents were corrected, and the missing records committed
(`M5_review1.md`, `M5_review2.md` say what was done for each finding).

## After M5: the round of corrections

`../PLAN.md`, "After M5", written with the tests of the round before any
change of the code (5004732):
- **The tests first:** 26 tests added to `tests/test_corrections_1_5_1.py`
  and 6 in `tests/test_corrections_1_5_1_unchanged.py`. On the first
  candidate 26 fail and 26 pass; on 1.5.0 from PyPI 46 fail and the 6 of
  `_unchanged` pass, as each was written to
  (`m5/after/new_tests_before_their_corrections.txt`).
- **Then the corrections,** one commit each: a0a7960 (correction 2, in the
  body of the function), d787b85 (3), 9e903ee (4), 4606ce4 (5), 6429c80
  (9) and fb82ec2 (7). After each the whole suite ran on the commit
  exported alone; the only tests that fail are those of the corrections not
  yet made, down to none at fb82ec2
  (`m5/after/suite_after_each_m5_correction.txt`).
- **The checks of the round:** the texts of units read again (of 4,702,
  `(*)` alone changes, from a dimension to refused;
  `m5/after/units_round.txt`); the mutants of the second review made again
  on the corrected code, with 7 more, all 21 caught
  (`m5/after/mutants_again.txt`).
- **The probes of the second review,** its scripts s03 to s10, run again
  unchanged but for the engine on the wheel of the second candidate
  (`m5/after/review2_again.sh`, `m5/after/review2_again/`): each correction
  does what `M5_review2.md` says. On a first build, from 73b8aa7, they
  printed the message of an index past the last column as "2 names no
  feature of the 2: an index goes from 0 to the number of features minus
  one", which the commit message of fddf51b quotes; fddf51b changes only
  that message, which reads "2 names no feature: there are 2 features, so
  an index goes from 0 to 1", the suite passing there too (331 tests,
  `m5/after/suite_after_each_m5_correction.txt`), and the second candidate
  was built again from it, the probes run again on that build.

## The second candidate

Commit fddf51b, the version still 1.5.1. Its wheel and source archive were
built as those of the first, with `uv build` from a clean export
(`candidate2/build.sh`, 30 November at 13:22 UTC);
`candidate2/environments.txt` gives their SHA-256, the SHA-256 of each of
the 29 files of `gp_elite/` in the wheel, each equal to the file of the
commit, and the packages of `/venv151r2`, the wheel alone with the packages
of `/venv14p` (Python 3.11.18). The first build, from 73b8aa7 (3ba0dfc),
was replaced, its message of correction 5 being the former one.

### M1 (30 November 2026, 13:28 to 15:02 UTC)

`candidate2/run_m1.sh`, one step after the other (`candidate2/M1.log`):
- **C2, the same models:** A1 of 1.5 in full, run with 1.5.0 installed
  from PyPI (`/venv15p`), as the plan writes C2, then with the wheel: all
  identical, the 13 configurations, the 615 fits of F41, U41 and F41N1 with
  the defaults, the 400 of the TP diagnostic and the console
  (`candidate2/M1_C2.txt`). The wheel is identical as well to the run of 24
  November (`candidate2/M1_C2_against_a1_rel2.txt`), and so are the two
  runs of 1.5.0 to each other (`candidate2/M1_C2_two_runs_of_1.5.0.txt`).
  The lines of the result of the console are identical whole in the three
  runs (`candidate2/M1_C2_console_lines.txt`). The raw runs:
  `candidate2/a1_runs/`.
- **C4, the speed:** F41 with the defaults, 205 fits per engine, the two
  engines interleaved fit by fit, 1.5.0 from PyPI against the wheel: 710.1 s
  and 709.0 s, a ratio of 0.9985, within the 3 % of the criterion; the same
  first 160 characters of the formula in all 205 jobs
  (`candidate2/M1_C4.txt`, `candidate2/M1_C4_timing.jsonl`). The import of
  `gp_elite`, beside: 0.107 s for both (median of 20). The load of the
  machine before C4: 3.07, 3.78 and 3.93 over 1, 5 and 15 minutes, A1
  having run its fits four at a time until it ended at 14:32, and no Python
  process running (the one listed had ended, `<defunct>`); after it: 1.00,
  1.00 and 1.39, C4 running one fit at a time (`candidate2/M1.log`).
- **The tests of the door and of the corrections,** from the tests of
  fddf51b, against the installed wheel: 128 passed
  (`candidate2/M1_tests.txt`).
- **The texts of units** read by the wheel (`candidate2/units_wheel.txt`):
  of the 4,702 texts the first candidate read, only `(*)` changes, from a
  dimension to refused; of the 4,108 that 1.5.0 parses, 4,077 parse the
  same, the 31 others are refused (the 30 malformed texts of the criteria
  and `(*)`), and none gets another dimension. The texts gathered from the
  repository now include one more, `speed`, from the new tests, which the
  wheel reads as a dimension of its own.

The total time of the 13 configurations, one run of each, which no
criterion uses, is 22.3 s for 1.5.0 and 27.0 s for the wheel
(`candidate2/M1_C2.txt`), the difference in E_minmax, I_sklearn and
L_standard. It follows the environment, not the engine
(`candidate2/first_runs.sh`, run alone on the machine after M4, and
`candidate2/first_runs.txt`). These three configurations import parts of
scikit-learn inside the time they measure, and `speed_equivalence.py` runs
each configuration without writing bytecode. The environment of 1.5.0 held
most of that bytecode since 09:45 (the 405 files of SciPy and 86 of the 107
of scikit-learn that these imports write); that of the wheel, new, wrote
them at 14:01, after its 13 configurations had run (the dates of the `.pyc`
files). In two new environments, the 13 configurations take 26.9 s to
27.5 s with either engine, twice, and 22.2 s with 1.5.0 and 22.6 s with the
wheel once that bytecode is written; the models of the six runs are
identical. The runs before agree: 27.0 s for 1.5.0 on 24 November
(`a1_rel2`) and 26.9 s for the first candidate (`a1_151r`), in
environments that wrote that bytecode during their A1, and 22.4 s for the
working tree in the criteria (`a1_151`), whose environment held it since 24
November.

### M4 (30 November 2026)

`candidate2/m4/run.sh`, as for the first candidate: the test suite of
fddf51b, copied alone into an empty folder, against the wheel, installed in
a fresh environment for each of Python 3.9.25, 3.11.18 and 3.14.6 with the
pins of the M4 of 1.4 (`candidate2/m4/requirements_*.txt`), each importing
the installed 1.5.1, from 15:03 UTC (`candidate2/m4/summary.txt` records
the start; its last file was written at 15:14:02, by its time on disk,
which is not committed): 331 tests pass under each of the three, the 279 of
1.5.0 and the 52 of the corrections (`candidate2/m4/summary.txt`,
`candidate2/m4/pytest_*.txt`). `twine check --strict` passes for the wheel
and the source archive (`candidate2/m4/twine_check.txt`).

### The CI

`candidate2/ci_runs.txt`, written by `candidate2/ci_runs.py` at 17:39 UTC
after the last run had ended, lists the runs of the **Tests** workflow after
those of `ci_runs.txt`, from 00f6209 to 5f191e3. The runs of the round
after M5 are red from 5004732 to 6429c80, as the order of the plan makes
them, the tests before their corrections: in each of their 8 jobs the
failing tests are those that the suite run on this machine failed at the
same commit, 26 at 5004732 and at 6ad0d75 (those of the first candidate),
then 23, 17, 11, 2 and 1. From fb82ec2 on, the 18 runs are green in their 8
jobs, the candidate fddf51b included, each passing 331 tests in its job
py3.11 / ubuntu-latest. 0e54764, fe9153a and 66e2e1f change only `*.md`
files, which the workflow ignores, and have no run.

## Gate 16 (30 November to 3 December 2026)

The author received the measurements of the two candidates and why there
are two; the two reviews of M5, what each found and what was done
(`M5_review1.md`, `M5_review2.md`); the two deviations from the plan, and
that the second candidate compares C2 with a run of 1.5.0 installed from
PyPI and that its round ran the whole suite after each correction; and the
changes a user can see, which the CHANGELOG lists: inputs that 1.5.0 took
without a word now raise `ValueError`, a script that draws its data after a
fit gets other data than with 1.5.0, and so other models, the `mse_train`
of a constant model loses the penalty of the search, and option 7 of the
console runs.

He decided on 3 December 2026:
- 1.5.1 is published as measured, the second candidate (fddf51b);
- its name he left to me: "Grout", the mortar set between the tiles of a
  mosaic, which fills the gaps and leaves the picture as it was: 1.5.1
  closes gaps that 1.5.0 "Mosaic" left open, and changes none of its
  models.

`CITATION.cff` is dated 3 December 2026, the day of the decision; the paper
does not change. The files to publish are built again from the commit of
this decision (`publish/`).

## Publication (3 December 2026)

- **The merge.** The pull request of the release (#14) was merged into
  `main` at 07:55:40 UTC by a merge commit, 8371208, whose parents are
  1771664 and 0ef1d28 and whose tree is that of 0ef1d28. The **Tests**
  workflow is green for 0ef1d28, on its push and on the pull request, and
  for the merge commit on `main`, whose run ended at 08:02:21.
- **PyPI.** The author published the two files on 3 December 2026 at 08:10
  UTC (08:10:14 and 08:10:16), after the run on `main` had ended green.
  Their SHA-256 on PyPI are those of the files built from e407627
  (`publish/files.txt`), and the description of the page is the README of
  e407627, character for character. gp-elite 1.5.1, installed from PyPI by
  uv in a fresh environment here (`/venv151p`, with the packages of
  `/venv14p`), imports as 1.5.1, and its 29 files of `gp_elite/` are
  identical to those of `main` (8371208), so to those of the second
  candidate that M1 and M4 measured.
- **The release page.** The release `1.5.1 "Grout"` on GitHub was
  published at 08:13:50 UTC with the two files, whose SHA-256 are those of
  `publish/files.txt`. Its tag, `v1.5.1`, with a lowercase v as every
  earlier tag but `V1.5.0`, is on the merge commit 8371208. The **Tests**
  workflow is green on the tag, and so is the **Draft PDF** workflow of the
  paper.

These facts were read back at 08:19 UTC (`publish/after/publication.txt`,
by `publish/after/read_publication.sh`).

## Files

- `build.sh`, `environments.txt`, `run_m1.sh`, `M1.log`, `M1_C2.txt`,
  `M1_C4.txt`, `M1_C4_timing.jsonl`, `M1_tests.txt`, `a1_runs/`, `m4/` and
  `ci_runs.txt`: the first candidate (f3eb5d3).
- `M5_review1.md`, `M5_review2.md`: what was done for each finding;
  `m5/review1_report.md`, `m5/review2_report.md` and their folders: the
  reports and the scripts of the reviews; `m5/after/`: the round of
  corrections after M5, its suites and its checks, and the probes of the
  second review run again.
- `candidate2/`: the second candidate (fddf51b): its build, M1, M4, the
  total time of A1 (`first_runs.*`) and the CI of the round (`ci_runs.*`).
- `publish/`: the files to publish, built from the commit of gate 16;
  `publish/after/`: the publication read back from PyPI, GitHub and
  `/venv151p`.
