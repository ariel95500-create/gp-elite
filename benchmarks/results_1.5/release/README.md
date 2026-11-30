# Measurements of the release 1.5.0

What `../PLAN.md` asks before gate 14 ("The release of 1.5.0"), as it was
measured, for two candidates: the first, measured on the morning of 24
November, and the second, which carries the corrections the reviews of M5
asked for, measured again in the same way. The machine has 4 cores of an
Intel Xeon (`machine.txt`, `candidate2/M1.log`). Every fit runs in its own
process with `PYTHONHASHSEED=0` and one BLAS thread, but configuration
M_twice of A1, which runs two fits in one process by design.

What A1 compares (`../split/compare_a1.py`): the 13 configurations of
`../../speed_equivalence.py` whole (the tree with its constants in
`float.hex`, the printed formula, the errors, the size, `formula_exact`, the
Pareto front); the records of F41, U41 and F41N1 with the defaults of the
API (615 fits) and of the TP diagnostic (400 fits) field by field, every
field but the time, the date and the path and version of the engine, the
formulas to their first 160 characters, which is what the records keep; and
the console on the lines of its result and the formula it writes, since it
fixes no seed. The raw runs are in `../split/a1/runs/`.

## The first candidate (22f5734)

Commit 22f5734 carries the engine measured in `../split/` (the door of
eb2eac5) and changes only the version number: `pyproject.toml`, the version
`gp_elite` gives when it runs from the sources, and `CITATION.cff`. Its wheel
and source archive were built with `uv build` from a clean export.
`environments.txt` gives their SHA-256, the SHA-256 of each of the 29 files
of `gp_elite/` in the wheel, and the packages of the two environments:
- `/venv15r`: the wheel alone, with the packages of `/venv14p` (Python
  3.11.18, NumPy 2.4.6);
- `/venv14p`: gp-elite 1.4.0 installed from PyPI, whose 11 files of
  `gp_elite/` are those of 6dc1e35 (`../size/engine_check_*.txt`).

The machine had restarted at 06:51:57 UTC on 24 November, after the
measurements of `../split/` and before this candidate: its boot time, read
with `uptime -s` at 09:06 UTC, before a later restart, and not saved to a
file then.

### M1, A1, A3 and A4 on the wheel (24 November 2026, 07:04 to 08:05 UTC)

`run_m1.sh`, one after the other (`M1.log`):
- **A1, in full:** the 13 configurations, the 615 fits and the 400 fits of
  the TP diagnostic and the console, compared with the run of 1.4.0 of the
  split (`../split/a1/runs/a1_140` against `a1_rel`): all identical
  (`M1_A1.txt`). The total time of the 13 configurations, 21.2 s for 1.4.0
  and 27.0 s for the wheel, comes from runs some hours apart, the second
  just after the restart of the machine; it says nothing of the speed,
  which A3 measures.
- **A3, alone on the machine:** F41 with the defaults, 205 fits per engine,
  one at a time, the two engines interleaved fit by fit
  (`../split/time_a3.py`): 695.9 s for 1.4.0, 694.7 s for the wheel, a
  ratio of 0.9983, within the 3 % of the criterion; the same first 160
  characters of the formula in all 205 jobs, which is what the records keep
  (`M1_A3.txt`, `M1_A3_timing.jsonl`). The import of `gp_elite`, beside:
  0.093 s and 0.102 s (median of 20).
- **A4:** `tests/test_door.py` against the installed wheel, from a copy of
  `tests/`: 69 passed (`M1_A4.txt`).

### M4, tests

`m4/summary.txt` gives the test suite run by `m4/run.sh` against the wheel
of the candidate, installed in a fresh environment for each of Python
3.9.25, 3.11.18 and 3.14.6 with the pins of the M4 of 1.4
(`m4/requirements_*.txt`), each importing the installed package, from
08:05 UTC on 24 November, after M1, to 08:15 (its last file was written at
08:15:48): 269 tests pass under each of the three (`m4/pytest_*.txt`).
`twine check --strict` passes for the wheel and the source archive
(`m4/twine_check.txt`).

## M5, two independent reviews

Both ran on HEAD 6950444, each by an agent that had seen neither the work
nor the other review, as since 0.9:
- the claims of the documents against the records (`M5_review1.md`): no
  figure stated is wrong when recomputed from its record, and the two
  languages agree; 27 findings, on sentences that claimed more than the
  records show, on statements about the code, and on claims without a
  committed record;
