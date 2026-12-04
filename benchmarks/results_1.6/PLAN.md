# Plan of version 1.6: the variables first

Written on 3 December 2026, the day 1.5.1 was published, before any change
to the engine and before any measurement of this phase. Method as before:
- one process per fit, `PYTHONHASHSEED=0`, one BLAS thread;
- the criteria are written here before the measurement they judge;
- the frozen test sets are never used to decide;
- times are compared only between fits run on the same machine, in the same
  campaign;
- the tests of a change are written and committed before the change;
- every deviation from this plan goes to the author.

The author validates this plan before any change (gate 17), and decides at
the same gate what `seed=None` means (below). He decides the publication of
1.6 after its measurement (gate 18).

Gate 17: the author validated this plan in full on 3 December 2026, and
chose (a) for `seed=None`: it stays the model of seed 0, written in the
documents.

Added on 4 December 2026, by the author's decision: the corrections C11 and
C12 (below), two faults of mode 5 of the console found beside the report of
C10 (`c10/console_bugs.txt`), in 1.5.1 as published.

## What 1.6 has to do

**The variables.** The size study of 1.5 measured 1.4.0, whose models 1.5.1
returns at equal inputs, on the 41 equations of the decision bench, 1,000
training rows, five seeds, 30 s per fit, with variables added that play no
part in the law (`../results_1.5/size/README.md`):
- 168 exact laws of 205 without added variables; 144, 139 and 108 with 5,
  10 and 20 added. Ten times the time gives 120 with 20 added. The number of
  variables is mostly a matter of the algorithm, by the reading written
  before the study.
- **The seeds lose most of it.** They find 150 laws without added
  variables, 135, 130 and 100 with 5, 10 and 20, and find no law they did
  not find without them. More time does not bring them back.
- **Why, read in the code.** Of the 50 laws the seeds lose with 20 added
  variables, 40 came from the binomial seed finder and 10 from the
  elementary one. Both build a library of monomials of the columns, and
  both cut it as the columns grow, to bound their time:
  - the binomial finder tries monomials of three columns only up to six
    columns of one sign, and gives up when its library passes 4,096
    monomials, which happens from 23 such columns;
  - the elementary finder tries monomials of three columns only up to
    eight columns, and pairs of columns in its sine and in its exponential
    only up to eight columns.
- **The search** still finds laws (8 with 20 added variables, against 18
  without), and 26 of the returned formulas take in an added variable.

The author decided on 24 November 2026, on reading the study, that 1.6 takes
the variables first, starting with the seed finders, by a plan whose
criteria are written before any measurement; the rows come after it.

**Four points of the audit of 1.5** (`../results_1.5/release/audit/`), left
out of 1.5.1 because their correction changes results:
- **6:** the dimension of `max2` and `min2` is computed as a product of
  their arguments', where it is their common one;
- **8:** the import of a grammar by the menu of the console, and the
  transfer between the problems of its benchmark, do nothing: `evolve`
  empties the library of fragments, the co-graph and the memory of
  sequences at its start, just after the console filled them;
- **10:** in the Syracuse mode of the console with parallel islands, the
  bias towards the little-used features is off in the workers, which never
  reset their counter of usage;
- **`seed=None`,** the default, gives the model of seed 0 (since 1.5.1 its
  docstring says so). What it should mean is the author's to decide.

So 1.6 has one change of the engine, V1, measured and adopted by itself, and
three corrections, C6, C8 and C10, which change no model of the API; and,
by the decision of gate 17, S on `seed=None`.

Not in 1.6:
- **the search on many variables:** the formulas that take in added
  variables, and the laws the search loses. A change of the search is
  planned once V1 is measured, on what its campaign shows;
- **the rows:** a sample of the rows above a number of rows, so that
  GP_ELITE stays the same, bit for bit, below it; then lexicase by blocks of
  rows only if the sample does not suffice (decision of 24 November);
- what the earlier plans left out and still holds (point 11 of
  `LIMITATIONS.md`).

## The benches

- **Dvar, the design bench of V1.** The cells k5, k10 and k20 of the size
  bench (`../results_1.5/size/size_bench.py`): the 41 equations of F41
  without noise, 1,000 training rows, 5, 10 and 20 added variables, seeds 0
  to 4, 30 s per fit: 615 fits per version. An added column is drawn over
  the range of one of the law's variables, and the columns are put in an
  order drawn for the equation. Its failures were read to design V1: it
  decides, and it is not a test set.
- **Dvar under units, k20u.** The cell k20 under units: each added column
  takes the unit of the variable whose range it copies; 205 fits per
  version. The size bench gets this cell.
- **Dreal.** The kinds real and realraw of `phase1_bench.py` (R6 and R7raw):
  130 fits per version. Two of their datasets have seven columns.
