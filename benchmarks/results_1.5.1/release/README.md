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
packages of `/venv14p` (Python 3.11.18). The comparison is 1.5.0 installed
from PyPI (`/venv15p`).

## M1, C2 and C4 on the wheel (30 November 2026, 10:26 to 11:27 UTC)

`run_m1.sh`, one step after the other (`M1.log`):
- **C2, the same models:** A1 of 1.5 in full, compared with the run of the
  wheel of 1.5.0 (`../../results_1.5/split/a1/runs/a1_rel2`, whose 29 files
  of `gp_elite/` are those published on PyPI): all identical, the 13
  configurations, the 615 fits of F41, U41 and F41N1 with the defaults, the
  400 of the TP diagnostic and the console (`M1_C2.txt`). No model is a
  constant, so no `mse_train` differs.
- **C4, the speed, alone on the machine:** F41 with the defaults, 205 fits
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
1.5.1, from 11:27 to 11:36 UTC (its last file written at 11:36:54): 299
tests pass under each of the three, the 279 of 1.5.0 and the 20 of the
corrections (`m4/summary.txt`, `m4/pytest_*.txt`). `twine check --strict`
passes for the wheel and the source archive (`m4/twine_check.txt`).

The **Tests** workflow of the repository is green from 3cae5f7, the last
correction, on every commit of the branch that has a run, the candidate
f3eb5d3 included. Two earlier runs are red, as the plan wants them: on
2ce686a, the tests of the corrections committed before any correction, and
on 2c258f2, pushed with the corrections 1 to 4 only, where under Python
3.11 the five tests of the corrections 5, 7 and 9 fail and the 294 others
pass. `ci_runs.txt` lists the runs of the branch since its restart on main,
read after the last of them had ended (9f16d56, green), with the summary
lines of the red jobs.

## M5, two independent reviews

To come: the claims of the documents against the records, and the
corrections themselves.

## Gate 16

To come: the author decides the publication, its date, and a name if he
wants one.
