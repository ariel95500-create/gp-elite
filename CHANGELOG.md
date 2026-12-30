# Changelog

## Trial branch, not released: shape seeds

A new option, `shape_seeds=True`, of `symbolic_regression` and of
`GPEliteRegressor`, off by default. A stage fits closed forms with real
exponents and places them as seeds, when no exact seed was found
(`gp_elite/shapes.py`, `gp_elite/shape_seeds.py`). Without the option, the
models are those of 1.6.0. It is a trial, on one seed: its plans, its
criteria and its measurements, made with the option on, are in
`benchmarks/results_shapes/`.

The option has no effect with `units=` or `extrapolate=True`, or below 30
rows once the hold-out is set aside. It looks for no form on columns that all
change sign, with operators that do not include the division (`conserve`), or,
on data that scatter, with fewer than 20 rows of hold-out or a loss of one's
own. The call then warns.

On data that scatter (`PLAN4.md`, `RESULTS4.md`, `PLAN5.md`, `RESULTS5.md`),
where even the best formula leaves more than a tenth of the variance:

- the forms are looked for too, up to a sum of effects of separate columns, and
  kept for the final choice;
- the final choice still prefers the shortest formula within one standard error
  of the best, unless all the rows are firmly against it (BIC): on 511 giant
  planets it returned a straight line in the place of a formula that predicts
  better (checked in `benchmarks/results_shapes/planets/`). The formulas are
  longer;
- a formula that runs far away from the data when one column of a row is taken
  from another row is set aside.

Since its first version (`PLAN2.md`, `RESULTS2.md`, `PLAN3.md`, `RESULTS3.md`):

- its forms are placed only when the best of them beats the seeds already
  there by more than the noise explains, their constants fitted too. Under
  noise the first version could place a look-alike beside the law, and the
  final choice prefers the shorter of two formulas that fit as well;
- it does not run after an exact power law;
- with a pool that has them (`trig`, `full`), it knows the sine, the cosine
  and 1 − cos: a scan finds the argument, then the other terms are added one
  at a time. The shapes without oscillation are tried too, and all are
  compared by the same score;
- a form the engine cannot write does not take the place of one it can;
- it stops after a fixed amount of work, whatever the machine, and only a
  `time_limit` can cut it earlier.

## 1.6.0 — "Sieve"

The seed finders choose their columns. Most exact laws are found at the
first generation, from the seeds placed before it. Past six columns of one
sign for the binomial finder, and past eight for the elementary ones,
1.5.1 limited the combinations of columns it tried, and from 23 columns
the binomial finder gave up. 1.6 ranks the columns of one sign by how much
of the target each one explains alone among the others, and adds the forms
of three columns among those ranked first, and the pairs of the eight
ranked first to the sine. It counts the columns of one sign on the rows the
finders receive, the training rows after the hold-out, so a column that
changes sign only on a few rows may count; it does nothing on columns that
change sign on the training rows, standardised data for instance. From 45
columns of one sign the elementary finders, as in 1.5.1, try nothing but
the sine. Below their limits the finders are
those of 1.5.1, operation for operation. The change was decided by a
comparison written before it ran (`benchmarks/results_1.6/PLAN.md`): on
the 41-equation bench with variables that play no part in the law added to
1,000 rows, the exact laws went from 108 of 205 to 156 with 20 added
variables and from 283 of 410 to 320 with 5 and 10, and from 199 of 328 to
255 on four new draws of the added variables
(`benchmarks/results_1.6/v1/campaign/`). Measured on the package, side by
side with 1.5.1 installed from PyPI (`benchmarks/results_1.6/release/`), on
the 3,092 fits of the bench, of its noisy and units kinds and of the frozen
test sets, on the 976 with added variables, at 30 s per fit, and on the 800
of the TP diagnostic and its frozen set, with the defaults:

- with 5, 10 and 20 added variables, the exact law comes back in 157, 160
  and 154 fits of 205 against 141, 139 and 105, and in 157 against 110 with
  20 added and units; in every cell the seeds find at the first generation
  the 150 laws they find without added variables, where those of 1.5.1
  find 135, 130 and 100; in the three cells of Dvar, the start of a fit
  takes 1.4 to 1.5 times as long.
  At ten times the time, 1.6.0 gives 157 with 20 added;
- on tables of at most six columns, where neither version reaches its
  budget, the recorded formula, the error on the test rows and
  `formula_exact` are those of 1.5.1, to the bit (780 fits), and the 400
  models of the TP diagnostic are those of 1.5.1, at the same median time;
- without added variables, the bench gives 168 exact laws of 205 against
  170 (two fits that run to their budget with both versions), 174 with
  units with both, and the structure under noise in 150 and 94 fits with
  both, and in 150 and 93 with units; the real data give the same figures;
- every one of the 1,366 models returned under units passed the audit of
  units;
- on the frozen test sets, which decide nothing: 212 exact laws of 390 with
  both versions, and 224 with units; 8 of 70 on the Strogatz systems with
  both; on the frozen noisy set, the structure in 37 and 28 fits of 78 with
  both, and with units in 37 and 31; on the frozen TP tables, the law in 107
  and 103 fits of 200 with both; with added variables on the frozen
  equations, 40 exact laws of 78 against 41 with 10 added, and 40 against
  29 with 20.

The release measurement ran on a machine slower than that of the earlier
releases (`benchmarks/results_1.6/release/README.md`): a fit that runs to
its budget of 30 s makes fewer generations there, a median of 72.5 against
112 on the bench for the same jobs (`m2/machines.txt`); on the earlier
machine, 1.4.0, whose models 1.5.1 returns at equal work, found 171 exact
laws of the bench, where 1.5.1 finds 170 here.

### Added
- The ranking of the columns, and the forms of three columns of the
  binomial and elementary finders past their limits.

### Fixed
- `max2` and `min2` take the dimension of their arguments, which must be
  the same, as for `+` and `-`; they were given the dimension of a
  product, so that `max2` of two lengths was an area.
- After an import of a grammar (by the console, by the command line
  `python -m gp_elite.core`, or by `import_grammar` in the same process) or
  a transfer between the problems of the console's benchmark, the next
  `evolve` keeps its three memories (the grammar, the library of fragments
  and the co-graph), once; it emptied them when it started, so that none
  reached the search. Mode 5 of the console deposits a seed expression in
  the library of fragments before its search: it now reaches the search when
  the folder holds the shared grammar, which the console imports, and not
  otherwise.
- In the Syracuse mode, the workers of the parallel islands count the usage
  of the features, as the main process does, so that its bias towards the
  little-used features acts in them too.
- Mode 5 of the console checks its famous values on the rows of its
  dataset, and exports its grammar; it ended on an `IndexError` after its
  result.
- Mode 5 of the console loads the shared grammar of the folder, as mode 4
  does; with that file in the folder it stopped before its search.

### Documented
- `seed=None` is the model of seed 0.

## 1.5.1 — "Grout"

Seven corrections found by the audit of the code made before the
publication of 1.5.0 (`benchmarks/results_1.5/release/audit/`), all present
in 1.4.0 already; none of them changes a model at equal inputs
(`benchmarks/results_1.5.1/`):
- `mse_train` of a model whose predictions vary by less than 1e-6 on the
  training rows, a constant, is its mean squared error on those rows; it
  carried a penalty of 1,000 that the search adds to constants, in the units
  of the search, so 1,000 × 10^(2k) for a target the search divides by 10^k;
- a fit leaves the global generators of `random` and `numpy.random` as it
  found them, so the caller's own draws after a fit are those they would
  have been without it; a script that draws its data after a fit therefore
  gets other data than with 1.5.0, and so other models;
- `extrapolate_feature` given as a number must be an integer, the index of
  a column, or `ValueError`: out of range, it was ignored without a word
  with one restart, and with several it raised `IndexError` after every
  restart past the last column, or was read from the end when negative; a
  bool or a float was truncated (`True` gave column 1);
- units given as text: a group in parentheses takes an exponent
  (`"(m/s)^2"`); a number where a unit is expected (`"10*m"`), but the 1 of
  `"1/s"`, an operator (`"(*)"`) and an empty group are refused, where they
  became dimensions of their own;
- `check_dimensions` and `audit_pareto` read a feature given as `Xi` or by
  its name (`feature_names=`, new and optional, for `check_dimensions`; the
  names of the result for `audit_pareto`), and units given as text; a key
  that names no feature raises `ValueError`, and so does an index past the
  last column when the names are known, where the feature was left without
  its dimension; keys and units given as 1.5.0 took them are read as before;
- `stability_analysis` says why when every run fails (`error`), and its
  result then carries `median_r2`, NaN;
- option 7 of the console (forecasting) runs once GP_ELITE is installed, on
  a table of any size; it looked for a file `api.py` in the current folder.

Each correction has its tests: `tests/test_corrections_1_5_1.py`, 46 tests,
all failing on 1.5.0, and `tests/test_corrections_1_5_1_unchanged.py`, 6
tests of what the corrections must not change. Measured beside 1.5.0
installed from PyPI, the models are the same at equal inputs (the
comparisons of 1.5: the 13 reference configurations, the 615 fits of the 41
Feynman equations, the 400 of the TP diagnostic and the console), and so is
the speed (709.0 s for 205 fits, against 710.1 s with 1.5.0).

Left for 1.6, since their correction changes results: the dimension of
`max2` and `min2` under units (the product of their arguments', where it is
their common one); the import of a grammar and the transfer between
problems of the console's benchmark, which `evolve` empties at its start;
the bias of the Syracuse mode towards little-used features, off in parallel
workers; and what `seed=None` gives, the model of seed 0.

