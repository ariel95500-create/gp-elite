# Fourth plan of the trial "shape seeds": scattered data

Written on 29 December 2026 at 21:06 UTC, after the results of the third
version (`RESULTS3.md`) and before any measurement this plan judges. Same
machine, both engines side by side. It adopts nothing.

## Where it comes from

On 511 giant planets, about 40 % of the variance of the radius is scatter that the
mass and the temperature do not explain. There `shape_seeds=True` did nothing,
and said nothing, for two reasons:

- the stage gives up when a smooth fit leaves more than a tenth of the variance,
  and a form more than 1.5 % away from the data is not placed;
- even with a good formula among the candidates, the final choice returned the
  line `0.78 + 0.31*T`: it prefers the shortest formula within one standard
  error of the best, and on such data one standard error is a lot.

## The change, with the option on only

1. **The stage also looks for forms on scattered data**, where a smooth fit
   leaves more than a tenth of the variance. There it stops after its third
   step (a power law, one shape, a sum of effects of separate columns), the
   threshold of 1.5 % does not apply, and the forms are also kept for the final
   choice.
2. **The final choice compares row by row**, when the best candidate leaves more
   than a tenth of the variance of the hold-out, of 20 rows at least. A shorter
   candidate must, besides the rule of today, be within one standard error of
   the best on the differences of their squared errors; and the BIC over all the
   rows, one parameter for each constant, must not be more than 10 against it.
   The rule only takes candidates away from those of today: at worst it returns
   the best on the hold-out.
3. **A formula that runs away is set aside**, on the same data: a candidate that
   goes two ranges of y beyond the data, on 2,000 rows of which one column is
   taken from another row.

On other data the engine does what the third version did.

## What served to write it, and judges nothing

Eleven tables, none from the benches of the project: the giant planets (with two
columns, then four), concrete shrinkage, river bedload, the diabetes table of
scikit-learn, and six of PMLB (`218_house_8L`, `503_wind`, `542_pollution`,
`560_bodyfat`, `695_chatfield_4`, `_deprecated_195_auto_price`); 1,000 rows of
each at most, 5 folds, 30 s, seed 0. Mean test R² of the folds, a fold below -1
counted as -1:

| | 1.6.0 | option on |
|---|---|---|
| giant planets, 2 columns | 0.479 | 0.559 |
| giant planets, 4 columns | 0.522 | 0.594 |
| concrete shrinkage | 0.213 | 0.431 |
| river bedload | 0.299 | 0.470 |
| diabetes | 0.449 | 0.462 |
| house_8L | 0.510 | 0.559 |
| wind | 0.730 | 0.736 |
| auto_price | 0.655 | 0.658 |
| chatfield_4 | 0.829 | 0.833 |
| bodyfat | 0.971 | 0.971 |
| pollution | 0.156 | 0.156 |

The first four rows of the second column were run with this version; in the
others its final choice was played again on the candidates the searches had
kept. These figures are too good for a table never seen: they led the choices
below.

- One standard error rather than a half, one and a half or two; a half gained
  little more, with formulas one and a half to two times as long.
- Stopping after the third step: on eight of these tables, the best form alone
  predicts new rows as well or better than with the two steps that follow
  (median R² 0.542 against 0.520), in three quarters of the time.
- The BIC over all the rows: on the same candidates, 36 fits better and 11 worse
  (of 168).
- The check on 2,000 rows would have stopped the two formulas that ran away in
  110 fits, one of them of 1.6.0. It takes away one candidate in twenty.

## What the change can touch among the laws

Of the 321 fits of the second and third campaigns, five: one law of LT12b that
no version found, III.9.52 at 1 % on a draw where it is missed, and I.50.26 at
10 % on three draws. They are run again.

## The benches

A is gp-elite 1.6.0 from PyPI, B the wheel of this commit with
`shape_seeds=True`; `real_tables.py`, one process per fit, 30 s.

- **R6 and R7raw**, 5 folds and the far rows held out, seeds 0 and 1: 156 pairs.
  They are 13 benches but seven distinct tables: R6 is six tables with their
  columns standardised, R7raw the same six in their own units and `nikuradse_1`.
- **Eight PMLB tables this trial has not opened**: `1089_USCrime`, `201_pol`,
  `227_cpu_small`, `527_analcatdata_election2000`, `537_houses`,
  `659_sleuth_ex1714`, `auto_insurance_losses`, `nikuradse_2`; split the same
  way, seed 0: 48 pairs.

## Criteria

The change stays in the branch when all of these hold:
1. **No loss on the tables of the project.** The median test R² of the folds of
   R6, and that of the folds of R7raw, are not more than 0.005 below A's. None of
   the 13 benches loses, on the mean of its ten folds, both more than 0.01 of R²
   and more than twice the standard error of the ten differences.
2. **No more accidents.** On R6 and R7raw, folds and far rows together, not more
   than two more collapses (test R² below 0) than A, of 156 pairs.
3. **New tables.** More pairs better than worse, by more than 0.005 of R², and
   not more than one more collapse than A.
4. **Nothing else moves.** Without the option, the models are those of 1.6.0 to
   the last bit on the 149 fits of the last check.
5. **Tests.** The test suite passes.

Reported beside the criteria, deciding nothing: the size of the formulas, the
time, the five laws, the planets by cross-validation.
