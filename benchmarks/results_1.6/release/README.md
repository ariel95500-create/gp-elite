# Measurements of the release 1.6.0

What `../PLAN_RELEASE_1.6.md` asks before gate 18, as it was measured. Every
fit runs in its own process with `PYTHONHASHSEED=0` and one BLAS thread.
The plan was committed in 064d6b4, before any of these measurements.

## The release candidate

Commit 22cfebd (4 December 2026, 01:50 UTC) carries the engine of 1.6: V1,
the seed finders that choose their columns, and the corrections C6, C8,
C10, C11 and C12 (their record: `../README.md`). It changes only the version
number and opens the 1.6.0 section of the CHANGELOG. Its wheel and source
archive were built with `uv build` from a clean export (`build.sh`, 01:54
UTC). `environments.txt` gives their SHA-256, those of the 29 files of
`gp_elite/` in the wheel, each equal to the file of the commit, and the
packages of `/venv16r` (the wheel alone), `/venv16rx` (the same with the
packages of the scripts) and `/venv151p` (1.5.1 from PyPI, its 29 files
checked against the wheel published), all on Python 3.11.18.

## M1, identity where 1.6 does not act (4 December, 01:54 to 02:25 UTC)

`run_m1.sh` (`M1.log`): A1 of 1.5 in full on the wheel, the 13 reference
configurations, the 615 jobs of F41, U41 and F41N1 under the defaults, the
400 of the TP diagnostic and the example of the console, returns the models
of 1.5.1, all identical (`M1_A1.txt`, `M1_console_lines.txt`, the runs in
`a1_runs/`); the 22 tests of 1.6 pass against the wheel (`M1_tests.txt`).

## The container restarted, the machine rebuilt (4 December)

M2 started at 02:25 UTC. The container was restarted between 06:36 and
11:05 UTC (up since 11:05:35), and everything outside the repository was
erased: M2 under way (TP and TPT10 done, the benches of 1.4 past 1,075 of
their 3,092 jobs; its records were never read, and its log is kept as
`m2/driver_first_run.log`), the environments, the files of the candidate
and the data cache. `rebuild/rebuild.sh` (`rebuild.txt`, 11:10 to 11:12 UTC)
rebuilt them as `build.sh` and the campaigns had left them, and set them
beside M1:
- `/venv16r`, `/venv16rx` and `/venv151p`: the packages of M1, line for line
  (`freeze_m1_*.txt` against `freeze_rebuilt_*.txt`);
- the wheel of 1.5.1 downloaded from PyPI: the SHA-256 M1 records, and its 29
  files of `gp_elite/` are those of `/venv151p`;
- the Pythons of M4, 3.9.25, 3.11.18 and 3.14.6;
- the data cache: the 124 files of PMLB the benches use, each checked
  against the SHA-256 its loader pins.

The files of the candidate are not the bytes M1 recorded: the build writes
the time it runs into both archives, so M1's bytes cannot be made again.
`rebuild/reproducible.sh` (`reproducible.txt`) builds them with
`SOURCE_DATE_EPOCH` set to the time of the commit, twice: the wheel is the
same bytes in both builds, 393d7f6833fac9c00f5f305fc791917822225565a5a4f634648308dac3202ae1,
and the source archive holds the same 55 members, byte for byte, setuptools
dating 12 of them and its gzip header with the time of the build. Its 29
files of `gp_elite/` are those of 22cfebd, as those of the wheel of M1
were, so M1 holds for it; `twine check --strict` passes on both files, and
the environments hold this wheel. The files to publish are built from the
release commit at the end, as for the earlier releases.

The machine of the restart is slower than the earlier one. It reports an
"Intel(R) Xeon(R) Processor @ 2.10GHz" (BogoMIPS 4200, L3 260 MiB,
`rebuild/machine_20261204T1110.txt`), where the machine of M1 and of the
campaigns of 1.5 and 1.6 reported an "Intel(R) Xeon(R) Processor" (BogoMIPS
5400, L3 480 MiB, `../../results_1.5/size/machine_20261123T2111.txt`), both
with AVX2 and AVX-512 and 4 cores. TP took 47 minutes on it, against 30 in
the run that was lost. A fit that runs to its budget of 30 s makes fewer
generations there, for both versions alike, since M2 runs them side by side.

The container stopped twice more while a measurement ran, its disk kept:
about 13:18 UTC on 4 December (back at 13:49) and about 03:16 UTC on 5
December (back at 03:54); and it was resumed with its disk at 02:17 and
14:52 UTC on 5 December, with nothing running. Each time the measurement was
started again where its records stop (`m2/resume.sh`, `m3/resume_cell.sh`):
the jobs under way at a stop were run again from their start, and M2 held
the same 244 jobs with both engines when it stopped. Its records were copied
into the repository about every 45 minutes, whole lines and unread
(`m2/save_partial.py`, `m3/save_partial.py`). Why the container stopped is
not known; from 13:50 on, a task waiting in the background was kept running,
renewed every 30 minutes.