## 1.5.0 — "Mosaic"

The engine in modules. Until 1.4.0 it was one file, `gp_elite/core.py`, of
12,999 lines; it is now 17 modules, one per role, and the module of the
shared state ([`docs/architecture.md`](docs/architecture.md)). At equal seed
and equal work the models, the interface of `gp_elite` and the speed do not
change, as the plan required (`benchmarks/results_1.5/PLAN.md`). Measured on
the package, side by side with 1.4.0 installed from PyPI
(`benchmarks/results_1.5/release/`):

- the same models at equal seed and equal work: the 13 reference
  configurations of `benchmarks/speed_equivalence.py`, compared whole (the
  tree with its constants to the bit, the printed formula, the errors, the
  size, `formula_exact`, the Pareto front); the 41 Feynman equations without
  noise, with their units and with 1 % noise under the defaults of the API
  (615 fits) and the TP diagnostic (400 fits), compared field by field on
  their records, which keep the first 160 characters of each formula; and
  the console, compared on the lines of its result and the formula it
  writes;
- the same speed: 205 fits of the 41 equations, the two versions run in
  turn, take 707.1 s against 709.5 s;
- every name `gp_elite.core` had in 1.4.0 can still be read on it, and a
  name set on it, or deleted and set again, reaches the engine
  (`tests/test_door.py`, new); the tests of 1.4.0 pass unchanged.

The 61 names of the shared state, 52 that change while a fit runs and 9
switches that only the tests set, live in `gp_elite/state.py`, and every
function reads and sets them there when it runs. How the split was made and
checked, move by move, is in `benchmarks/results_1.5/split/`; a new test,
`tests/test_layering.py`, checks that each module imports only the modules
above it.

What can be seen to change (the second review of the release,
`benchmarks/results_1.5/release/M5_review2.md`):
- a model saved with pickle by 1.5 (a result, a fitted `GPEliteRegressor`)
  does not load in 1.4.0, since its classes now live in other modules; 1.5
  loads those of 1.4.0, and they predict the same;
- `import gp_elite` takes about 8 ms more: 0.118 s against 0.110 s for
  1.4.0 (median of 20);
- `core.py` no longer runs as a plain script (`python gp_elite/core.py`),
  and the files of the package no longer work as loose modules in a folder;
  `gp-elite`, `python -m gp_elite` and `python -m gp_elite.core` work as
  before;

and, for code that reaches inside `gp_elite.core`:
- `gp_elite.core` is an instance of a subclass of the module type, and its
  dictionary (`vars(gp_elite.core)`, `gp_elite.core.__dict__`) no longer
  holds the names of the shared state: a value written there does not reach
  the engine;
- `unittest.mock.patch` with `create=True` deletes a name of the shared
  state when it ends; pytest's `monkeypatch`, or `mock.patch` without
  `create`, puts it back;
- `importlib.reload(gp_elite.core)` no longer makes the engine afresh;
- `from gp_elite.core import *` no longer gives the seven public names of
  the shared state (`COGRAPH`, `CSV_FEATURE_NAMES`, `CSV_TARGET_NAME`,
  `CURRENT_RESIDUAL_SIG`, `FRAGMENT_LIB`, `PROBE_X`, `SEQ_MEM`), and gives
  `state`;
- the functions and classes belong to the modules where they now live:
  `help(gp_elite.core)` lists none of them, and tracebacks name the new
  files; the warning given to a script without the
  `if __name__ == "__main__":` guard comes from `gp_elite/search.py`, so a
  filter on the module `gp_elite.core` no longer silences it;
- `typing.get_type_hints` fails on four functions whose annotations name a
  class of a module that comes after theirs (`_detect_dominant_op`, and
  `build_stigmergic_tree` in its three versions), and
  `gp_elite.core.__annotations__` is empty.

What size costs, measured on 1.4.0 (`benchmarks/results_1.5/size/`): up to
100,000 rows, 11 exact laws of 205 (154 at 100,000 rows against 165 at 100),
mostly a matter of time by the rule written before the measurement, by a
margin of one fit, and ten times the time brings back 6 of the 12 fits lost;
twenty variables that play no part in the law, 60 (108 exact laws against
168), mostly a matter of the algorithm: ten times the time gives 120, and
the seed finders limit their combinations of columns as the columns grow.
See point 9 of the limits.

## 1.4.0 — "Signal"

The noise-tolerant seeds. When no binomial form and no function of a
monomial holds the data exactly (an exact power law does not stop it), the
engine places at the start of the search the forms its finders give within
1.5 % of the variance of the target. 1.4 gives that stage more forms: a
second pass that weights the rows by y² and does not need the target to keep
one sign, scans of the finders of the sine, the cosine and the logarithm, and
new forms up to twelve seeds in all. Every seed 1.3.0 placed is still placed,
with the constants its finder gave. The change was decided by a comparison written before it
ran (`benchmarks/results_1.4/PLAN.md`): on the 41-equation bench with
Gaussian noise on the target, the structure of the law came back in 247 fits
of 410 against 203 (1 % and 10 % noise), and in 192 of 328 against 156 on
four new draws of the noise (`benchmarks/results_1.4/n2b/campaign/`).
Measured on the package, side by side with 1.3.0 installed from PyPI
(`benchmarks/results_1.4/release/`) on the 3,092 fits of the bench, of its
noisy and units kinds and of the frozen test sets, at 30 s per fit, and on
the 800 of the TP diagnostic and its frozen set, with the defaults:

- with noise, the structure of the law comes back in 152 and 95 fits of 205
  (1 % and 10 %) against 116 and 87, and with units in 150 and 93 against
  121 and 95;
- without noise, the bench keeps its 171 exact laws of 205, and 174 with
  units, and no equation falls;
- on the 782 fits where both versions place the same noise-tolerant seeds
  (most often none) and neither reaches its budget, the recorded formula
  (its first 160 characters), the error on the test rows and `formula_exact`
  are those of 1.3.0, to the bit. The real data give the same median and the same collapses out of the
  training range;
- every one of the 1,161 models returned under units passed the audit of
  units;
- on the TP diagnostic, simulated tables of ten lab experiments with 10 or
  20 points and 2 % or 5 % noise, the law comes back in 123 fits of 200
  against 126, and in 120 against 120 with units;
- on the frozen test sets, which decide nothing: 214 exact laws of 390 with
  both versions, and 228 with units; 10 of 70 on the Strogatz systems
  against 9; on the frozen noisy set, the structure in 37 and 28 fits of 78
  against 34 and 27, and with units in 37 and 33 against 35 and 32; on the
  frozen TP tables, the law in 107 and 103 fits of 200 with both.

The stage runs whenever those finders hold no exact form, with or without
noise, so 1.4 also moves a few fits on exact data. In the release measurement, the
relativistic addition of velocities (Feynman I.16.6) comes back exact in
10 fits of 17 of the scaling bench against 9; the case of the robustness
check with inputs from 1e-3 to 1e6 returns its law, x1·log(x0), where 1.3.0
returned an approximation; and the example of `time_limit=` in sequence
returns an approximation of R² 0.9979 at its budget of 15 s, where 1.3.0
returned the law at 6.3 s.

### Added
- The second pass, the scans and the twelve seeds of the noise-tolerant
  stage.

### Changed
- The warning of a formula that departs from `predict()` names the clip of
  the arcsine among the guards that can make it depart.
- The README is short. Its longer sections moved to `docs/`, in French to
  `docs/fr/`.

### Fixed
- Found by the release measurement and corrected before the release (L1):
  where an input column is negative throughout, the new scan of the
  logarithm met a form it could not evaluate. The error dropped every form
  of its pass, the scans of the sine and the cosine included, and LAPACK
  printed "On entry to DLASCL ..." on the console. The scan now skips such a
  form. The fault showed in a check of the test suite (M4); on the 3,892
  fits of the benches and of the TP diagnostic of the release measurement,
  run again for one generation, no pass of the scan raised. The corrected
  engine returns what the measured one returned, times aside, on its
  reference configurations, on the 800 fits of the TP diagnostic and its
  frozen set, and on the records of the examples, notebooks and case
  studies; on the 3,092 fits of the benches, its noise-tolerant stage runs
  where the measured one ran (`benchmarks/results_1.4/release/`).

### Known limits
- On a few noisy points, a seed with the structure of the law does not make
  the search keep it. On the point source of the TP diagnostic, 10 or 20
  points with 2 % or 5 % noise, the law came back without units in 14 fits
  of 20 against 18 with 1.3.0, and with units in 20 of 20 with both
  (`benchmarks/results_1.4/n2b/campaign/examine/`).
- At 10 % noise, two equations of the bench lose fits with the structure of
  the law: I.27.6 (2 to 0 of 5, and 5 to 1 with units) and III.15.12 (5 to
  2, and 5 to 1).
- On the simulated battery data of `examples/battery_soh.py`, the equation
  returned on the forward split extrapolates worse than with 1.3.0: R² −3.81
  on the cycles held out, against +0.16.
- Three changes were measured for 1.4 and not adopted
  (`benchmarks/results_1.4/PLAN.md`): a cross-validation on small tables
  (S1), a seed for a constant plus an exponential (E2), and the fit of the
  constants of each noise-tolerant candidate. Their code stays in the
  engine, switched off.

## 1.3.0 — "Arc"