- the split itself (`M5_review2.md`): the engine's code is 1.4.0's after
  the rule of the shared state, the rule holds everywhere, and nothing at
  import changes; 13 findings, among them a fault of the door (a name
  deleted on `gp_elite.core` and set again no longer reached the engine),
  two lines whose meaning the move had changed, and annotations naming
  classes their module does not import.

The documents were corrected, and the code in f5fc346: the door, option 7
of the console, the initializer of the pool, the imports named in
annotations, and docstrings. 96ce1b6 adds `tests/test_layering.py`, which
checks the order of the modules. The files of `gp_elite/` changed, so the
wheel measured above is not the one to publish: the second candidate was
built and measured again, as the plan asks of the wheel built for the
release. The other changes the second review found are listed in the
CHANGELOG (1.5.0) and on the architecture pages.

## The second candidate (96ce1b6)

Commit 96ce1b6: the engine of the first candidate with the corrections of
f5fc346, and the test of the order of the modules. Its wheel and source
archive were built with `uv build` from a clean export (`candidate2/build.sh`,
24 November at 16:56 UTC). `candidate2/environments.txt` gives their
SHA-256, the SHA-256 of each of the 29 files of `gp_elite/` in the wheel,
each equal to the file of the commit, and the packages of `/venv15r2` (the
wheel alone, with the packages of `/venv14p`, Python 3.11.18). Of the 29
files, 17 differ from the first candidate: `core.py`, `state.py` and the 15
modules that read the shared state, whose docstrings changed.

### M1, A1, A3 and A4 on the wheel (24 November 2026, 16:56 to 17:58 UTC)

`candidate2/run_m1.sh`, as for the first candidate, one after the other
(`candidate2/M1.log`, which also records the cores, the kernel, the boot
time and the Python of the environment):
- **A1, in full:** against the same run of 1.4.0
  (`../split/a1/runs/a1_140` against `a1_rel2`): all identical, the 13
  configurations, the 615 fits, the 400 fits of the TP diagnostic and the
  console (`candidate2/M1_A1.txt`).
- **A3, alone on the machine:** 709.5 s for 1.4.0, 707.1 s for the wheel, a
  ratio of 0.9966, within the 3 % of the criterion; the same first 160
  characters of the formula in all 205 jobs (25 formulas are longer)
  (`candidate2/M1_A3.txt`, `candidate2/M1_A3_timing.jsonl`). The import of
  `gp_elite`, beside: 0.110 s and 0.118 s (median of 20). Both A3 and the
  import times are higher than in the morning for both versions alike: the
  machine had restarted in between, and times are compared only within one
  campaign.
- **A4:** `tests/test_door.py` of the candidate against the installed
  wheel: 76 passed (`candidate2/M1_A4.txt`).

### M4, tests

`candidate2/m4/run.sh`, as for the first candidate: the test suite of
96ce1b6 against the wheel of the second candidate, installed in a fresh
environment for each of Python 3.9.25, 3.11.18 and 3.14.6 with the same
pins (`candidate2/m4/requirements_*.txt`, which differ from the first only
by the wheel), each importing the installed package, from 17:58 to 18:08 UTC
(its last file was written at 18:08:25): 279 tests pass under each of the
three, the 269 of the first candidate, the 7 new tests of the door and the
3 of the order of the modules (`candidate2/m4/summary.txt`,
`candidate2/m4/pytest_*.txt`). `twine check --strict` passes for the wheel
and the source archive (`candidate2/m4/twine_check.txt`).

### The CI

The **Tests** workflow of the repository (Python 3.9 to 3.14 on Linux, 3.12
and 3.14 on Windows) runs on every push that changes more than documents:
it ignores the pushes that change only `*.md` files or `paper/`.
`ci_runs.txt` lists its runs on the branch, read after they ended, up to
9245f6a. From eb2eac5, the door that holds the names of the state as data
descriptors, it is green on every commit that has a run, the two candidates
and the corrections included; 8b405b0, f6a3134, 32d3dce and 6950444 changed
only documents and have none. In the run of 9245f6a, the jobs pass the 279
tests (under Python 3.11, with pytest 9.2.0). From the push of Split 1 to
the commit before eb2eac5 it failed, as `../split/README.md` tells.

## Gate 14 (24 to 30 November 2026)

