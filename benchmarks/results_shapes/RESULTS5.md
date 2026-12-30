# Results of the fifth plan: scattered data

Measured on 30 December 2026 with the commit `6ae6e0b`, as `PLAN5.md` says.
**The five criteria hold.** The change stays in the branch, with the option on
only.

| criterion | asked | measured |
|---|---|---|
| R6, median test R² of the 60 folds | not under 1.6.0 - 0.005 | 0.813 -> 0.813 |
| R7raw, median test R² of the 70 folds | the same | 0.857 -> 0.873 |
| none of the 13 benches clearly loses | | none |
| collapses (R² < 0), of 156 | not over 1.6.0 + 2 | 3 -> 3 |
| tables never opened, 66 pairs | more better than worse | 26 against 15 |
| the same: collapses | not over 1.6.0 + 1 | 2 -> 3 |
| without the option, against 1.6.0 | the same to the last bit | 149 of 149 |
| the test suite | passes | 421 tests |

## The tables of the project

Mean test R² of the ten folds (5 folds, 2 seeds), then the far rows held out, one
figure for each seed. The 13 benches are seven distinct tables.

| | 1.6.0 | option | same model | far rows, 1.6.0 | far rows, option |
|---|---|---|---|---|---|
| R6 210_cloud | 0.802 | 0.790 | 11 of 12 | 0.81, 0.81 | 0.81, 0.81 |
| R6 228_elusage | 0.694 | 0.694 | 12 | 0.15, -0.10 | 0.15, -0.10 |
| R6 547_no2 | 0.443 | 0.451 | 7 | 0.33, 0.40 | 0.33, 0.40 |
| R6 561_cpu | 0.964 | 0.964 | 12 | -61.96, 0.94 | -61.96, 0.94 |
| R6 690_visualizing_galaxy | 0.958 | 0.958 | 10 | 0.94, 0.92 | 0.94, 0.92 |
| R6 712_chscase_geyser1 | 0.764 | 0.765 | 11 | 0.68, 0.75 | 0.68, 0.75 |
| R7raw 210_cloud | 0.738 | 0.748 | 11 | < -99, 0.81 | < -99, 0.81 |
| R7raw 228_elusage | 0.653 | 0.652 | 11 | 0.37, 0.32 | 0.37, 0.32 |
| R7raw 547_no2 | 0.427 | 0.466 | 1 | 0.23, 0.30 | 0.34, 0.23 |
| R7raw 561_cpu | 0.951 | 0.951 | 12 | 0.83, 0.48 | 0.83, 0.48 |
| R7raw 690_visualizing_galaxy | 0.963 | 0.961 | 4 | 0.91, 0.94 | 0.83, 0.91 |
| R7raw 712_chscase_geyser1 | 0.764 | 0.759 | 6 | 0.75, 0.75 | 0.73, 0.75 |
| R7raw nikuradse_1 | 0.988 | 0.998 | 0 | 0.92, 0.76 | 0.99, 0.99 |

On `210_cloud`, `228_elusage` and the standardised `690_visualizing_galaxy` the
option does nothing, and the call says why. The five fits that differ there come
from the clock: a fit stops at its time limit, and two runs of the same engine do
not always stop at the same generation. This is where the largest mean loss comes
from, 0.011 on R6 `210_cloud`: one fit of twelve.

## Tables never opened

One seed: mean test R² of the five folds, median size of the formulas, far rows.

| | 1.6.0 | option | size | far rows |
|---|---|---|---|---|
| penguins, body mass | 0.740 | 0.802 | 5 -> 34 | 0.65 -> 0.83 |
| GAGurine | 0.685 | 0.741 | 7 -> 18 | -21.12 -> -21.12 |
| diamonds, price | 0.839 | 0.846 | 7 -> 13 | 0.43 -> 0.63 |
| quakes, magnitude | 0.756 | 0.762 | 13 -> 22 | 0.76 -> 0.74 |
| engel | 0.768 | 0.768 | 6 -> 6 | 0.76 -> 0.76 |
| bdims, weight | 0.967 | 0.967 | 65 -> 65 | 0.99 -> 0.99 |
| NOxEmissions | 0.674 | 0.673 | 10 -> 14 | 0.24 -> 0.65 |
| Auto, consumption | 0.848 | 0.844 | 13 -> 29 | 0.90 -> 0.91 |
| CASchools, reading | 0.819 | 0.813 | 19 -> 17 | 0.80 -> 0.92 |
| auto_insurance_losses | 0.230 | 0.224 | 35 -> 45 | 0.10 -> -0.06 |
| Boston, prices | 0.694 | 0.685 | 36 -> 36 | 0.74 -> 0.83 |

In the folds, 20 fits are better and 13 worse, by more than 0.005 of R²; on the
far rows, 6 better and 2 worse.

## The laws

With the option on, 153 of 155 fits of known laws give the same model to the last
bit as the third version. Of the five fits of `PLAN4.md` that the change could
touch, none finds its law, before or after.

## The planets

They served to write the change, so they prove nothing about it. They show what it
does (`planets.py`, `giant_planets.csv`). On the radius of 511 giant planets, from
their mass M, their temperature T, the metallicity Z and the mass S of their star,
1.6.0 returns `0.78 + 0.31*T` for four seeds of five. With the option, four seeds of
five return

    R = 1.0126 + 0.605 * S / M^(1/3) * exp(-3.244 * sqrt(Z) / T^3)

and the fifth a close relative.

- On 138 planets measured less well, which no fit saw, its median error is 7.7 %,
  against 9.1 % for the line.
- In ten folds that keep the planets of a star together, the formulas found by
  the option have a median error of 6.7 % (root mean square 0.0521 in log10),
  those of 1.6.0 7.5 % (0.0572). The form is not settled: this one comes back as
  it is in one fold of ten.
- That hotter planets are larger, heavier ones less so, and those of metal-rich
  stars a little smaller is known (Thorngren et al. 2021, arXiv:2101.05285).
- **Checked since, with other measurements** (`planets/README.md`). S stands for the
  temperature of the star, which this table does not hold: at equal heat received,
  the planets of hotter stars are more swollen, as Jin et al. had published
  (arXiv:2501.06395). That the metals delay the swelling, as the formula says, is not
  shown. The formula predicts as well as the best published relation, and its form
  is not settled.

## What it costs

- **Longer formulas on scattered data**: a median of 22 nodes against 11 on the
  tables never opened. The shorter ones stay in `result.pareto`.
- The stage takes 4 to 5 s of a fit of 30 s at the median.
- Under 100 rows, scattered data gain nothing, and the call says so.
- One seed for the tables never opened, two for the others; the frozen test sets
  were not run.

## To measure again

    python benchmarks/results_shapes/real_tables.py run --a PYTHON_1.6.0 \
        --b PYTHON_BRANCH --sets R6,R7raw --seeds 2,3 --out project_tables.jsonl
    python benchmarks/results_shapes/real_tables.py run --a PYTHON_1.6.0 \
        --b PYTHON_BRANCH --sets new2 --seeds 0 --out new_tables.jsonl
    python benchmarks/results_shapes/real_tables.py summary project_tables.jsonl
    python benchmarks/results_shapes/planets.py [--folds] [--without]

The records are in `records/fifth/`.
