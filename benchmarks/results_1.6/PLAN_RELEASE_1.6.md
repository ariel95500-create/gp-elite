# Version 1.6.0: plan written before any measurement of the release

Written on 4 December 2026, after the adoption and the confirmation of V1
and the corrections C6, C8, C10, C11 and C12 (`PLAN.md`, `README.md`). The
plan of 1.6 gives its release the steps of 1.4 (M1 to M5,
`../results_1.4/PLAN_RELEASE_1.4.md`), with 1.5.1 from PyPI as the
reference, then gate 18: the author decides the publication and the name.
What is measured, and what would stop the release, is written here before
the first fit. Method as before:
- one process per fit, `PYTHONHASHSEED=0`, one BLAS thread;
- the frozen test sets decide nothing;
- times are compared only within one campaign on one machine;
- every deviation goes to the author.

## What 1.6.0 contains

One change of the models since 1.5.1:
- **V1,** the seed finders choose their columns (`gp_elite/seeds.py`):
  past its limit, a finder ranks its columns by how much of the target
  each one explains alone among the others (`_screen_columns`). The
  binomial finder, past six columns of one sign, adds the monomials of
  three columns of the six ranked first, and builds its library on them
  from 23 columns, where it gave up. The elementary finder, past eight
  columns, adds the monomials of three columns of the eight ranked first
  and their pairs to its sine and exponential. Below the limits, the
  finders are those of 1.5.1, operation for operation.

Five corrections, none of which changes a model of the API:
- **C6:** `max2` and `min2` take the dimension of their arguments;
- **C8:** `evolve` keeps what the console gave it, once;
- **C10:** the workers of the Syracuse mode count the usage of the
  features;
- **C11:** mode 5 of the console checks the famous values on the rows of
  its dataset;
- **C12:** mode 5 loads the shared grammar of the folder without reading a
  name only mode 4 sets.

And **S:** `seed=None` stays the model of seed 0, which the documents say
(gate 17).

Beside the package: the tests of these changes
(`tests/test_v1_columns.py`, `tests/test_corrections_1_6.py`,
`tests/test_corrections_1_6_console.py`), the bench of the variables
(`var_bench.py`), and the records and scripts of `benchmarks/results_1.6/`.

## The release candidate

One commit sets the version to 1.6.0 (`pyproject.toml`,
`gp_elite/__init__.py`, `CITATION.cff`) and opens the 1.6.0 section of the
CHANGELOG, its date and name left to gate 18. The wheel and the source
archive are built from a clean export of that commit (`git archive`), pass
`twine check --strict`, and are installed in fresh environments:
- `/venv16r`: the wheel alone, with the packages of `/venv14p`, as
  `/venv151p` has them (Python 3.11.18, NumPy 2.4.6, SciPy 1.17.1,
  scikit-learn 1.9.1);
- `/venv16rx`: the same, with the packages the scripts of M3 use, as
  `/venv14rx` in the release of 1.4.

`/venv16v1`, the candidate of the campaign of V1, is not reused. The
comparison is 1.5.1 installed from PyPI (`/venv151p`); its `gp_elite/`
files are checked identical to those of the wheel published, whose SHA-256
is in `../results_1.5.1/release/publish/after/publication.txt`.

Every measurement below is of the installed wheel, with its commit
recorded. A change of the engine after them starts them again; a change of
the documentation alone does not. The files handed over for PyPI are built
again from the last commit, and their `gp_elite/` files are checked
identical to the measured wheel's, file by file.

## Measurements

The machine runs one measurement step at a time. The long runs are started
detached from the session, and the benches resume where they stopped.

**M1, identity where 1.6 does not act.** A1 of 1.5 in full on the installed
wheel: the thirteen reference configurations, F41, U41 and F41N1 under the
defaults, the TP diagnostic and the example of the console, against the
run of 1.5.1 (`../results_1.5.1/release/candidate2/a1_runs/a1_151r2`). V1
does not act on these tables and no correction changes a model of the
API, so all are expected identical, as they were for the candidates. A
difference stops the release.

**M2, campaign R, paired with 1.5.1.** As in 1.4: every job is started with
both versions at the same time, two jobs at a time, from a copy of
`benchmarks/` of the commit without the package beside it, with the data
cache of the campaigns of 1.3 and 1.4 (124 files, each checked against its
SHA-256 at every load). In this order:
- TP and TPT10 (`tp_diagnostic.py run-paired`, draws 0 to 4, two arms):
  800 fits;
- the benches of 1.4 (`phase1_bench.py run-paired`, budget 30 s): the
  whole suite of phase 1 (F41, F41N1, F41N10, R6, R7raw, and the frozen
  sets TF78, TS14, TR25 and TR25raw), U41, U41N1 and U41N10, TF78 under
  units, and TF78N: 3,092 fits;
- what 1.6 adds (`var_bench.py run-paired`, budget 30 s): Dvar (5, 10 and
  20 added variables) and k20u, 820 fits, then TF78 with 10 and 20 added
  variables, seed 5, 156 fits.

That makes 4,868 fits per version, about seventeen hours.

Expected, and what would stop the release:
- **Where 1.6 does not act:** the models of 1.5.1 are expected wherever a
  table has at most six columns. The release stops if, on a fit of such a
  table where neither version reached its time budget, the recorded
  formula, the error on the test rows or `formula_exact` differs by a bit.
  The tables with more than six columns are listed, and their differences
  reported.