The author received:
- the measurements of the two candidates, and why there are two;
- the two reviews of M5, what each found and what was done
  (`M5_review1.md`, `M5_review2.md`);
- the changes that can be seen, which the plan said there would be none of:
  for every user, a pickle made by 1.5 does not load in 1.4.0, the import
  takes about 8 ms more, and `core.py` no longer runs as a plain script; the
  others only for code that reaches inside `gp_elite.core` (the CHANGELOG).

Before deciding, he asked for an audit of the code read as if for the first
time (`audit/`, 27 November): ten findings hold, all in 1.4.0 already, none
from the split. He decided on 30 November 2026:
- 1.5.0 is published as measured, the second candidate;
- the findings of the audit that change no model go to a 1.5.1, each
  corrected with a test, its models checked identical to those of 1.5.0;
  those that change results go to the plan of 1.6;
- its name he left to me: "Mosaic", the engine in pieces fitted together.

`CITATION.cff` is dated 30 November 2026, the day the author can publish;
the paper does not change. The files to publish are built again from the
commit of this decision, since the description of the PyPI page is the
README (`publish/`).

## Publication (30 November 2026)

- **The merge.** The pull request of the release (#13) was merged into
  `main` by a merge commit, 1771664, whose tree is that of ed32d2c. The
  **Tests** workflow is green for ed32d2c, on its push and on the pull
  request, and for the merge commit on `main` (`ci_runs.txt`).
- **PyPI.** The author published the two files on 30 November 2026, at
  08:44 UTC (08:44:43 and 08:44:44), after the run on `main` had ended
  green (at 08:09:59). Their SHA-256 on PyPI are those of the files built
  from 327b8c7 (`publish/files.txt`), and the description of the page is the
  README of 327b8c7, character for character. gp-elite 1.5.0, installed from
  PyPI by uv in a fresh environment here (`/venv15p`, with the packages of
  `/venv14p`), imports as 1.5.0, and its 29 files of `gp_elite/` are
  identical to those of `main` (1771664), so to those of the second
  candidate that M1 and M4 measured. These facts were read back for the
  first review of M5 of 1.5.1 (`publish/after/publication.txt`, by
  `publish/after/read_publication.sh`).
- **The release page.** The release `1.5.0 "Mosaic"` on GitHub was published
  at 08:50 UTC (08:50:40) with the two files, whose SHA-256 are those of
  `publish/files.txt`. Its tag is on the merge commit 1771664, and was
  spelled `V1.5.0`, with a capital V, where the 17 earlier tags, `v0.2.0` to
  `v1.4.0`, all have a lowercase v. The **Tests** workflow is green on the
  tag, and so is the **Draft PDF** workflow of the paper (`ci_runs.txt`).
- **The tag renamed.** At the author's request, the release was moved to a
  tag `v1.5.0` on the same commit, which the author created from the page
  of the release at 09:02 UTC, after the API had refused to create it from
  this session; **Tests** and **Draft PDF** are green on it (runs
  46386903922 and 46386903846). The release now carries `v1.5.0`, and the
  list of releases shows it once. The tag `V1.5.0` is still there, on the
  same commit: git and the API of the tags list both. The author approved
  its removal; the push that would have removed it was refused from this
  session (HTTP 403), and it is left as it is, harmless to the release, to
  PyPI and to `pip install`. The two refusals, word for word:
  `publish/after/refusals.txt`.

## Files

- `run_m1.sh`, `M1.log`, `M1_A1.txt`, `M1_A3.txt`, `M1_A3_timing.jsonl`,
  `M1_A4.txt`, `environments.txt`, `m4/`: the first candidate.
- `candidate2/`: the same for the second candidate, and `build.sh`.
- `M5_review1.md`, `M5_review2.md`: what was done for each finding;
  `m5/review1_report.md`, `m5/review2_report.md` and their folders: the
  reports and the scripts of the reviews; `m5/after/`: the scripts of the
  second review run again on the corrected code.
- `machine.txt`: the machine and the Python of each environment.
- `ci_runs.txt`: the runs of the Tests workflow on the branch.
- `audit/`: the audit asked for before gate 14, its checks and their
  outputs.
- `publish/`: the files to publish, built from the commit of gate 14;
  `publish/after/`: the publication read back from PyPI, GitHub and
  `/venv15p`, and the two refusals of the tags.
