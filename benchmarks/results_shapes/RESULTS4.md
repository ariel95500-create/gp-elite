# Results of the fourth plan: scattered data

Measured on 29 December 2026 with the commit `a7b802b`, as `PLAN4.md` says. **One
criterion of five is missed, by little.** The change is corrected, not withdrawn,
and measured again: `PLAN5.md`.

| criterion | asked | measured | |
|---|---|---|---|
| R6, median test R² of the 60 folds | not under 1.6.0 - 0.005 | 0.811 -> 0.804 | **missed** |
| R7raw, median test R² of the 70 folds | the same | 0.867 -> 0.863 | held |
| none of the 13 benches clearly loses | | the worst: -0.004 | held |
| collapses (R² < 0), of 156 | not over 1.6.0 + 2 | 6 -> 7 | held |
| tables never opened: better against worse | more better | 8 against 5 | held |
| the same: collapses | not over 1.6.0 + 1 | 2 -> 3 | held |

The check without the option and the test suite were not run on this commit; they
are criteria of the fifth plan.

## The tables

Mean test R² of the ten folds (5 folds, 2 seeds), then the far rows held out, one
figure for each seed.

| | 1.6.0 | option | far rows, 1.6.0 | far rows, option |
|---|---|---|---|---|
| R6 547_no2 | 0.432 | 0.435 | 0.33, 0.37 | 0.46, 0.40 |
| R6 712_chscase_geyser1 | 0.765 | 0.767 | 0.75, 0.75 | 0.71, 0.65 |
| R7raw 210_cloud | 0.798 | 0.795 | 0.81, -6.08 | 0.60, -11.75 |
| R7raw 228_elusage | 0.647 | 0.718 | -10.54, 0.19 | -1.03, -0.64 |
| R7raw 547_no2 | 0.447 | 0.460 | 0.28, 0.23 | 0.38, 0.14 |
| R7raw 561_cpu | 0.954 | 0.953 | 0.81, 0.10 | 0.81, 0.10 |
| R7raw 690_visualizing_galaxy | 0.962 | 0.961 | 0.93, 0.81 | 0.87, 0.94 |
| R7raw 712_chscase_geyser1 | 0.761 | 0.760 | 0.73, 0.69 | 0.64, 0.63 |
| R7raw nikuradse_1 | 0.986 | 0.998 | 0.84, 0.92 | 0.94, 0.99 |

The four other tables of R6 give the same models with and without the option.

Of the tables never opened, seven could be read; `auto_insurance_losses` has
missing values, which gp-elite refuses. In the folds, `201_pol` goes from 0.689
to 0.787, `537_houses` from 0.597 to 0.622, `659_sleuth_ex1714` from 0.680 to
0.691; the four others stay within 0.003. On the far rows of `227_cpu_small`, the
option falls from 0.97 to -0.19.

## What went wrong

- **On `712_chscase_geyser1` the option returns formulas twice as long for
  nothing** (11 nodes against 5 in R6): the same error in the folds, a larger one
  on the far rows. The hold-out has 36 rows, and the rule took a gap on these few
  rows, for the best of 64 candidates, as evidence.
- **On two small tables** (`210_cloud`, `228_elusage`; 17 and 9 rows of hold-out)
  the forms placed are a column or its square root. They move the search, for
  better or worse, and the final choice has too few rows to judge them.

The records are in `records/fourth/`.
