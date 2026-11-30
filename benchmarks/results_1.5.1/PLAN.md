# Plan of version 1.5.1: the corrections of the audit that change no model

Written on 30 November 2026, the day 1.5.0 was published, before any change
to the code. Method as before:
- one process per fit, `PYTHONHASHSEED=0`, one BLAS thread;
- the criteria are written here before the measurement they judge;
- the frozen test sets are never used to decide;
- times are compared only between fits run on the same machine, in the same
  campaign;
- every deviation from this plan goes to the author.

The author validates this plan before any change (gate 15), and decides the
publication of 1.5.1 after its measurement (gate 16).

Gate 15: the author validated this plan in full on 30 November 2026.

## Where it comes from

Before gate 14 the author asked for an audit of the code, read as if for the
first time (`../results_1.5/release/audit/`). It found ten defects, all
present in 1.4.0 already. The author decided at gate 14 that 1.5.0 is
published as measured; that the defects whose correction changes no model go
to a 1.5.1, each corrected with a test, its models checked identical to those
of 1.5.0; and that those whose correction changes results go to the plan of
1.6.

## What 1.5.1 corrects

Seven corrections, numbered as in the audit:
1. **`mse_train` of a constant model.** It is computed as the mean squared
   error of the model on the training rows, as `mse_validation` is on the
   held-out rows, without the penalty of 1,000 that the fitness adds to
   constant predictions. Only the number reported changes, and only for a
   model that is a constant.
2. **The caller's random generators.** `symbolic_regression` saves the
   state of the global generators of `random` and `numpy.random` when it is
   called, and puts it back when it returns or raises. During the fit the
   engine seeds them as before, so the models do not change; the caller's
   own draws after a fit are those they would have been without it. What
   `seed=None` gives (the model of seed 0) does not change in 1.5.1: the
   documentation says it, and the choice goes to the plan of 1.6.
3. **`extrapolate_feature` given as an integer.** It must be the index of a
   column, from 0 to the number of columns minus one; otherwise
   `ValueError`, as for an unknown name, before any fit runs.
4. **Units given as text.** A group in parentheses may take an exponent
   (`(m/s)^2`, `kg*(m/s)^2`). A number is refused where a unit is expected,
   but the 1 of `1/s`, and an empty group `()` is refused, where today they
   become dimensions of their own. Every well-formed unit that parses today
   parses the same.
5. **`check_dimensions` and `audit_pareto`.** A feature may be given by its
   index, by `X[i]` or `Xi`, or by its name when the names are known
   (`audit_pareto` passes those of the result; `check_dimensions` takes them
   as a new argument, optional); its units may be a dictionary or a text. A
   key that names no feature raises `ValueError`, where today the feature is
   taken as dimensionless.
7. **`stability_analysis`.** When every run fails, the result says why (the
   first exception, also printed when `verbose`), and it carries
   `median_r2`, NaN, as it carries the median on success. A run that fails
   among others is still skipped.
9. **Option 7 of the console** (forecasting) imports the API of the package,
   so that it runs once GP_ELITE is installed.

The documents say what stays until 1.6: what `seed=None` gives (the usage
page, both languages); that the import of a grammar by the console, and the
transfer between problems of its benchmark, have no effect (the pages of
features, both languages); and the CHANGELOG lists the defects left for 1.6.

What 1.5.1 does not correct, since it would change results, and goes to the
plan of 1.6: the dimensions of `max2` and `min2` under units (point 6), the
transfer and the import of a grammar emptied by `evolve` (point 8), the bias
of the Syracuse mode in parallel (point 10), and the meaning of `seed=None`.

## How

1. **The tests first.** One test or more for each correction, in
   `tests/test_corrections_1_5_1.py`, written and committed before any
   correction, and run on 1.5.0 installed from PyPI: each must fail there,
   for the reason the audit gives, and the rest of the suite must pass.
2. **Then the corrections,** one commit each, after which its tests pass and
   the whole suite passes.
3. **Then the measurements of the criteria,** on the commit of the last
   correction.

## The criteria, all of which must hold

- **C1, each correction is tested.** Every test of
  `tests/test_corrections_1_5_1.py` fails on 1.5.0 from PyPI and passes on
  1.5.1.