The arcsine. The pools `trig` and `full` have a new operator, `arcsin`, the
arcsine of its argument clipped to [-1, 1]. The pools `physical`, the
default, `poly` and `conserve` are left as they are: the change does not
reach them in the code, and with the pool `physical`, the one measured, the
models are those of 1.2.0 at equal work. Each arcsine carries a constant factor in its
argument, which the fit of constants adjusts. The seeds that hold a function
of a monomial gain the arcsine of a monomial, both the exact seeds and the
noise-tolerant ones. On the ten trigonometric laws of the 41-equation bench,
the two arcsine laws, I.26.2 and I.30.5, come back exact with the arcsine in
8 and 7 fits of 10, on two sets of seeds, where 1.2.0 had none. The other
eight keep their count of exact fits on both sets (20 and 21). On the
second set, I.50.26 loses its one exact fit and III.17.37 gains one.
Measured on the package, side by side with 1.2.0 installed from PyPI
(`benchmarks/results_1.3/release/`), at 30 s per fit, on the 2,780 fits of
the bench, of its noisy and units kinds and of the frozen test set:

- the two arcsine laws come back exact with the arcsine in 8 fits of 10,
  with and without units: 171 exact laws of 205 on the decision bench against
  163, and 174 against 166 with units. I.26.2 and I.30.5 leave the list of
  the equations never recovered;
- with noise, the structure comes back in 116 and 87 fits of 205 (1 % and
  10 %) against 108 and 85, and with units in 121 and 95 against 113 and 98.
  The last is a draw of five seeds: on twenty other seeds, Feynman I.18.12,
  which makes the difference, keeps its structure in 12 fits of 20 with
  both versions (`benchmarks/results_1.3/release/m2/examine/`);
- with the pool `physical`, on the 706 fits where neither version reached
  its budget, the recorded formula (its first 160 characters), the error on
  the test rows and `formula_exact` are those of 1.2.0, to the bit. Where a
  budget was reached, 16 of its 2,250 fits return another formula and 2
  change status, as from one campaign to the next. The real data give the
  same medians and the same collapses out of the training range;
- every one of the 1,005 models returned under units passed the audit of
  units;
- on the frozen test set, which decides nothing: 214 exact laws of 390
  against 213, 8 of 70 on its Strogatz systems with both versions, and 228
  of 390 with units against 229.

The change was decided by a comparison written before it ran
(`benchmarks/results_1.3/PLAN.md`). Two simpler versions were measured
first and not adopted. With the operator alone (A1), the arcsine laws came
back exact with the arcsine in 1 fit of 10. With the operator and its
constant (A2), they did in 3.

### Added
- The operator `arcsin` in the pools `trig` and `full`, printed `arcsin(...)`
  and `asin(...)` in the sympy forms. Under `units=` its argument must be
  dimensionless, and so is its result.
- The seed y = b·f·arcsin(c·g), f and g monomials, where the pool has the
  arcsine: placed when it holds to numerical precision, and among the
  noise-tolerant seeds as the other forms. In the release measurement, the
  exact seed was placed in the 10 fits of I.30.5 without noise. The
  noise-tolerant one was placed in 25 fits: the 20 of I.30.5 with noise, and
  5 of feynman_test_1 of the frozen test set, which has none.

### Known limits
- The seed reaches an arcsine of a monomial only. An arcsine of anything
  else, such as I.26.2, arcsin(n·sin θ), must be built by the search. At
  30 s it did so in 3 fits of 5 at seeds 0 to 4, and in 2 of 5 at seeds 5
  to 9.
- Snell's law on a few noisy points: with 10 or 20 points at 2 % or 5 %
  noise, the law does not come back, with 1.2.0 or 1.3.0. Measured on the
  first version of the arcsine, the curves returned differ from the law by
  less than the noise (`benchmarks/results_1.3/a1/examine/`).
- The printed formula departs from the model more often in the pool `trig`,
  and `formula_exact` says so: in 82 fits of 530 in the release measurement
  against 27 for 1.2.0. At least 47 of the 82 have an arcsine (the records
  keep the first 160 characters of a formula). Where the argument of an
  arcsine leaves [-1, 1] on the data, the clip acts in the model and not in
  the printed formula, which then departs. How many of the 82 depart that
  way is not recorded.
- The pool `full` is measured on two problems only, both in the release
  measurement (`benchmarks/results_1.3/release/m3/`). On Kepler's law
  normalised by min-max, at 40 generations, 1.3.0 is exact in 2 fits of 10
  against 1 for 1.2.0 with the noise-tolerant seeds, as by default, and in
  4 against 3 without them. On the law of the French TP notebook of the
  pool `full`, 1.3.0 had the higher error in 6 to 8 seeds of 10 at each
  budget, which ten seeds do not show to be a difference. With 1.3.0 that
  notebook prints a warning that the formula departs from `predict()`; its
  questions 1 and 2 now follow what 1.3.0 gives.

## 1.2.0 — "Classroom"

A fit of a lab table under the defaults now ends in seconds, and an
exponential law comes back written as one. When the call sets neither
`generations=` nor `time_limit=`, the search stops once the error on the
hold-out rows (the training rows when there are none) has not improved by
1 % in 30 generations; `patience=` sets that number. With a budget set and no
`patience=`, the stop does not act. The printed formula writes a
power of a number as an exponential, and an exponential of one variable with
its scale, `exp(-t / τ)`, only when the rewritten formula still reproduces
`predict()`: the model does not change. Under `units=`, the typed start
accepts products of up to 12 factors and stops drawing at the deadline of
`time_limit=`, so Feynman III.19.51 under units, without noise, ends in about
a second.
Measured on the package, side by side with 1.1.0 installed from PyPI
(`benchmarks/results_1.2/release/`):

- under the defaults, the six fits of the French TP notebook return the
  formulas and the constants of 1.1.0 in 7 to 10 s each, 48 s in all, against
  194 and 198 s with 1.1.0, run in turn on the same day;
- at 30 s per fit, on the 2,780 fits of the bench, of its noisy and units
  kinds and of the frozen test set, no fit changes status (exact, near or
  missed), and the two versions give the same figures: 163 exact laws of 205
  on the decision bench and 166 with units, the structure in 108 and 85 fits
  with 1 % and 10 % noise, the same medians and collapses of the real data,
  and on the frozen test set 214 exact laws of 390, 10 of 70 on its Strogatz
  systems and 229 of 390 with units. Every one of the 1,005 models returned
  under units passed the audit of units;
- the printed formula is rewritten on 287 of these fits; `formula_exact` is
  never changed, and on the 787 fits where neither version reached its
  budget (Feynman III.19.51 under units aside), the formula without the
  rewriting, the error on the test rows and `formula_exact` are those of
  1.1.0, to the bit. 40 fits return another model. 28 of them reached the
  budget in both versions, where the model depends on how far the search got;
  the other 12 are III.19.51 under units, whose typed start the correction
  below changes: two exact in both versions, and ten with noise, which reached
  the budget in both versions too, but where 1.1.0 spent it in its typed start
  and ran one generation, and 1.2.0 runs 35 to 40;
- Feynman III.19.51 under units comes back exact in 0.99 to 1.16 s at five
  seeds, against 342 to 387 s with 1.1.0 and `time_limit=30`; with noise,
  where neither version returns the exact law, it runs its budget, 30.1 to
  30.5 s, against 334 to 421 s.

The stop was decided by a comparison written before it ran
(`benchmarks/results_1.2/PLAN.md`, H1): on the TP diagnostic under the
defaults, a median fit of 6.8 s against 22.8 s without units and 8.1 s
against 32.2 s with them, the law in 126 fits of 200 against 119 without
units and the six laws within reach in 120 of 120 with them; confirmed on
five other draws of the TP diagnostic and five other seeds of the bench. The rewriting of the formula was checked on the TP
fits of the capacitor and of Newton's cooling, which print `exp(-t / τ)`
with τ from 0.951 to 1.058 s and from 522 to 637 s (true values 1 s and
600 s). A third change, an honest message under units, was measured and not
adopted.

### Fixed
- Under `units=`, `time_limit=` did not bound the building of the typed
  starting population: the fast path refused products of more than 8
  factors, and Feynman III.19.51, which needs 9, fell to a blind search with
  no bound in time (`benchmarks/results_1.2/d0/D0.md`): with `time_limit=30`,
  334 to 421 s in the release measurement of 1.1.0, and 600 to 735 s on the
  first machine of the prototypes. The fast path now accepts up to 12
  factors, and once the deadline is reached an island stops drawing as soon
  as it has one tree. The other 40 equations of the bench with their units
  (seed 0, 20 generations, no time limit) and the 40 units fits of the TP
  diagnostic (draw 0, under the defaults) return the models of 1.1.0, to the
  bit.

### Known limits
- The stop can end a search that would still have improved. On the decision
  bench under the defaults, 161 exact laws of 205 against 163 for 1.1.0, and a
  median test R² of 0.802 against 0.809 on the standardised real data
  (`LIMITATIONS.md`, point 10). A call that sets `generations=` or
  `time_limit=` gets its whole budget, and `patience=0` turns the stop off.
- Under `units=`, a constant with units still cannot sit inside a function or
  a sum (a time constant, an offset, a focal length), and on such laws the
  units mode returns poor formulas without saying why.

## 1.1.0 — "Coherent"

The forms that 1.0 fits directly now act under `units=` as well. Under
`units=` the population is typed, and in 1.0 the seed finders (the power law,
B1, E1 and the noise-tolerant N1) placed nothing. They now run under units
too, on the same rows and with the same thresholds, and a seed is placed only
if it passes the gate of dimensions that
every typed tree must pass, so a model returned under units stays
dimensionally consistent. Without units nothing changes. Measured on the
package, side by side with 1.0.0 installed from PyPI, at 30 s per fit
(`benchmarks/results_1.1/release/`):

