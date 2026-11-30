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
correction, on every commit of the branch that has a run, the candidate
f3eb5d3 included. Two earlier runs are red, as the order of the plan
makes them, the tests before the corrections: on 2ce686a, the tests of the
corrections committed before any correction, and on 2c258f2, pushed with
the corrections 1 to 4 only, where under Python 3.11 the five tests of the
corrections 5, 7 and 9, not yet made, fail and the 294 others pass. `ci_runs.txt` lists the runs of the branch since its restart on main,
read after the last of them had ended (9f16d56, green), with the summary
lines of the red jobs.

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

## Gate 16

To come: the author decides the publication, its date, and a name if he
wants one.
