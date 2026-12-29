# Fifth plan of the trial "shape seeds": scattered data, one rule less

Written on 29 December 2026 at 23:01 UTC, after `RESULTS4.md` and before any
measurement this plan judges. Same machine, both engines side by side. It adopts
nothing.

## The change

1. **The final choice asks all the rows, and only that.** The comparison row by
   row on the hold-out goes. On scattered data, a formula shorter than the best on
   the hold-out, and within its standard error, is kept unless the BIC over all
   the rows is more than 10 against it.
2. **Under 20 rows of hold-out (100 rows in all by default), scattered data are
   left as in 1.6.0**, and the call warns.

The rest of `PLAN4.md` stands: the forms looked for on scattered data, kept for
the final choice, and the check on 2,000 rows with one column swapped.

## What served to choose it

The failure was seen on the tables of the project; the correction was chosen on
the eleven tuning tables of `PLAN4.md`, by playing the final choice again on the
candidates that 168 searches had kept, against the choice of 1.6.0:

| a shorter formula is refused when | mean test R² | median size | better | worse |
|---|---|---|---|---|
| never beyond one standard error (1.6.0) | 0.540 | 11 | | |
| the hold-out, row by row, is against it | 0.560 | 20.5 | 61 | 23 |
| all the rows are firmly against it (BIC) | 0.571 | 20.5 | 70 | 15 |
| one or the other (`PLAN4.md`) | 0.571 | 26 | 86 | 32 |
| both | 0.562 | 15 | 46 | 7 |

The second rule does as well as the two together, with half the losses and shorter
formulas.

## The benches

A is gp-elite 1.6.0 from PyPI, B the wheel of this commit with
`shape_seeds=True`; `real_tables.py`, one process per fit, 30 s.

- **R6 and R7raw**, 5 folds and the far rows held out, seeds 2 and 3: 156 pairs.
  New searches, but tables that showed the failure.
- **Eleven tables this trial has not opened** (`new2` in `real_tables.py`), seed 0,
  66 pairs: `auto_insurance_losses` without its rows with a missing value, and ten
  of Rdatasets, of which only the header and the number of rows were read: Boston,
  Auto, diamonds, bdims, penguins, GAGurine, quakes, NOxEmissions, CASchools and
  engel.

## Criteria

Those of `PLAN4.md`. The change stays in the branch when all of these hold:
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
time, the five laws of `PLAN4.md`, the planets.