- on the 41 Feynman equations of the decision bench with their units, five
  seeds: 165 exact laws of 205 against 108; on the five families of 1.0
  (roots, rational forms, trigonometry, exponentials, logarithms), 57 of 90
  against 16; six equations never exact in five seeds, against 13. The median
  fit ends in 0.5 s against 30 s: the seed placed first is the law, and the
  search stops on it;
- with 1 % and 10 % noise, the structure of the law in 113 and 99 fits of 205
  against 79 and 80;
- on the 78 Feynman equations of the frozen test set with their units,
  measured once: 226 exact laws of 390 against 169;
- every one of the 1,005 models returned under units passed the audit of
  units;
- without units, on the 1,775 fits of the bench and the frozen test set, the
  same exact laws, structures, medians and collapses of the real data; the 47
  fits that return another expression all reached the time budget and none
  changes status. Among them, one Strogatz fit out of the training range
  collapses with 1.1.0 and not with 1.0.0, and six more printed formulas depart
  from their model (125 of the 1,775 against 119);
- Feynman II.11.3 with units comes back exact in 5 runs of 5, in about a
  second, against 2 of 5; the 15 equations of the README with units, 15 exact
  against 14; the typed fit of the Kepler case study on the four inner planets
  writes the law `5.45416e-10 * X0 * sqrt(X0)` at every seed, with the constant
  of 1.0, which wrote it in other forms at four seeds of five.

The change was decided by a comparison written before it ran
(`benchmarks/results_1.1/PLAN.md`): 107 exact laws to 165 on U41, then 107 to
166 on five seeds never run.

### Fixed before the release
- Under `units=` with `unknown_constant=True`, the power law finder could place,
  beside the law with exponents rounded to half-integers, a seed with the fitted
  exponents, such as `pow(n, 1.0041) * pow(T, 0.9174) * pow(V, -0.9852)`. It
  passed the gate only because the leading constant may carry any units, and
  its descendants made the typed search look for fractional units. A seed with
  fitted exponents that are not half-integers is now placed under units only
  when those exponents fall on dimensionless inputs. The gas law of the French
  TP notebook took 78 s with the first candidate of 1.1.0 against 50 s with
  1.0.0, timed alone on one day; with the correction, the notebook run in turn
  with both versions on one day gives it 55 s against 56 and 60 s. On the 200
  fits of the units arm of the TP diagnostic, no law is lost and the constants
  are as accurate (`benchmarks/results_1.1/PLAN_U2.md`).

### Known limits
With noise no law is exact, so a search under units runs its whole budget even
when the seed placed at the start is the law. The six fits of the TP notebook
take about the time of 1.0.0 (301 s against 292 s, run in turn on the same
day); the free fall stays slower, 51 s against 44 s
(`LIMITATIONS.md`, point 8).

## 1.0.0 — "Families"

This release fits whole families of laws directly (rational forms, roots,
exponentials, logarithms, sines and cosines of a monomial) and seeds the search
with them, on noisy data too. Measured on the package, side by side with 0.9.0
(`benchmarks/results_0.9/release_1.0/`): on the 41 Feynman equations of the
decision bench, five seeds at 30 s per fit, 163 exact laws of 205 against 88; on
the 78 Feynman equations of the test set frozen before this work, measured once,
213 of 390 against 145; with 1 % and 10 % noise on the bench, the structure of the
law in 105 and 85 fits of 205 against 67 and 66; on the 14 Strogatz systems of
the test set, 7 exact fits of 70 against 8. On the 32 real datasets (7 of the
bench, 25 of the test set, standardised and in their own units), the same median
R² within 0.004 and the same number of collapses out of the training range; 15 of
the 630 fits return another expression. (0.9.0, measured beside 1.0.0 on this
machine, gives 88 and 145; its own release measurement gave 86 and 144: under a
time budget the figures depend on the machine and its load.) On the 15 equations of the README, 15 exact laws instead
of 12, and 15 against 6 for gplearn. Under `units=` these forms do not act
(`LIMITATIONS.md`, point 8). The figures of each change below are those of the
campaign that decided it.

### More laws recovered
- Laws that are a monomial times a power of a binomial,
  y = b·f·(1 + c·g)^p with p one of −1, −½, ½, 1, are fitted directly and
  seed the search: rational laws such as om0/(1 − v/c) or
  q·Ef/(m·(w0² − w²)), the factor 1/√(1 − v²/c²), the square root of a sum of
  two terms. Once the binomial is known such a law is a straight line in log
  scale; for each candidate g the constant c is searched in one dimension and
  the exponents of f follow by least squares. The seed is placed only when the
  form holds to numerical precision, so on real or noisy data this change
  alone places nothing (the noise-tolerant seeds below lift that threshold). On the 41 equations of the decision bench with five seeds, at 30 s
  per fit, the exact law is recovered 124 times in 205 instead of 86 (126
  instead of 86 on five seeds never run); the families of rational laws and
  of roots, never recovered by 0.8.0 or 0.9.0, reach 35 of their 40 fits,
  each in less than a second. No seed was placed on any of the 260 fits on
  real data (`benchmarks/results_0.9/PLAN_PHASE4.md`, change B1).
- Laws that are a monomial times a function of a monomial are fitted
  directly too, by the same rule: y = b·f·exp(c·g), b·f·log(c·g),
  b·f·tanh(c·g), b·f/cosh(c·g), and, with a pool that has sine and cosine,
  y = f·(a + β·sin(ω·g) + γ·cos(ω·g)). The function inverted, the first four
  become power laws once one constant is searched in one dimension; for the
  trigonometric form, ω is searched on a grid. The seed is placed only when
  the form holds to numerical precision. On the same bench, with the change
  above, the exact law is recovered 157 times in 205 instead of 124 (155
  instead of 126 on five seeds never run), among which n0·exp(−m·g·x/(kb·T)),
  n·kb·T·log(V2/V1), a law in 1/cosh, 3·p·cos θ·sin θ/(4π·ε·r³) and
  2·U·(1 − cos(k·d)), each in less than a second; no seed was placed on any
  of the 520 fits on real data, with the default pool or with `"trig"`
  (`PLAN_PHASE4.md`, change E1). Together, the five families of laws that
  0.8.0 and 0.9.0 never recovered on this bench (roots, rational forms,
  trigonometry, exponentials, logarithms) go from 0 to 55 of their 90 fits.

### Fixed
- With `unknown_constant=True`, the value of the deduced constant could differ
  from the coefficient of the returned formula when the model hid a second
  constant inside a function or a sum: on Kepler's law in SI units, seed 0
  returned `5.45084e-10 * sqrt(X0 * sqrt(X0²)²)` and announced 4.34e-10 s/m^1.5.
  When the model is a constant times a product of powers of the inputs, the
  constant is now read off its predictions, in the estimator and in the
  console. On seven typed fits of Kepler's law, the same models in both
  versions, 0.9.0 departed from the coefficient in two (−20 % and +344 %) and
  1.0.0 in none
  (`benchmarks/results_0.9/release_1.0/m3/deduced_constant_*.txt`).
- When parallel islands cannot start (a script without
  `if __name__ == "__main__":`), the engine no longer says that the results
  are identical: it says that the islands then run in sequence, which is
  slower and can return another model (the known issue of 0.9.0).

### Noisy data
- When no form holds exactly, the seeds of the power law and of the two
  changes above are sought again with their thresholds lifted, and each form
  is judged as the data judge it: it becomes a seed if it leaves at most
  1.5 % of the variance of the training target unexplained. With Gaussian
  noise on the training target of the 41 equations, the structure of the law
  (the returned model, its constants refitted on clean data, reproduces the
  clean test rows) is retrieved in 106 fits of 205 instead of 69 with 1 %
  noise, and 86 instead of 68 with 10 % (103 instead of 64 and 81 instead of
  65 on five seeds never run); without noise the exact laws go from 157 to
  160. On the real data of the bench no such form fits better than 2.6 %,
  and none was placed on the 520 real fits. Known limit: on exact data that
  no exact seed covers, an approximate form can draw the search away from the
  law (seen on Kepler's law normalised by min-max: exact in 1 fit of 10
  instead of 3 at 40 generations). `benchmarks/results_0.9/PLAN_PHASE5.md`,
  change N1.

### Case studies and limits
- What GP_ELITE does not do, in English and in French (`LIMITATIONS.md`,
  `LIMITATIONS.fr.md`): nine points, each with the measurement behind it.
- Three notebooks on public data, in English and in French
  (`examples/case_studies/`), each with its source, what the engine returns,
  what it does not find, and a check on data kept out of the fit: Kepler's
  third law with units (the units of the constant, and G·M☉ within 0.002 %
  from the four inner planets), Hubble's measurements of 1929, and
  Nikuradse's pipes in full, with a roughness removed from the fit. Their
  figures come from `benchmarks/case_studies.py`, for five seeds;
  `benchmarks/real_nikuradse.py` takes `--seed`.

## 0.9.0 — "Steady"

This release makes the search with `units=` faster with the same models
(more than five times on Feynman II.11.3), names the exact formulas of the Pareto front when the
returned formula departs from the model, and is the first measured on a test
set frozen before any decision of its work. The search itself does not
change: every change tried on it during this work was measured against
criteria written before it ran, and none met them (they are listed in
`benchmarks/results_0.9/`, with their numbers).