- **New draws of the added variables.** The size bench draws its added
  columns, and their order, once per equation and cell. It gets a draw
  option: draw d ≥ 1 draws other added columns and another order, the law's
  own rows unchanged; draw 0, the default, is today's, checked to leave its
  jobs and data unchanged.
- **A frozen test set, TF78 with added variables.** The 78 equations of
  TF78, 1,000 training rows, 10 and 20 added variables drawn as for F41,
  seed 5, the first of the test seeds: 156 fits per version. The size bench
  gets these cells. Their baseline is measured with 1.5.1 from PyPI before
  any change of the engine, and only its counts are read. It never decides;
  the release measures it again, paired with 1.5.1, and publishes it as
  measured.
- **Without added variables nothing should move.** Every equation of F41 has
  at most six variables, and every table of the TP diagnostic at most
  three, so V1 does not act on them (below). The decision benches of the
  earlier plans are therefore not run for V1: the identity is checked in
  its mechanics, and measured again at the release.

## The corrections C6, C8 and C10

Each as the corrections of 1.5.1 were made: its tests first, failing on
1.5.1, committed before the correction; then the correction, one commit;
then the whole suite, recorded. None changes a model of the API, so for
each, A1 of 1.5 in full (the 13 reference configurations, F41, U41 and
F41N1 under the defaults, the TP diagnostic and the example of the console)
returns the models of 1.5.1, identical.

- **C6:** `max2` and `min2` take the dimension of their arguments, which
  must be the same, as for `+` and `-`; with two different dimensions the
  expression is inconsistent. `check_dimensions`, `audit_pareto` and the gate
  of dimensions use it. No pool of the API holds `max2` or `min2`: they come
  only from the pools of the console, its Syracuse mode and its cleaner
  island.
- **C8:** `evolve` keeps what the console gave it: an imported grammar, and
  the libraries carried from one problem of the benchmark to the next. Any
  other run starts empty, as today. A test: after an import, the first
  generation draws from the imported fragments.
- **C10:** the workers of the parallel islands reset their counter of usage
  at the start of each evolution, as the main process does, so that the bias
  of the Syracuse mode acts in them too. Reported beside, deciding nothing:
  mode 5 of the console with parallel islands, seeds 0 to 4, before and
  after.

### C11 and C12 (added on 4 December 2026)

Made as C6, C8 and C10: their tests first, failing on 1.5.1, committed
before the corrections; then each correction, one commit, and the whole
suite after each; then A1 of 1.5 in full returns the models of 1.5.1,
identical. Both touch only mode 5 of the console.

- **C11:** the verification on a few famous values, after the final result
  of mode 5, takes the features of each value from the row of the dataset
  (which holds every integer from 2 to N_MAX, in order, normalised as the
  model saw them). It built 4 features of an older dataset while the
  dataset has 10: the console ended on an IndexError, and never exported
  the grammar of the run.
- **C12:** mode 5 loads the shared grammar of the folder when the file is
  there, as mode 4 and the command line `SYRACUSE` load it (structural
  rules only, decay 0.4). Its test also read `nd_key`, a name only mode 4
  sets: with the file in the folder, mode 5 stopped before its search. A
  rule naming a terminal this problem lacks cannot place it: the memory of
  sequences keeps only the operators of the active pool and the terminals
  of the problem (`next_op`, `build_top_down`).

## S: what `seed=None` means (decided at gate 17)

- **(a) It stays the model of seed 0,** written in the README and the pages
  of usage, in both languages. No model changes. Recommended: a class that
  fits the same table gets the same formula, and the pages already say to
  pass other seeds to see how much the results vary.
- **(b) It draws a seed for each call,** as scikit-learn reads
  `random_state=None`, gives it back in the result, and a call with that
  seed gives the model again. Two default calls then return different
  models. Before it, every bench is checked to pass its seeds explicitly,
  and its tests are written first, as for the corrections.

## Change V1: the seed finders choose their columns

V1 acts only where a finder cuts its library today. Below its limit each
finder is the one of 1.5.1, operation for operation.

1. **The screen.** A finder past its limit ranks its columns by how much of
   the target each one explains alone among the others: for each column,
   the share of the variance of the target lost when its terms are taken out
   of a least-squares fit on the terms of every column (the column, its
   square, and its logarithm when it keeps one sign). The target is y, and
   also log|y| when y keeps one sign, the larger loss counting. Ties keep
   the order of the columns. It uses the rows the finder works on, and NumPy
   only.
2. **The binomial finder,** past six columns of one sign, adds to the
   library it builds today the monomials of three columns of the six columns
   ranked first. Where today it gives up, from 23 columns, it builds instead
   the library of one to three columns on those six. Its power law f keeps
   every column, as today.
3. **The elementary finder,** past eight columns, adds the monomials of
   three columns of the eight ranked first to its library of f, and the
   pairs of those eight to the libraries of g of its sine and of its
   exponential.
4. **Every pass,** the exact one and the noise-tolerant ones, builds its
   libraries this way. The thresholds, the scores, the number of seeds
   placed and the order in which the finders run do not change.