- **C2, the same models (A1 of 1.5).** Against 1.5.0 from PyPI, field by
  field, every field but the time, the date and the path and version of the
  engine: the 13 configurations of `../speed_equivalence.py`, the 615 fits
  of F41, U41 and F41N1 with the defaults of the API, the 400 of the TP
  diagnostic, and the console, compared by
  `../results_1.5/split/compare_a1.py`. The only field allowed to differ is
  `mse_train` of a model that is a constant (correction 1); each such
  difference is listed. Any other difference stops the release, and goes to
  the author with its cause.
- **C3, the tests (A2 of 1.5).** The test suite passes under Python 3.9,
  3.11 and 3.14 on the machine, and on the matrix of the CI.
- **C4, the speed (A3 of 1.5).** F41 with the defaults, 205 fits per
  engine, the two engines interleaved fit by fit on the machine otherwise
  idle: the total time of 1.5.1 within 3 % of that of 1.5.0. The
  corrections are outside the search; this guards against a mistake.

## The release of 1.5.1

If the criteria hold, 1.5.1 is 1.5.0 with these seven corrections. Before
gate 16:
- **M1:** C2 and C4 on the wheel built for the release, installed in a
  fresh environment, against 1.5.0 from PyPI;
- **documents:** the CHANGELOG, and the pages the corrections and the
  defects left for 1.6 touch, in both languages;
- **M4:** the test suite on the wheel under Python 3.9, 3.11 and 3.14, the
  CI, and `twine check --strict`;
- **M5:** two independent reviews, as since 0.9: the claims of the
  documents against the records, and the corrections themselves (does each
  do what it says, and nothing else);
- **gate 16:** the author decides the publication, its date, and a name if
  he wants one.

## Records

`benchmarks/results_1.5.1/`: the run of the new tests on 1.5.0, the runs of
C2 and their comparisons, the timings of C4, and the release.

## After M5 (30 November 2026)

The two reviews of M5 (`release/M5_review1.md`, `release/M5_review2.md`)
found that the first candidate (f3eb5d3) leaves part of four corrections
undone and changes three behaviours of 1.5.0 that no text announced:
- **left undone:** a key past the last column is still taken without a word
  (correction 5); an operator where a unit is expected, `(*)`, is still read
  as a unit (correction 4); a bool or a float given as `extrapolate_feature`
  is truncated, not refused (correction 3); option 7 of the console still
  fails, after the fit, on a table under 30 rows (correction 9); with
  `n_bootstrap=0`, `stability_analysis` says every run failed (correction 7);
- **changed without a word:** the wrapper of correction 2 moves the warning
  of an inexact formula into the package and hides the signature of
  `symbolic_regression` from `inspect.getfullargspec`; correction 5 refuses
  units given as pairs or as a mapping that is not a `dict`, which 1.5.0
  read, and reads a key written in digits as a name before an index; and
  correction 4 accepts `(*)^2`, which 1.5.0 refused.

They are corrected as the corrections were, and none of these corrections
changes a model:
1. **The tests first,** committed before any change of the code: in
   `tests/test_corrections_1_5_1.py`, one test or more for each case left
   undone, each failing on 1.5.0 and on the first candidate, and tests that
   hold the corrections more tightly, each failing on 1.5.0; in
   `tests/test_corrections_1_5_1_unchanged.py`, one test or more for each
   behaviour changed without a word, each passing on 1.5.0 and failing on
   the first candidate (`release/m5/after/new_tests_before_their_corrections.txt`).
2. **Then the corrections,** one commit each; after each, the whole suite
   runs, and the only tests that fail are those of the corrections not yet
   made, which is recorded.
3. **Then the second candidate:** the version stays 1.5.1. Its wheel is
   built and measured as the plan asks of the wheel built for the release
   (M1 and M4), with one change that removes a deviation: C2 compares it
   with a run of A1 made now with 1.5.0 installed from PyPI, as written above
   ("Against 1.5.0 from PyPI"), and also with the run of the wheel of 1.5.0
   of 24 November that the criteria and the first M1 used.

Two deviations from this plan, both reported to the author on 30 November:
- C2 of the criteria and of the first M1 compared 1.5.1 with the run of 24
  November of the wheel of 1.5.0 (`../results_1.5/split/a1/runs/a1_rel2`),
  whose 29 files are those published on PyPI, and not with a run of 1.5.0
  installed from PyPI;
- after each of the seven corrections only its own tests were run, not the
  whole suite; the suite was run at each of their commits afterwards
  (`release/m5/after/suite_at_each_commit.txt`).