The release was measured as installed from its wheel
(`benchmarks/results_0.9/release/`); on the whole suite of the 0.9 work it ran
side by side with 0.8.0 installed from PyPI on the same machine, each fit
started with both versions at the same time. Without
`units=` the two return the same model at equal work; at 30 s per fit they
return the same expression on 1,746 of 1,775 fits, the others differing
where the deadline falls. On the 41 equations of the decision bench with
five seeds, both recover the exact law 86 times in 205 (88 for 0.8.0 on the
machine of its own measurement: under a time budget the figures depend on
the machine). On the frozen test set, measured once for this release and
never used to decide: 144 exact laws in 390 fits on 78 Feynman equations
absent from the decision bench, 7 in 70 on the 14 Strogatz systems, and a
median test R² of 0.747 on the folds of 25 real datasets, with 36 models of
125 collapsing (R² < 0) when they predict outside the training range
(`benchmarks/results_0.9/release/m2/`). The figures of the README, of the
notebooks and of the paper that 0.8.0 had measured were measured again on
the wheel: the laws, formulas and counts are those of 0.8.0, the times those
of a different machine (`benchmarks/results_0.9/release/README.md`); the
figures new in 0.9.0 come from the records of its work
(`benchmarks/results_0.9/`), and those that describe 0.7 or the campaigns of
0.8 are kept as they were measured.

- The search with `units=` is faster and returns the same models, bit for
  bit. Its typed operators computed again, millions of times per fit, the
  same keys of dimensions and the same test of whether a dimension can be
  built from the inputs (hundreds of thousands of least-squares solves);
  they now compute them once per set of units, and the crossover infers the dimension of every
  subtree in one pass. On Feynman II.11.3 (40 generations, seeds 0 to 9,
  two fits at a time on one 4-core machine), the median run goes from 179 s
  to 33.5 s, and a typed generation costs 1.44 times an untyped one instead
  of 8.5. The thirteen reference configurations, the
  ten II.11.3 fits and the three laws of the unknown-constant mode return the
  same models as 0.8.0, and two new tests compare the typed operators with the 0.8.0 code
  (`benchmarks/results_0.9/PLAN_PHASE3.md`).
- The README said that setting `seed=` and `parallel=` returns the same model
  on another machine. It does on the same machine; on another one, NumPy's
  floating-point functions (`exp`, `tanh`...) can differ in the last digit
  with the instructions the processor offers, and the search can then take
  another path. The README now says so.