**What V1 does not change:** every table of at most six columns, so F41,
U41, their noisy kinds and the TP diagnostic, model for model; the search,
the final choice and the printed formula.

### Mechanics of V1, before any fit of its campaign

1. **The identity.** A1 of 1.5 in full on the candidate returns the models
   of 1.5.1, identical (the configuration B_cpu has seven columns, scaled,
   none of one sign: V1 does not act on it).
2. **The screen.** On the 123 tables of Dvar (41 equations, 5, 10 and 20
   added variables, draw 0), it is reported whether every variable of the
   law is among the six and the eight columns ranked first. If a variable of
   the law falls out of the six in more than 12 of the 123 tables, the cause
   goes to the author before the campaign.
3. **No seed lost.** On these 123 tables, every exact seed that 1.5.1
   places is placed by the candidate. The tables where the candidate places
   the law's seed and 1.5.1 does not are reported.
4. **Time.** The time of the seed stage on these tables is reported, beside
   that of 1.5.1.
5. **Tests:** the suite passes, with the new tests of V1, written first: the
   screen ranks the law's columns first on a small table with added columns;
   past its limit, the binomial finder finds a law whose monomial g has
   three columns among 23; below the limits, the finders return what they
   return in 1.5.1.

### Campaign V1 (decides)

A is 1.5.1 from PyPI (`/venv151p`). B is the wheel of the candidate, in a
fresh environment with the same packages. The two run paired on Dvar,
k20u and Dreal.

V1 is adopted when all of these hold:
1. **20 added variables:** B has at least 20 more exact laws than A in k20
   (of 205).
2. **5 and 10 added variables:** k5 and k10 together have at least 10 more
   exact laws in B than in A (of 410), and neither has fewer than A minus
   3.
3. **No equation lost:** no equation exact at three seeds or more in A, in
   one of the cells k5, k10 and k20, falls to one seed or none in B.
4. **Under units:** k20u has no fewer exact laws in B than A minus 3, and
   every model returned under units passes `check_dimensions`.
5. **Real data:** the median test R² of the R6 folds is not more than 0.005
   below A's. R6 and R7raw have not more than 2 more collapses out of domain
   than A.
6. **Time:** in each cell of Dvar, the median time from the start of a fit
   to its first generation is at most twice A's.

Reported beside the criteria, deciding nothing:
- the exact and near laws by equation and cell;
- the seeds placed, elementary and noise-tolerant, by cell;
- the returned formulas that take in an added variable;
- the median generations of the fits that run to their budget.

**Confirmation.** Draws 1 to 4 of the added variables, cells k10 and k20,
seed 0: 328 fits per version. V1 is kept when B has at least 15 more exact
laws than A over the 328 fits, and no fewer than A minus 3 in each cell.

If V1 is not adopted or not kept, the cause is examined and goes to the
author. Its parts (the binomial finder, the elementary one) can then be
measured one by one.

## Order, and what follows a failure

1. The bench options (k20u, the draws, the cells of TF78), each checked to
   leave the existing jobs and data unchanged; the baseline of TF78 with
   added variables, with 1.5.1.
2. C6, C8 and C10, and S if the author chooses (b): tests first, one commit
   each, the suite after each, then A1.
3. V1: its tests, its mechanics, its campaign, its confirmation.
4. A change not adopted, or not kept at its confirmation, is withdrawn from
   the candidate, and its cause goes to the author.
5. The engine stays pure Python and NumPy.

## The release of 1.6

As for 1.4 (`../results_1.4/PLAN_RELEASE_1.4.md`): M1 to M5, then gate 18.
Its plan is written before its first measurement, with 1.5.1 from PyPI as
the reference. What 1.6 adds:
- **M2** runs Dvar, k20u and TF78 with added variables, besides the benches
  of the earlier releases, where the models of 1.5.1 are expected wherever a
  table has at most six columns;
- **M3** measures again every public figure V1 can move, among them point 9
  of `LIMITATIONS.md`;
- **the documents:** point 9 of the limits, the CHANGELOG, the pages of
  what's new, of units (C6), of features (C8) and of usage (S), in both
  languages.

## Records

`benchmarks/results_1.6/`: the bench options and their checks, the
baseline of TF78 with added variables, the corrections and their suites,
the mechanics, the campaign and the confirmation of V1, and the release.

## Cost

Estimated on 4 cores, from the times of the size study and of the
campaigns of 1.4:
- the bench options and the baseline of TF78 with added variables: about
  an hour;
- C6, C8 and C10: their tests and suites, and A1 twice: about 3 hours;
- V1: its mechanics, about 2 hours; its campaign, 950 fits per version run
  paired, about 4 hours; its confirmation, about 1.5 hours;
- the release, M1 to M3: about 16 hours.

About 27 hours of machine time in all, beside the work on the engine.