- **TP:** its fits do not depend on time and its tables have at most three
  columns: its 400 models are expected to be those of 1.5.1, and a
  difference stops the release. The release also stops if the median time
  of a fit is more than 1.5 times 1.5.1's in either arm.
- **Without units,** the release stops if, against 1.5.1:
  - F41 has more than 3 fewer exact laws, or an equation exact at three
    seeds or more falls to one or none;
  - F41N1 or F41N10 has more than 3 fewer structures;
  - the median test R² of the R6 folds is more than 0.005 lower;
  - R6 and R7raw have more than 2 more collapses out of domain.
- **Under units,** the release stops if:
  - U41 has more than 3 fewer exact laws than 1.5.1, or an equation exact
    at three seeds or more falls to one or none;
  - U41N1 or U41N10 has more than 3 fewer structures than 1.5.1;
  - a model returned under units fails the audit `check_dimensions`.
- **With added variables,** what V1 was adopted for: the release stops if
  one of the criteria of its campaign fails against 1.5.1:
  - k20 has fewer than 20 more exact laws (of 205);
  - k5 and k10 together have fewer than 10 more (of 410), or either has
    fewer than 1.5.1 minus 3;
  - an equation exact at three seeds or more in 1.5.1, in k5, k10 or k20,
    falls to one seed or none;
  - k20u has fewer exact laws than 1.5.1 minus 3, or a model of k20u
    fails `check_dimensions`;
  - in a cell of Dvar, the median time to the first generation is more
    than twice 1.5.1's.

The comparison and these criteria are a script committed before the
records are read. Reported beside:
- the fits that change status, by suite;
- the seeds placed, elementary, binomial and noise-tolerant, by suite and
  version;
- how often `formula_exact` is False, by version and suite;
- on Dvar and k20u, the exact laws by equation, and the returned formulas
  that take in an added variable.

A difference beyond these is examined before gate 18. The frozen test sets
are published as measured and decide nothing: TF78, TS14 and TR25 without
units, TF78 under units, TF78N, TPT10, and TF78 with added variables, which
is also set beside its baseline of step 1 of the plan of 1.6.

**M3, the public figures V1 can move.** V1 acts only on a table with more
than six columns of one sign or more than eight columns; elsewhere M1 and
M2 show the models of 1.5.1. M3 starts with the list of the public
figures, written by a script and committed before any figure is measured
again: the two READMEs, `LIMITATIONS.md` and its French version, the pages
of `docs/`, the notebooks, the case studies and the paper, each figure
with the table it comes from and its columns. Every figure from a table
where V1 can act is measured again with 1.6.0, and with 1.5.1 beside it
where the figure compares versions; the others are not measured again.
Among those V1 moves, point 9 of `LIMITATIONS.md`:
- the exact laws with 5, 10 and 20 added variables, and the returned
  formulas that take in an added variable, read from Dvar in M2;
- the cell of 20 added variables at ten times the time (300 s per fit, 205
  fits, 1.6.0 alone, four fits at a time as the size study ran it), a cell
  added to `var_bench.py` and first checked to leave its other jobs
  unchanged.

A figure that changes is published as measured, with the reason.

**M4, tests.** As before:
- the test suite against the wheel in fresh environments under Python 3.9,
  3.11 and 3.14, the versions installed recorded;
- `twine check --strict` on both files;
- the **Tests** workflow green on the commit of the release.

**M5, two independent reviews,** one after the other, by a second agent
each time who has not seen the work. They cover:
- every figure of the two READMEs;
- the 1.6.0 entry of the CHANGELOG;
- the pages that change, in both languages;
- `LIMITATIONS.md` and the paper.

Every finding is corrected or answered in writing before gate 18.

## Documents

Brought up to date from M2 and M3 before M5, in both languages:
- **`README.md` and `README.fr.md`:** what's new, V1; what `seed=None`
  means (S).
- **`LIMITATIONS.md` and `LIMITATIONS.fr.md`:** point 9, its figures and
  its sentence on the seed finders; any other point M3 moves.
- **The CHANGELOG:** V1, the five corrections, and S.
- **The pages** of what's new, of units (C6), of features (C8), of usage
  (S) and of the console (C11 and C12).
- **The paper,** wherever its figures move.

## Gate 18

The author receives:
- the measured figures;
- the differences with 1.5.1;
- the reviews;
- one consequence outside the benches: the SRBench wrapper runs tables
  with many columns, where V1 acts, so once 1.6.0 is on PyPI those runs
  change.

He decides the publication and the name of the version. Delivery as
before:
1. a pull request to `main`, which the author merges with "Create a merge
   commit";
2. the author publishes on PyPI and creates the release v1.6.0 on GitHub,
   with written instructions.

Claude never publishes on PyPI and never handles its credentials.

## Cost

M1, half an hour; M2, about seventeen hours; M3, its list, then the cell
at ten times the time (one to four hours, as many of its fits stop early
on an exact law) and whatever else the list sends to be measured; M4 and
M5 as before. About twenty hours of machine time for M1 to M3, against
the sixteen the plan of 1.6 estimated: M2 holds the 976 fits of the new
benches, and M3 the cell at ten times the time.
