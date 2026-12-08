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
`rebuild/machine_20261204T1110.txt`). M1 and the campaign of V1 recorded the
model name of theirs only, "Intel(R) Xeon(R) Processor" (`M1.log`,
`../v1/campaign/campaign.log`), the name under which the size study of 1.5
and the releases of 1.3 and 1.4 recorded BogoMIPS 5400 and L3 480 MiB
(`../../results_1.5/size/machine_20261123T2111.txt`); all with AVX2 and
AVX-512 and 4 cores. TP took 47 minutes on it, against 30 in the run that
was lost. On the same jobs and the same engines, a fit that runs to its
budget of 30 s makes fewer generations there, never more: a median of 72.5
against 112 on F41, and of 65 against 87 in Dvar with 20 added variables
(`m2/machines.txt`, from the release of 1.4 and the campaign of V1); the
counts of the same suites are lower there by 0 to 4 fits. M2 runs both
versions side by side on it.

The container stopped twice more while a measurement ran, its disk kept:
about 13:18 UTC on 4 December (back at 13:49:31, `m2/driver.log`) and after
03:17 UTC on 5 December (the cell wrote a record at 03:17:13; back at
03:54:55, read with `uptime -s` at the time). It also came back with its
disk at 02:17 and 14:52 UTC on 5 December with nothing running (read with
`uptime -s` at the time; the second is in `m5/after/uptime.txt`). Each time the measurement was
started again where its records stop (`m2/resume.sh`, `m3/resume_cell.sh`):
the jobs under way at a stop were run again from their start, and M2 held
the same 244 jobs with both engines when it stopped. Its records were copied
into the repository about every 45 minutes during M2, and at 03:55 and 04:25
during the cell of M3, whole lines and unread (`m2/save_partial.py`,
`m3/save_partial.py`). Why the container stopped is not known. The
explanation given in 8be2ddb, a task waiting in the background, is not
established: such a task was kept from 13:50 on, renewed every 30 minutes,
and the container still stopped on 5 December, a few minutes after one of
them had expired (at 03:14) and before the next was started.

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

`compare.txt` leaves out two things the plan asks to report beside the
criteria (M5, review 1, finding 3): the binomial seeds, and the exact laws
by equation for every equation. `m2/added_by_equation.txt` gives them for
the added variables: the binomial seeds, read from the trace of each record,
go from 0 to 40 fits of 205 with 20 added variables (k20 and k20u), from 30
to 40 with 5 and with 10, and in TF78 with 10 and 20 added from 12 to 12 and
from 1 to 12; and it lists every returned formula that takes in an added
variable (90 for 1.5.1, 70 for 1.6.0). The records of the benches of 1.4
hold no binomial seed, so it cannot be reported there.

The rule that `table_columns.py` and the list of M3 use for "V1 can act",
more than six columns of one sign or more than eight columns, is wider than
the code (review 1, finding 1): the elementary finders, as the binomial one,
use only the columns of one sign, the one call on every column belonging to
E2, off by default (`gp_elite/seeds.py`, `gp_elite/state.py`), so V1 acts
only past six columns of one sign. Of the 45 tables of more than six columns
in `compare.txt`, it can act on 32, not 38. And the finders count the
columns of one sign on the rows they receive, the training rows after the
hold-out (review 2, finding 1), where `table_columns.py` counts them on the
training rows of the bench: a column that changes sign only on rows the API
holds out counts as of one sign for the finders. The lists were wider than
needed, which changes no criterion: the identity of M2 is checked on the
tables of at most six columns, of any sign, and a table of at most six
columns has at most six of one sign on any of its rows.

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

## M4, tests (5 December, 15:00 to 15:21 UTC)

`m4/run.sh`: the 353 tests of 01a4849, those of the candidate, against the
wheel 393d7f68... installed alone in a fresh environment for each Python,
with the pins of the M4 of 1.4: 353 passed under 3.9.25, 3.11.18 and 3.14.6
(`m4/summary.txt`, `m4/pytest_*.txt`, the packages in
`m4/requirements_*.txt`); `twine check --strict` passes on the wheel and the
source archive (`m4/twine_check.txt`). The Tests workflow passed on 3353b2b
(run 596, read from GitHub); on the commit of the release it is checked at
the end.

## M5, two independent reviews

Review 1, the claims of the documents against the records
(`m5/review1_report.md`, its scripts and ledger in `m5/review1/`): 179
claims checked, 403 quotations of figures recomputed, every figure equal to
its record; 12 findings, each corrected or answered in `M5_review1.md`.
Review 2, what the documents say the engine does against the code, the
tests and the records (`m5/review2_report.md`, its scripts, notes and ledger
in `m5/review2/`; interrupted twice by limits of use and restarts of the
container, and resumed): 87 claims checked, every figure equal to its
record, the French pages saying what the English ones say, the suite 353
passed against the wheel; 5 findings, each corrected or answered in
`M5_review2.md`.

## Gate 18 (7 December 2026)

The author received the measured figures, the differences with 1.5.1, the
two reviews and their answers, and the consequence outside the benches: the
wrapper of SRBench installs `gp-elite` from PyPI, so once 1.6.0 is there its
runs change on the tables where more than six columns keep one sign on the
training rows. He decided on 7 December 2026 to publish 1.6.0 as measured,
under the name "Sieve", the sieve the seed finders now pass the columns of a
wide table through; he publishes on PyPI himself, on a later day, from his
computer. The CHANGELOG and the pages of what's new carry the name;
`CITATION.cff` and the paper the date of the decision, as for 1.5.1.
`publish/build.sh`, written before it runs, builds the files to publish
again from this commit.

## Publication (8 December 2026)

- **The merge.** The pull request of the release (#15) was merged into
  `main` at 17:08:36 UTC by a merge commit, 0632c76, whose parents are
  8371208 and f512e44 and whose tree is that of f512e44. The **Tests**
  workflow is green for f512e44, on its push and on the pull request, and
  for the merge commit on `main`, whose run ended at 17:15:08.
- **PyPI.** The author published the two files on 8 December 2026 at 17:15
  UTC (17:15:37 and 17:15:38), 29 seconds after the run on `main` had ended
  green. Their SHA-256 on PyPI are those of the files built from 303860d
  (`publish/files.txt`), and the description of the page is the README of
  303860d, character for character. gp-elite 1.6.0, installed from PyPI by
  uv in a fresh environment here (`/venv160p`, with the packages of
  `/venv16r`), imports as 1.6.0, and its 29 files of `gp_elite/` are
  identical to those of `main` (0632c76), so to those of the candidate that
  M1 measured.
- **The release page.** The release `1.6.0 "Sieve"` on GitHub was
  published at 17:24:02 UTC with the two files, whose SHA-256 are those of
  `publish/files.txt`, and a description that sums up the entry of the
  CHANGELOG; GitHub marks it as the latest release. Its tag, `v1.6.0`, with
  a lowercase v, is on the merge commit 0632c76. The **Tests** workflow is
  green on the tag (its run ended at 17:30:50), and so is the **Draft PDF**
  workflow of the paper.

These facts were read back at 17:31 UTC (`publish/after/publication.txt`,
by `publish/after/read_publication.sh`, committed before it ran).