- `test_delivered_formula_is_the_model` assumed that no numerical safety net
  acts on the Pareto candidates of its data. On one of GitHub's Windows
  runners one did (Python 3.14, the run started by the tag v0.8.0:
  https://github.com/ariel95500-create/gp-elite/actions/runs/37277459477),
  with the same code, seed and package versions as runs that passed, and the
  engine flagged that formula inexact as documented. The test
  now checks the flag: a formula flagged exact reproduces `predict()`, and an
  inexact returned model warns.
- `CITATION.cff`: the date of 0.8.0 was corrected to 5 October 2026, the
  day it was published on PyPI (it said 30 September 2026, the date the
  release was prepared); the file now gives 0.9.0 and the day of its
  publication.
- The README now advises `normalize='none'` for laws with an angle inside a
  sine or a cosine (13 of 50 fits exact against 2 of 50 on the ten
  trigonometric laws of the bench), and the default for real data. Leaving
  the columns as given by default when their scales are close (the setting
  `normalize='smart'`), for every pool or only for the trigonometric ones,
  was measured and not adopted: on real data it predicted worse out of the
  training range (`benchmarks/results_0.9/PLAN_TRIG.md`).
- When the formula of the returned model departs from `predict()`, the
  warning now says how many entries of `result.pareto` have an exact formula
  and names the most accurate of them on the hold-out. No model changes. Two
  ways of making the returned formula always exact were measured and not
  adopted: rejecting such candidates during the search lost exact laws, and
  removing them at the final selection lowered the test R² on real data
  (`benchmarks/results_0.9/PLAN_PHASE2.md`).

## 0.8.0 — "Swift"

This release makes the engine faster (the speed-ups alone return the same
models), recovers more laws, and fixes failures a user could meet without
being told: data whose values are far from 1, and unusable inputs. Every
change meant to improve the search or the final selection was decided by a
comparison whose hypothesis and criteria were written before it ran
(`benchmarks/decision_bench.py`: the 41 equations of
`benchmarks/feynman_bench.py` with five seeds, six real PMLB datasets
standardised as SRBench does, and seven, those six and nikuradse_1, in their
own units, at 30 seconds per fit; plans in `benchmarks/results_0.8/PLAN.md`,
results and raw records in `benchmarks/results_0.8/RESULTS.md`). Changes that
did not meet their criteria are listed there too, with their numbers. The
corrections listed under Fixed were not subject to such a decision;
`RESULTS.md` and the other files of `benchmarks/results_0.8/` show what they
change.

At 30 seconds per fit, on the 41 equations with five seeds (205 runs), the
release returns the exact law (1 - R² < 1e-9 on held-out points) 88 times,
measured last (campaign R); 0.7.0 did 64 times, in the first campaign, on the
same machine (each change's own effect is given below, measured against the
engine without it). On the six real datasets, standardised, the engine of
campaign 5b (the later changes do not act there) keeps the median test R² of
the folds (0.809 against 0.808 for 0.7.0); out of their domain it has fewer
collapses (R² < 0: 5 against 7 in 30 fits), but the worst is deeper (-224 on
228_elusage, against -43 on 210_cloud). Side by side at equal work (100
generations, 0.8.0 as of commit `b0e12cf`, whose later changes act neither
without a time limit nor on these data), 0.8.0 takes 0.44 of the time of
0.7.0 on the 15 equations of the README (0.58 per generation, less per fit
because it finds the exact law at the first generation more often: 40 fits of
75 against 9) and finds 54 exact laws against 46; on the real datasets it
takes 0.58 of the time (medians of per-fit ratios), with a slightly lower
test R² (median 0.809 against 0.815; worse on 14 folds, better on 9).

### Faster, same models
At equal seed and equal work, the changes below return the same model as
before, bit for bit (checked on 13 reference configurations by
`benchmarks/speed_equivalence.py`, and by `tests/test_speed_equivalence.py`).
`import gp_elite` takes 0.08 s instead of 0.92 s (median of seven fresh
processes; pandas and scikit-learn are imported only where needed).
- ε-lexicase selection processes cases by blocks: when a block of cases
  eliminates no candidate, it is passed in one NumPy operation. Same draws,
  same parents.
- Levenberg-Marquardt computes each column of its Jacobian by re-evaluating
  only the path from the constant to the root.
- A tree is interpreted until it has been evaluated three times, and only
  then compiled.
- Stigmergic sampling tables are frozen while a generation is produced;
  protected operators, tree copies and the simplifier are cheaper; the
  prediction cache can no longer be fooled by a reused array identifier.

### Fixed
- **Data far from 1.** A target of order 1e-9 or 1e20 (SI units make this
  common: farads, joules per molecule, pascals of a star) came back as a
  constant or a wrong straight line, with a negative R² and no warning that
  the fit had failed; a column of order 1e-19 was not normalised, and
  predictions above 1e12 were clipped. The search now works on y divided by a
  power of ten when its standard deviation lies outside [1e-3, 1e3], and the
  model, its formula and its MSEs come back in the units of y; the division by
  max|x| leaves only null columns at 1. `benchmarks/scale_check.py`, eleven
  scales from 1e-34 to 1e30: the law is recovered at all eleven on the
  release, against 2 with 0.7.0.
- **The square of a negative constant** was evaluated negative during the
  search.
- **`seed=` alone reproduces a fit**, whatever `PYTHONHASHSEED` is: tree
  hashes no longer depend on Python's string hashing. The note asking for
  `PYTHONHASHSEED=0`, printed once per process even with `verbose=False`, is
  gone.
- **Unusable inputs are refused** instead of fitted: a missing or infinite
  value is named with its row and column, a non-numeric column is named. With
  0.7.0, a missing value in y or in a column the law uses went through, and
  the fit returned an unrelated formula without a warning; a non-numeric
  column stopped the fit on a conversion error that did not name it
  (`benchmarks/bad_input_check.py`). `predict()` checks the number of columns
  and returns NaN for a row with a missing or infinite input (0.7.0 returned
  0).
- **`time_limit=` is kept more closely.** The variants of the final polish
  stop one second after the deadline, or one second after they start if that
  is later. At 30 s per fit on the 41 Feynman equations, the time spent
  beyond the budget falls from 1.26 s (median; 6.3 s at most) to 1.03 s
  (1.85 s at most), with the same 88 exact laws (campaign R); a 15 s budget
  on 3,000 rows ends at 16.7 s (`benchmarks/time_limit_check.py`).
- An exact law was printed with the rounding noise of its offset
  (`8.88178e-16 + v1 * v2 / v3`), or with a power 0 of a positive
  sub-expression; such a term is no longer printed (the model does not
  change, and the printed formula is still checked against it).

### Changed — the search and the final selection
Each item below met the criteria written before its campaign (numbers at 30 s
per fit, 205 Feynman runs, against the engine without the change, whose fits
come from the campaign that measured it).
- **Early stop relative to the scale of y, and constants fitted for the form
  that is judged.** The search stopped at a hold-out MSE of 1e-6 whatever the
  unit of y; it now stops only on a law exact to numerical precision, so a
  search that finds only an approximation uses its whole budget. And
  Levenberg-Marquardt fitted the tree alone, while the search judges it after
  the linear scaling a + b·f: it now fits the constants of the scaled form
  (variable projection). Together: 69 exact laws against 58 (sign test on the
  runs exact for one engine only, p = 0.019); on real data, a median paired
  difference of +0.000 and as many collapses.
- **A formula that reproduces the model is preferred** among candidates the
  data cannot tell apart: fits whose printed formula departs from `predict()`
  (`formula_exact` False) fall from 28 to 11 out of 265, and from 6 to 0 out of
  60 on real data, at the cost of 6 exact laws (63 against 69, the tolerance
  written in the plan). The stigmergic co-occurrence graph, queried with the
  wrong key, now finds fragments that contain constants.
- **Right structures are finished into exact laws.** For each finalist of the
  final selection, the constants are fitted to convergence, and variants
  give each term of a sum its own coefficient (sqrt((x2-x1)² + (y2-y1)²) on
  columns divided by different maxima needs one); a variant enters the
  selection only if it reproduces the hold-out to numerical precision, so it
  never replaces an approximate model by another. 75 exact laws against 64
  (I.8.14 from 0 to 5 of 5); on real data no variant was ever admitted. About
  0.7 s more per fit at the sizes measured (140 to 500 rows).
- **Power laws are seeded.** When the data follow a power law (a monomial
  fitted on the logarithms explains 99.9 % of the variance of log|y|), that
  monomial, with its exponents rounded to halves, and with its fitted
  exponents if the pool has `pow`, starts in the initial population. 88 exact
  laws against 75: q1·q2/(4π·ε·r²) from 2 to 5 of 5, III.19.51 from 0 to 5;
  none lost; never triggered on the real datasets, where that fit explains at
  most 96 % of the variance of log|y| on the training rows.
- A champion or finalist polished by Levenberg-Marquardt keeps a scale and
  an offset that match it (a defect of the development version of variable
  projection, found in campaign 4 and never released; as a correction, it was
  kept whatever campaign 5 showed: 64 exact laws against 63).

The polish and the seeds were first measured without their restriction, and
failed on collapses on real data; the restricted versions were designed after
seeing those failures and measured on the same equations, seeds and splits,
and the 99.9 % threshold of the seeds was set knowing that the real datasets
stay well below it. On these real datasets the restricted mechanisms never
act, by construction: their real-data criteria show that they do no harm
there, not that they would help on data closer to a power law.

### Added
- `normalize="grouped"`: one scale factor for the columns whose magnitudes
  are within a factor 10 of each other, so that sums and differences of
  same-kind variables keep their form. Measured and left as an option: +6
  exact laws out of 205 (within the scatter between equivalent engines) and 2
  more collapses on real data out of domain.
- `SRResult.sympy_expr()` and `ParetoEntry.sympy_expr()`: the sympy expression
  with one symbol per column, right for column names sympy would misread
  (`E`, `I`, names with spaces).
- `benchmarks/decision_bench.py` (A/B comparison of two engines at equal time
  or equal work, one process per fit), `benchmarks/small_data_check.py`,
  `benchmarks/scale_check.py`, `benchmarks/robustness_check.py`,
  `benchmarks/bad_input_check.py`, `benchmarks/typed_generations_check.py`,
  `benchmarks/speed_equivalence.py`; `benchmarks/feynman_bench.py --normalize
  none`.

### Measured and not kept
- The speed-up (with the fix of the negative square) does not find more laws
  in the same time: twice the generations in 30 s, 64 exact laws against 64.
- A warning based on how much the predictions grow just outside the training
  box does not predict out-of-domain failure (3 of 8 collapses caught, 5 false
  alarms): not shipped.
- The polish of finalists without the exact-only rule, and power-law seeds
  without the power-law test: as many or more exact laws (+11 and +15, against
  +11 and +13 for the versions kept), and one and two more collapses on real
  data.

### Measured on this release
Every figure of the README and the notebooks was re-measured on the release
(commit `cdddaf0`) or comes from `RESULTS.md`; raw results and logs are in
`benchmarks/results_0.8/`, with the commands in its README. Each method is
judged on the model it returns:
- Feynman benchmark, 15 equations, one seed: 12/15 exact and 13/15 within
  1e-3, as with 0.7.0, but not the same laws: I.8.14 now comes back exact and
  III.15.12 within 1e-3, while I.18.12 (r·F·sin θ) is missed. Without the
  column normalisation (`normalize="none"`), the three laws with a sine or a
  cosine all come back exact. With `units=` declared, 14/15 exact, each in its
  textbook form. Against gplearn on the same data: 12/15 against 6/15 exact,
  ahead on 8 equations, behind on one (I.18.12).
- `units=` on Feynman II.11.3, 5 seeds: 5/5 dimensionally valid against 0/5,
  median size 27 against 59 nodes, and two runs in five recover the exact law.
  The typed search takes longer than with 0.7.0: 149 s per run (median)
  against 57 s. 0.7.0 stopped a search once its hold-out MSE fell below 1e-6,
  0.8.0 only on an exact law, so the typed runs that end on an approximation
  now use all their generations; per generation, the typed search takes
  about a fifth less time than with 0.7.0 (two seeds, run side by side;
  diagnostic D2 in `RESULTS.md`). `time_limit=` bounds it.
- Robust mode: the error is divided by six at 10 % outliers, with no gain at
  20 %, on the bundled example.
- Data size (`normalize="none"`, 5 equations): the four equations other than
  I.16.6 recovered exactly at every size from 25 to 10,000 points, in every
  run; I.16.6 is not recovered exactly at any size. The five fits take 108 s
  in total at 1,000 points and 284 s at 10,000.
- Unusual inputs (`benchmarks/robustness_check.py`, 16 cases: constant,
  null or duplicated columns, three rows, inputs and targets of order 1e±150
  and 1e±200...): each returns a model with finite predictions, and 15 of the
  16 formulas reproduce `predict()`.
- Printed formulas (`benchmarks/formula_fuzz.py`, 1,500 random trees): 1,461
  exact, each matching `predict()` through sympy (0.7.0: 1,448); 38 inexact
  because a safety net acts, 1 because of the rewriting.
- `operators=` respected in 48 fits out of 48; `time_limit=15` ends at 16.7 s,
  sequential or parallel (single runs; 0.7.0: 17.3 s and 16.5 s).
- The simulated battery example (`examples/battery_soh.py`) extrapolates
  worse than with 0.7.0: R² -0.314 on the forward split, against +0.594,
  still ahead of the two tree ensembles (-2.5 and -2.3).

## 0.7.0 — "Sound"

Not published on its own: these changes reach users with 0.8.0.

This release fixes what an external review of 0.6.1 found, and re-measures
every number the README quotes on its final code. Defaults that change:
`normalize="auto"` (measured below), the population of the default `fast`
preset (300 → 400), and the number of generations of `speed="thorough"` and,
in `GPEliteRegressor`, of each preset (below). The final selection gains two
rules, both measured below; the evolutionary search itself has no new
heuristic.

### Fixed — the delivered formula
- **The formula is written in your variables, for every normalisation, and
  checked.** The engine searches on rescaled inputs, and up to 0.6.1 the tree
  was printed with the raw column names but the scaled values: `y = 3x` on
  `x` in [1, 5] came out as `15.0 * x`, in `expression` as in `sympy()`. (The
  development branch after 0.6.1 folded the scaling into `sympy()` for the
  division-by-max normalisation only; with min-max, then the default for any
  column with a non-positive value, or z-score, its exported formula was
  still wrong.) The 0.6.1 entry below says
  `sympy()` is numerically equivalent to `predict()`: that held only without
  scaling.
  Now `expression`, `equation_`, `pretty()`, `sympy()`, every Pareto entry and
  the console (mode 6) give the formula in the raw variables, with the
  rescaling folded into its constants, and the fit checks that it reproduces
  `predict()` on the training data (`result.formula_exact`). Protected
  operators are written as the engine computes them where it matters on the
  data (`sqrt(|u|)` when `u` changes sign, sign-aware even powers). Property
  tests cover division-by-max, min-max, z-score and no scaling, one and several
  variables, signed and positive data (`tests/test_guarantees.py`); of 1,500
  random trees, the 1,448 whose formula is reported exact all reproduce
  `predict()` once parsed by sympy; of the 52 others, 51 involve a safety net
  of the engine and one an ill-conditioned expression (`benchmarks/formula_fuzz.py`).
- **A model is evaluated with its own constants.** Compiled functions,
  predictions, fitness values and simplified forms were cached under a hash
  that rounds constants to 4 decimals, so two trees differing only further
  down shared one entry: `predict()` could compute with the constants of
  another model (compiled earlier, possibly in an earlier fit of the same
  process), `simplify()` merged `1.00001*x + 1.00002*x` into `2*(1.00001*x)`,
  and two identical fits in a row could return different models (measured in
  robust mode). Every cache of values is now keyed on the exact tree.
- **A power with a variable exponent no longer jumps where the exponent is an
  integer.** The engine's power keeps the sign of its base for a constant
  integer exponent (`pow(u, 3)` is `u³`), but it applied that branch row by
  row to exponents that depend on the variables as well: the model jumped
  wherever such an exponent landed exactly on an integer, which division by
  max|x| guarantees on a column's extreme row. The search could exploit the
  jump as a row indicator, and no readable formula reproduced the model (seen
  on the standardised PMLB dataset 561_cpu, where `formula_exact` was False).
  A variable exponent now always gives `|u|^v`, the function the formula
  prints. This changes
  the search, which is why every figure below was measured after it.
- **A formula that departs from the model is never delivered silently.** The
  formula is the plain mathematical function; where one of the engine's
  numerical safety nets acts on the training data (a clipped or capped power,
  a division by a near-zero denominator), or, rarely, where rounding ruins an
  ill-conditioned expression, it departs from `predict()` on those rows. `formula_exact` is then False and the fit warns with the number of
  rows concerned. Measured: 6 of the 70 fits made with the default
  normalisation in `benchmarks/norm_signed.py`.
- `mse_train` was computed on all rows, hold-out included; it now uses the
  training rows only. `r2_validation` is documented for what it is: the
  hold-out also chooses the returned model, so it is an optimistic selection
  score, not an independent estimate of generalisation.
- `unknown_constant=True` with a shifting normalisation (`minmax`,
  `standard`) returned a wrong constant value through the estimator (the
  console already declined); it now returns `None`, as documented in 0.6.0.

### Fixed — dimensional guarantees
- The engine's validity gate and the post-hoc auditor share one semantics:
  `1 + 2·x` with `x` in metres is rejected by both (the gate accepted it).
- A power with a non-constant exponent requires a dimensionless base (`x^z`
  with `x` in metres used to pass as metres).
- Unit strings are fully validated: `m garbage`, `m/(s` and `m/s2` raise
  instead of being silently read as something else.
- `operators=` is respected everywhere: the typed generator used `sin`, `exp`,
  `sqrt`... under `operators="poly"`, and the stigmergic builders could insert
  `sin`/`cos` under `operators="physical"`. 48 fits with the `poly` and
  `physical` pools, with and without `units=`: 0 out-of-pool operator
  (`benchmarks/pools_check.py`).

### Added
- **`time_limit=`** (seconds): the search stops cleanly at the deadline and
  returns the best model found so far, instead of being killed without a
  result by an external timer. Remaining time is shared between restarts;
  `result.time_limit_reached` and `result.restarts_completed` say what
  happened. Overshoot measured at about two seconds on a 15 s budget
  (17.3 s sequential, 16.5 s parallel, 3,000 rows,
  `benchmarks/time_limit_check.py`): the final polishing and selection run
  after the last generation. That is more than the one generation plus one
  second the check had set in advance for the sequential case. A budget that is not reached changes nothing:
  same model with and without `time_limit=3600` (checked on one problem, and
  by a test).
- **`speed="thorough"`**: population 400, four islands, 200 generations by
  default in both `symbolic_regression` and `GPEliteRegressor`, the regime
  for looking for an exact law. `GPEliteRegressor(generations=None)` now takes
  its default from `speed` (30, 40, 60 and 200 generations for `ultrafast`,
  `fast`, `normal` and `thorough`; it was 40 for every preset).
- `SRResult.sympy()`, `ParetoEntry.sympy()`, `formula_exact`.

### Changed
- **`normalize="auto"` divides every column by its max |value|**, signed
  columns included (they went through min-max, which turns each variable into
  `a*(x - x0)` and breaks multiplicative structure). Decided on a criterion
  written before measuring (`benchmarks/norm_signed.py`, raw results in
  `benchmarks/results_0.7/`). On 8 laws with signed inputs × 5 seeds: exact
  recoveries 20/40 against 7/40, near ones 30 against 27. On 6 real PMLB
  datasets standardised as SRBench does × 5 folds: median test R² 0.808
  against 0.808, mean 0.781 against 0.775, worst fold 0.406 against 0.399;
  divmax is better on 16 of 30 paired folds, no collapse on either side, and
  the delivered formulas are shorter (median 16 nodes against 20). On real
  data it is a wash; on laws it is a clear gain.
  `normalize="minmax"` remains available.
- **A law found exactly is no longer traded for a shorter approximation.**
  The final choice keeps the smallest candidate within 0.3 % of R² of the
  best, to avoid fitting noise. The rule was found on Feynman I.18.12, where
  an earlier state of the engine returned `0.0776 + 0.9967*r*F*sin(1.0106*th)`
  while `r*F*sin(th)`, exact, was in the front. When the best candidate reproduces the hold-out to numerical
  precision (MSE ≤ 1e-12 × variance) there is no noise to avoid, and only
  exact candidates stay eligible. Measured: the rule never fired on the 60
  real-data fits of the normalisation study nor on the 60 of the guard study;
  on the Feynman benchmark it acted on two equations, I.14.4 and I.6.20a,
  both returned exact.
- The default `fast` preset uses a population of 400 instead of 300, so each
  generation evaluates a third more candidates.
- Unknown option values raise `ValueError`: `operators="phsyical"` used to
  become `"physical"`, `speed="fats"` the `normal` preset, and
  `normalize="divmx"` min-max scaling, silently.
- The console (mode 6) printed the engine's internal expression with the real
  column names (`24.97 * elongation` for the law `250 * elongation`); rescaled
  columns now carry a prime, and the law in your columns follows.
- **Scripts without an `if __name__ == "__main__":` guard** no longer have
  their whole computation run again by every worker process when parallel
  islands start (the workers use the `spawn` start method on every system,
  Linux included, and re-import the script): the engine detects it, finishes
  on one core with the same result and warns once. Checked on
  Python 3.9, 3.11 and 3.14, with 120 and 3,000 rows: the workers receive the
  data through a temporary file and are probed with empty tasks first, as
  otherwise the parent could wait forever on a worker that had already exited
  (from about 3,000 rows, and on Python 3.9 at any size).
- With `verbose=False`, the worker processes of parallel islands no longer
  print their progress.
- The API writes no file. It used to write `gp_elite_log.csv` into the
  installation directory or the current one.
- Near-domain guard at the final selection: among candidates the parsimony
  rule considers equivalent, one that explodes just outside the data (a pole
  between two training points) is no longer preferred. Measured cost: none —
  on 60 real-data folds (6 PMLB datasets × 2 seeds × 5 folds,
  `benchmarks/near_guard_study.py`) it never intervened, and none of the 299
  front candidates exploded on the test folds. One fold (210_cloud, 108
  rows) returned a poor model, test R² −0.58, without any candidate
  exploding: the guard targets poles, not a weak fit. Its benefit is shown on
  constructed cases (a spurious pole between training points, in
  `tests/test_guarantees.py`). The one real collapse seen with 0.6 (210_cloud,
  thorough preset, one fold at R² = −8e10) could not be reproduced on another
  platform, so whether the guard would have caught it is not verified.
- Benchmarks judge every method on the model it returns. `duel.py` used to
  score GP_ELITE on the best point of its Pareto front chosen by looking at
  the test set, and gplearn on its single returned program;
  `feynman_bench.py` reported the front. `examples/robust_regression.py` kept
  the best of three runs by comparing with the true law.

### Measured on this release
Every figure in the README was re-measured on 0.7.0 (raw results and logs in
`benchmarks/results_0.7/`, commands in its README), each method judged on the
model it returns:
- Feynman benchmark, 15 equations, one seed: 12/15 exact (1−R² < 1e-9 on
  held-out data), 13/15 within 1e-3; with `units=` declared, 14/15 exact, each
  in its textbook form. Against gplearn on the same data: 12/15 against 6/15
  exact, ahead on 7 equations, behind on none.
- `units=` on Feynman II.11.3, 5 seeds: 5/5 dimensionally valid against 0/5,
  median size 17 against 41 nodes, and two runs in five recover the exact law
  (none did in 0.6).
- Robust mode: error divided by six at 10 % outliers, no gain at 20 % on the
  bundled example (the 0.6 table showed a best-of-three chosen with the true
  law).
- Data size (`normalize="none"`, 5 equations): the four equations other than
  I.16.6 recovered exactly at every size from 25 to 10,000 points, in every
  run; I.16.6 missed at every size; median time ×2 from 1,000 to 10,000
  points.

### Project
- Continuous integration on Linux (Python 3.9–3.14) and Windows.
- `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `SECURITY.md`; `CITATION.cff`
  updated; `__version__` read from the installed metadata (the 0.6.1 wheel
  reported `0.6.0`).
- Real datasets used by the studies are frozen by content hash
  (`benchmarks/pmlb_frozen.py`).
- `examples/battery_soh.py` normalised its test data twice; its data file is a
  simulation and is now labelled as such everywhere.
- Removed a dead first definition of `fitness()`, silently overwritten by the
  second.

## 0.6.1

### Fixed
- **`sympy()` now returns a sympy-parsable string.** It previously returned the
  human-readable display form, where `sq` renders as `²` and `cube` as `³`,
  which `sympy.sympify()` cannot parse — so on a majority of fitted models the
  method that promises sympy handed back a string sympy rejected. Operators are
  now mapped explicitly (`sq`→`**2`, `cube`→`**3`, `max2`→`Max`, `min2`→`Min`,
  `step`→`Heaviside`, `is_even`→`Mod`, with domain-guarded `sqrt`/`log`), and an
  unmapped operator raises instead of silently producing an undefined function.
  The returned string is numerically equivalent to `predict()` (checked to
  ~1e-10). Conversion is centralized in `core.node_to_sympy`.

### Added
- **`pretty()`** returns the previous human-readable form (with `²` and `³`),
  for display. Use `sympy()` for a parsable string.

## 0.6.0 — "Bench"

### Added
- **Physical units in the console** (mode 6, generic CSV). The dimensional
  constraint and the mystery-constant deduction were reachable only from the
  Python API, while mode 6 targets exactly the user who knows what their columns
  mean. Mode 6 now asks for the units of the feature columns and of the target,
  then offers to deduce an unknown dimensioned constant. Declining is one
  keystroke and the previous behaviour is unchanged. Verified end to end on a
  Hooke's-law CSV: returns `[kg / s^2]` and 250.0 against a true 250, on two
  independent platforms.
- Unrecognised unit bases are now flagged. `normalize_units_arg` accepts any
  token as a new dimension — useful for exotic quantities, dangerous for a typo,
  since `metre` instead of `m` silently creates an incompatible base and the
  search then finds nothing. The console lists unknown bases and names the
  recognised ones, without blocking.

### Notes
Constant values are folded back into the raw units of the input columns. This is
only possible under multiplicative normalisation (`auto` on positive features,
or `divmax`); with `minmax` or `standard`, which shift, the units are reported
without a value and the reason is stated.

## 0.5.0 — "Unknown"

### Added
- **Mystery-constant mode** (`unknown_constant=True`). Until now, fitted
  constants were dimensionless (the AI Feynman convention), which put any law
  whose constant carries units out of reach of the constrained search: on
  Hooke's `F = k·x`, no dimensionless constant can relate metres to newtons and
  the engine correctly refused to build anything. The leading multiplicative
  constant may now *carry* a dimension, deduced by homogeneity as
  `target / dim(f)`. The estimator exposes `constant_units_`,
  `constant_value_` and `constant_units_string()`.

  Validated on three reference laws where the answer is known in advance
  (`benchmarks/test_constante_mystere.py`, 20 generations, 1 restart): Hooke
  recovers `kg/s²` and 250.0; Newton recovers `m³/kg·s²` and 6.674e-11; the
  ideal gas law recovers `kg·m²/K·mol·s²` and 8.31446 against a true
  8.314463. All three at R² = 1.000000, structure exact.

- `normalize="none"` — an identity scaler, for callers who want the engine to
  see raw columns.

### Implementation notes
Under `unknown_constant`, the validity gate no longer requires an expression to
*reach* the target dimension, only to *have* a well-defined one; typed
generation draws a random reachable surrogate target so the initial population
spans several dimension classes. Normalisation is deliberately kept on — an
early version disabled it so the constant would be physical, which broke the
gravitation case, since raw `m₁·m₂` reaches 1e8 while the engine clamps at
`_SAFE_LIMIT = 1e6`. Instead the estimator folds the scale factors back into
the reported constant, recovering the per-column exponents by re-running the
dimensional inference with one pseudo-dimension per column. A non-monomial
expression yields `constant_value_ = None` rather than a wrong number.

### Notes
Opt-in and inert by default: `units=` without `unknown_constant` behaves exactly
as in 0.4.1, and without `units=` the engine is byte-identical (8 fits across two
operator sets and four seeds, plus the robust and multi-restart modes). The 19
repository tests pass, as does `verif_v041.py`.

## 0.4.1 — "Lawful" (fixes)

### Fixed
- **`units=` returned numerically wrong models.** `fitness()` and `raw_mse()`
  scored candidates on their linearly-scaled form (`a + b·f(x)`), while
  `wrap_linear_scaling` was disabled under `units=` because the additive offset
  breaks dimensional homogeneity. The champion was therefore *selected* on a
  scaled score and *delivered* unscaled: exact structure, wrong constant,
  negative R². Under `units=` the engine now regresses through the origin
  (`b·f(x)`, no offset) — dimensionally sound, and materialised in the delivered
  tree. On `y = ½·m·v²`: R² goes from **-1.89 to 1.000000**, same size (7 nodes),
  still 1/1 dimensionally valid.
- **Dimensional state leaked between fits.** `_DIM_GATE_DIMS` / `_DIM_GATE_TARGET`
  are module globals, set on a `units=` fit and never reset. Any ordinary fit
  that followed *in the same process* silently ran with the dimensional gate
  active: the same fit scored R² = 1.000000 in a fresh process and **R² = -1.71**
  after a `units=` fit. They are now synchronised on every `evolve()` call, and
  the scale-only flag is propagated to the parallel workers.
- **Float64 overflow in the Levenberg–Marquardt optimizer.** Unbounded
  `sq`/`cube`/`*` chains could reach ~1e198 and overflow during the Jacobian
  products (`overflow encountered in matmul`). Residuals and the Jacobian are
  now bounded. No change to sane fits.

### Notes
Non-regression verified without `units=`: 8 fits (2 operator sets x 4 seeds)
plus the robust and multi-restart modes are byte-identical to 0.4.0.

## 0.4.0 — "Lawful"

### Added
- **Dimensionally-constrained search** (`units=`, `target_units=`): constructive
  typed generation, dimension-preserving mutation and crossover, and a validity
  gate in `fitness()` that rejects unsound candidates from every code path.
  Units accept plain strings (`"m/s"`, `"kg*m/s^2"`, `"J"`, `"s^-1"`) or
  dimension dicts, plus per-name and per-index forms.
- `dim_search.py`, built on the existing `dimensions.py` algebra so that the
  post-hoc auditor and the constrained search cannot diverge.

Without `units=`, 0.3.0 behaviour is unchanged.

## 0.3.0 — "Trust"

### Added
- **Residual diagnostics** (`result.diagnostics(X, y)`): a high R² only says
  the curve passes near the points, not that the model is right. Runs the
  classic residual checks and prints a plain verdict — *structure* (leftover
  curvature = a missing term), *normality* (skew/kurtosis = outliers or wrong
  error model), and *independence* (Durbin-Watson autocorrelation, opt-in via
  `ordered=True` for time series). See `examples/residual_diagnostics.py`.

- **Structural stability analysis** (`stability_analysis(X, y)`): the direct
  answer to the launch's most-repeated critique ("resample the data and you
  get a different formula"). Refits on bootstrap resamples and reports how
  often each structural form recurs, together with the median fit R². The two
  numbers separate three regimes honestly: a dominant form at high R² (trust
  it), several forms at high R² (a real law, not uniquely identified — pick by
  parsimony), or a recurring form at low R² (signal too weak, trust nothing).
  See `examples/stability_bootstrap.py`.


- **Dimensional consistency audit** (`check_dimensions`, `audit_pareto`): the
  direct answer to the launch critique that exponents like `temperature/cycle`
  are physically meaningless. Declare the units of your columns and target; a
  small unit-algebra walks each formula and flags the physical violations
  (non-dimensionless arguments to exp/log/sin, adding a length to a time, a
  dimensioned exponent). It's a post-hoc auditor, not a search constraint
  (that's heavier, still on the roadmap): it tells you which Pareto forms are
  candidate laws and which are empirical-only. See `examples/dimensional_audit.py`.


- **scikit-learn estimator** (`GPEliteRegressor`): standard fit/predict/score,
  works in Pipelines / GridSearchCV / cross_val_score, exposes the discovered
  equation via `.sympy()` and `.equation_`. Passes sklearn's full
  `check_estimator` conformance suite (sklearn 1.6+ tag API supported). This is
  the entry ticket for SRBench. A rehearsal harness
  (`benchmarks/srbench_dryrun.py`) runs the SRBench-style protocol (train/test
  split, fit through the wrapper, report test R²): internal dry run solved 9/11
  sampled Feynman equations at R²_test > 0.999.

## 0.2.2 — 2026-07-06

### Fixed
- **Exports can no longer crash a finished run.** `export_grammar` (meta-
  learning JSON) previously raised on `PermissionError` and destroyed the
  results of a completed evolution. All exports now fall back to the system
  temp directory, and on total failure print a clear warning with a hint
  (OneDrive / Windows "Controlled Folder Access" can block Python writes)
  — the run always completes. Reported on Windows, mode 1 + SEQ transfer.
- One missed French string in benchmark mode translated.

## 0.2.1 — 2026-07-02

### Changed
- **English user interface**: all runtime messages, the interactive menu
  (including mode 7 FORECAST), prompts, reports, warnings, public docstrings
  and error messages are now in English (~150 strings). Yes/no prompts accept
  `y`/`yes` (mapped safely — `y` still selects *poly* in the operator-pool
  choice). French code comments are retained for now; internal i18n is on the
  roadmap. `README.fr.md` continues to serve French readers.

### Fixed
- `examples/kepler_demo.py`: pass raw units to `predict()` (the scaler is
  applied internally). Restores the showcase R² = 1.000000.

## 0.2.0 — 2026-07-02

### Added
- **Levenberg–Marquardt constant fitting** (default; `CONST_OPT_LM=False`
  reverts to legacy Adam). Machine-precision constants — e.g. Coulomb's
  `q1·q2/(4πεr²)` recovered exactly (1−R² ≈ 8e-32). 6–14× faster on
  constant-heavy problems.
- **Native multi-restart** (`restarts=N`): candidate archives merged across
  runs (shared deterministic hold-out), one global selection. Turns seed
  variance into reliability.
- **Pareto front output** (`result.pareto`, `ParetoEntry` objects with their
  own `.predict`): the full complexity ↔ accuracy staircase.
- **Forecast / extrapolation mode**: `extrapolate_feature=`,
  `extrapolate_direction=` — beyond-domain divergence probes, linear safety
  floor, frontier meta-selection. New **mode 7** in the interactive menu.
- **Composition motif seeding** (Pythagorean, reciprocal sums, Gaussian…) for
  nested structures; automatically disabled in extrapolation mode.
- Reproducible benchmarks: `benchmarks/feynman_bench.py` (15 equations,
  frozen protocol) and `benchmarks/duel.py` (gplearn head-to-head).

### Fixed
- **Reproducibility**: parallel workers now use a fixed hash seed; identical
  results per seed within a process. Across invocations: run with
  `PYTHONHASHSEED=0` (documented).
- Robust `api.py` import outside a package (file-next-to-file usage, Windows).
- Motif × extrapolation interaction (forecast regression).

### Numbers (frozen protocol, PYTHONHASHSEED=0)
- Feynman, 15 equations: **10/15 exact recoveries (67%)**, 14/15 < 1e-3.
- gplearn head-to-head (same data/splits, generous budget for gplearn):
  **67% vs 40%** exact; GP_ELITE ahead on 9 equations, tied 5, behind 1.
- Battery SOH forecasting (true extrapolation, unseen cycles): median R²
  **+0.52** vs +0.34 (linear regression), zero divergent models.