## M2, campaign R paired with 1.5.1 (4 December 11:13 to 5 December 02:10 UTC)

`m2/driver.sh` from fdc4f9e (`m2/driver.log`), the two versions started
together on each job, two jobs at a time: TP and TPT10 (800 fits per
version), the benches of 1.4 (3,092) and what 1.6 adds, Dvar, k20u and TF78
with added variables (976); 4,868 fits per version, no crash. The columns of
the tables are in `m2/table_columns.jsonl`. The comparison and its criteria
are `m2/compare.txt`, the output of `m2/compare.sh`, which runs the script
committed in d4f62df before any record was read; it was committed (46f44d4)
before it was read. The twenty criteria are met:
- where 1.6 does not act, the tables of at most six columns where neither
  version reaches its budget: 780 fits, none different in its formula, its
  error on the test rows or `formula_exact`;
- TP: the 400 models of 1.5.1, the median time 11.1 s and 13.0 s in its two
  arms with both versions;
- F41 168 exact laws of 205 against 170, no equation exact at three seeds or
  more falling to one or none; F41N1 150 and F41N10 94 structures with both;
  the median R² of the folds of R6 0.8095 and the collapses of R6 and R7raw
  11 with both;
- U41 174 with both, U41N1 150 and U41N10 93 with both; 1,366 models under
  units, all passing `check_dimensions`, k20u included;
- with added variables, k20 154 exact laws of 205 against 105, k5 157
  against 141 and k10 160 against 139, no equation exact at three seeds or
  more falling to one or none; k20u 157 against 110; the median time to the
  first generation 1.39, 1.50 and 1.37 times 1.5.1's in k5, k10 and k20.

The frozen sets, published as measured: TF78 212 exact laws of 390 with both
versions, TS14 8 of 70, TR25 the same median R² (0.7466), TF78 under units
224, TF78N 37 and 28 structures of 78 with both, and 37 and 31 under units;
TPT10 the models of 1.5.1 in its 400 fits; TF78 with 10 and 20 added
variables, 40 and 40 exact laws of 78 against 41 and 29, beside the baseline
of step 1 of the plan of 1.6, 42 and 30.

`m2/examine_changes.txt` examines the fits that change status: the four of
the benches of 1.4 (two of F41, one of TS14, one of U41N10) ran to their
budget with both versions, a few generations apart, on tables where V1 does
not act; the exact law lost in TF78 with 10 added variables (III.4.33) was
found by the search of 1.5.1 at 26 s, not by a seed, and 1.6.0, whose
noise-tolerant finder tried three more forms, placed the same best seed,
started 1.2 s later and ended at its budget on the form of that seed.
`m2/limits_figures.txt` gives the figures of the pages of the limits, read
by `../../results_1.3/release/m2/limits_figures.py`.

## M3, the public figures V1 can move (5 December)

- **The list, before any figure was measured again** (`m3/prepare.sh` from
  286b59f, 02:17 to 02:42 UTC; committed in 645130f): the cell k20_10T added
  to `var_bench.py` leaves its other jobs unchanged, data, order and
  arguments, and holds the data of k20 with ten times its budget
  (`m3/check_cell_10T.txt`); the 48 commands of the public figures, each fit
  cut to one generation, recorded the tables the seed finders receive (860
  fits) and the actions of V1 (3, all on the case of twenty columns of
  `robustness_check.py`; `m3/tables_record/`); the list,
  `m3/public_figures.txt`, gives 666 blocks of figures in 33 documents, 146 of
  them in a section whose sources hold a table where V1 can act or acted.
  `m3/list_examined.txt` reads it: those sources are TF78, TF78 under units,
  TF78N, TR25 and Dvar, all measured in M2, and the robustness check, whose
  case of twenty columns no document quotes; what is measured again is the
  cell of point 9.
- **The cell of 20 added variables at ten times the time**
  (`m3/run_cell_10T.sh`, 02:44 to 04:27 UTC, stopped by the container at
  117 of 205 and resumed): 205 fits of 300 s, 1.6.0 alone, four at a time, no
  crash (`m3/var_k20_10T_1.6.0.jsonl`).
- **The figures of point 9** (`m3/point9.txt`): with 5, 10 and 20 added
  variables, the seeds of 1.6.0 find at the first generation, in every cell,
  the 150 laws they find without added variables (1.5.1: 135, 130 and 100);
  at ten times the time with 20 added, 157 exact laws, the same 150 at the
  first generation and 7 after it.

## The documents

Brought up to date from M2 and M3, in both languages: the parts that wait
for no figure first (a980fa2: `seed=None` in the READMEs, V1 and C8 in the
features, C6 in the units, C11 and C12 in the console part of the usage,
the lines of the modules in the architecture), then the figures (9d4069e:
the READMEs and the limits; 8d7b37e: the CHANGELOG, what's new, the paper
and the pages of the measurements). The page of the architecture is not
listed by the plan; its counts would otherwise be wrong for 1.6.0. No page
described mode 5 of the console, so C11 and C12 are in the part of the
usage that describes the console.

## M4, M5 and gate 18

To come.
