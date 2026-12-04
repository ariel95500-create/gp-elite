# Version 1.6: the record of its changes

The plan is `PLAN.md`, written on 3 December 2026 before any change and
validated by the author the same day (gate 17, with (a) for `seed=None`).
On 4 December the author added the corrections C11 and C12 to it. This
file records what was done, step by step, what it measured, and where the
work left the plan. The release of 1.6 has its own plan, written before its
first measurement.

## The result

| change | what it does | decided by | result |
|---|---|---|---|
| V1 | the seed finders choose their columns past their limits | the campaign and its confirmation | adopted (six criteria of six) and kept |
| C6 | `max2` and `min2` take the dimension of their arguments | correction | models of the API unchanged |
| C8 | `evolve` keeps what the console gave it, once | correction | models of the API unchanged |
| C10 | the workers of the Syracuse mode count the usage of the features | correction | models of the API unchanged; its report decides nothing |
| C11 | mode 5 checks the famous values on the rows of its dataset | correction (added on 4 December) | models of the API unchanged |
| C12 | mode 5 loads the shared grammar of the folder without reading `nd_key` | correction (added on 4 December) | models of the API unchanged |

With twenty variables added to the 41 equations of F41, V1 finds 156 exact
laws of 205 where 1.5.1 finds 108; with five and ten, 320 of 410 where
1.5.1 finds 283. On four new draws of the added variables, 255 of 328
where 1.5.1 finds 199. No equation is lost, real data are unchanged, and
the start of a fit takes 1.3 to 1.5 times as long.

## Step 1: the benches (3 December, before any change)

- `var_bench.py`, a copy of the size bench of 1.5 with the options the plan
  asks for: the cell k20u (k20 under units), the draws 1 to 4 of the added
  variables, and the cells of TF78 with 10 and 20 added variables. Its
  checks (`check_var_bench.py`, `check_var_bench.txt`): draw 0 gives the
  123 tables of the size bench, identical, and its 615 jobs; k20u gives 958
  added columns the unit of the variable each copies; the draws 1 to 4 keep
  the law's columns and the target in all 328 tables and change the added
  columns; the 156 tables of TF78 have 1,000 finite training and test rows.
- The baseline of TF78 with added variables, with 1.5.1 from PyPI, seed 5,
  08:47 to 08:59 UTC (`baseline_tf78.sh`, `.log`, `.jsonl`,
  `baseline_tf78_counts.txt`): 42 exact laws of 78 with 10 added variables
  (8 near), 30 of 78 with 20 (13 near), no crash. Only these counts were
  read. The set is frozen: it decides nothing, and the release measures it
  again.

## Step 2: the corrections C6, C8 and C10 (3 December)

Their tests first (`tests/test_corrections_1_6.py`, e6f3ffd), run against
1.5.1 from PyPI (`corrections/new_tests_on_1.5.1.txt`): the 7 tests of the
corrections fail, each for the reason the audit of 1.5 gives, and the 3
tests named "unchanged" pass. Then one commit per correction (C6 7d60e77,
C8 7766b1a, C10 d6111bd) and the whole suite after each
(`corrections/suite_at.sh`, `corrections/suite_after_each_correction.txt`):
at d6111bd, 341 passed. One test beside the corrections failed after C6
and was adjusted (below, "Deviations").

A1 of 1.5 in full on d6111bd, 09:14 to 09:46 UTC (`corrections/run_a1.sh`,
`a1.log`, `a1_against_1.5.1.txt`, `a1_console_lines.txt`, `a1_runs/`): the
13 reference configurations, F41, U41 and F41N1 under the defaults (615
jobs), the TP diagnostic (400 jobs) and the example of the console return
the models of 1.5.1, all identical.

## Step 3: V1 (3 December)

**Its tests** first (`tests/test_v1_columns.py`, 2aa5c2b), against 1.5.1
from PyPI (`v1/new_tests_on_1.5.1.txt`): the 3 tests of V1 fail and the 4
named "unchanged" pass. Then the change, one commit (dec0ab5), and the
suite: 348 passed (`v1/mechanics/suite_at_v1.txt`).

**Its mechanics**, before any fit of the campaign (`v1/mechanics/`),
09:50 to 10:23 UTC:
1. A1 of 1.5 in full on dec0ab5: all identical to 1.5.1.
2. The screen, on the 123 tables of Dvar: a variable of the law falls out
   of the six columns ranked first in 5 tables (II.15.4 with 10 and 20
   added variables, II.2.42 with 5, 10 and 20), out of the eight in 4. The
   plan sends the cause to the author above 12.
3. No seed lost: every exact seed 1.5.1 places, the candidate places; the
   candidate places the law's seed in 17 tables where 1.5.1 places none
   (I.27.6, III.15.12, I.10.7, I.15.10, I.34.1, I.44.4, II.11.3, II.11.27,
   II.13.23, II.24.17).
4. Time, median by cell: the seed stages 0.219 -> 0.346 s (k5), 0.299 ->
   0.467 s (k10), 0.462 -> 0.684 s (k20); a whole fit of one generation
   0.561 -> 0.680 s, 0.612 -> 0.796 s, 0.755 -> 0.993 s.
5. The suite passes (348).

**Its campaign** (`v1/campaign.sh`, `v1/read_campaign.py`,
`v1/campaign/`), 1.5.1 from PyPI (A) beside the wheel of dec0ab5 (B, its 29
files equal to the commit), paired, 10:25 to 12:34 UTC: 820 fits each on
Dvar and k20u, then 130 each on Dreal, no crash. All six criteria hold
(`v1/campaign/reading.txt`):

| criterion | A | B | needed |
|---|---|---|---|
| 1. k20, exact laws of 205 | 108 | 156 | B at least A + 20 |
| 2. k5 + k10, of 410 | 283 (144 + 139) | 320 (160 + 160) | B at least A + 10, neither cell below A − 3 |
| 3. equations exact at 3 seeds or more in A that fall to 1 or none | | none | none |
| 4. k20u, of 205; models of B that fail `check_dimensions` | 110 | 158; 0 | B at least A − 3; none |
| 5. R6 folds, median test R²; R6 and R7raw, collapses out of domain of 65 | 0.8095; 10 | 0.8095; 10 | B at least A − 0.005; B at most A + 2 |
| 6. median time to the first generation, k5 / k10 / k20 | 0.284 / 0.361 / 0.568 s | 0.433 / 0.540 / 0.741 s | B at most twice A |

Beside, deciding nothing: the near laws fall (k20: 42 -> 9) as they become
exact; the returned formulas that take in an added variable fall at k20
(28 -> 19) and k20u (26 -> 18), and rise by one and two at k5 and k10
(12 -> 13, 14 -> 16); the median generations of the fits that
run to their budget hardly move (k20: 87 -> 86). Eleven equations gain,
most from 0 or 1 seed of 5 to 5 of 5: I.16.6, I.27.6, III.15.12, I.10.7,
I.15.10, I.34.1, I.44.4, II.11.3, II.11.27, II.13.23, II.24.17. On real
data, 128 of the 130 fits return the same test R² in A and B.

**Its confirmation**, the cells k10 and k20, seed 0, the draws 1 to 4, on
the same B (its files checked again), 12:47 to 13:23 UTC, 328 fits each,
no crash (`v1/campaign/reading_confirmation.txt`): 199 -> 255 exact laws
(at least +15 needed), k10 111 -> 129 and k20 88 -> 126. Each draw gains in
each cell (k10 29, 26, 28, 28 -> 33, 31, 33, 32; k20 21, 23, 23, 21 -> 32,
31, 32, 31). V1 is kept.

## The report of C10 (4 December, deciding nothing)

Mode 5 of the console with parallel islands, its default answers, seeds 0
to 4, before C10 (7766b1a) and after (d6111bd), the two differing only by
C10, 00:43 to 00:55 UTC (`c10/`): the median R² on the validation rows is
0.7275 before and 0.6967 after (after: 0.7181, 0.7711, 0.6954, 0.6967,
0.6952; before: 0.7293, 0.7124, 0.7208, 0.7326, 0.7275), and the formulas
take in more features after (median 6 -> 7), as the bias towards the
little-used features now acts in the workers. The seed 0 of after, run
twice, gives the same champion number for number, so the difference is
C10's. Every run ended on an error after its final result, which led to
C11 and C12.

## C11 and C12 (4 December)

Two faults of mode 5 of the console, found while running the report of
C10, both in 1.5.1 as published (`c10/console_bugs.sh`,
`c10/console_bugs.txt`): its verification on a few famous values built 4
features while the dataset has 10, so every run ended on an IndexError
after its result and never exported its grammar; and with a file
`grammar_shared_base.json` in the folder, which mode 4 writes, it stopped
before its search on a name only mode 4 sets. The author decided to
correct both in 1.6 (`PLAN.md`).

Their tests first (`tests/test_corrections_1_6_console.py`, 1ba9fdb),
against 1.5.1 from PyPI (`corrections/new_tests_c11_c12_on_1.5.1.txt`):
the 3 tests of the corrections fail, on the IndexError and on the
UnboundLocalError, and the one named "unchanged" passes. Then C11
(f41b474) and C12 (191d623), one commit each, and the suite after each: at
191d623, 353 passed. A1 of 1.5 in full on 191d623, 01:18 to 01:49 UTC
(`corrections/c11_c12/`): the 13 reference configurations, the 615 jobs of
F41, U41 and F41N1, the 400 of the TP diagnostic and the example of the
console return the models of 1.5.1, all identical.

## The CI

The CI runs the suite on every push of the branch. The pushes that held
the tests of a change before the change (e6f3ffd to 7766b1a, 4e6b503 to
9d6aa88) were red by the method, on the tests of the change (and, at
7d60e77, on the test adjusted in f42f4eb, deviation 1). From the first
push of the tests of V1 (4e6b503), one of them also
failed on most runners: it compared the outputs of the finders with
those of 1.5.1 bit for bit, and NumPy 2.5.5 (Python 3.12 and later), or the
kernels of another processor, change the last bits of these least-squares
fits, in 1.5.1 as in 1.6. At equal NumPy and processor, 1.5.1 and V1 are
equal bit for bit. The test now compares the forms, columns and exponents
exactly and the numbers to a relative 1e-6 (9a97f1c, `v1/golden_numpy/`:
the largest difference measured, 7e-9 over 18 settings here and 1.8e-9
over the 125 outputs of the CI that had failed). The CI has been green
from the next push on (runs 523 and after; `v1/golden_numpy/ci_runs.txt`
records them up to 524). The tests of C11 and C12 were pushed with their
corrections, so the CI ran only on the corrected code.

## Deviations from the plan

For the author, in the order they happened:
1. **A test adjusted after C6** (f42f4eb): `test_infer_all_and_crossover_match_0_8`
   draws an operator the rules of inference do not know, and drew `max2`;
   after C6 `max2` is known, so the test failed. It now draws `bar`, which
   no rule knows. Told to the author on 3 December.
2. **A1 once for the three corrections:** the plan says, for the
   corrections, that A1 "for each" returns the models of 1.5.1, its order
   says "then A1", and its estimate of cost counts A1 twice for them. A1
   ran once for the corrections, on d6111bd, which holds all three, and
   once more in the mechanics of V1.
3. **The bench copied:** the size bench of 1.5 was copied as
   `var_bench.py` for the new options, and the file of 1.5 left as its
   record.
4. **Readings run again:** the readings of the mechanics and of the
   campaign stopped at their first lines, run by the system's python3,
   which has no gp_elite for `feynman_bench` to import. They were run
   again, unchanged, with the Python of 1.5.1 from PyPI
   (`v1/mechanics/mechanics.log`, `v1/campaign/reading_note.txt`). No fit
   was run again.
5. **The campaign restarted:** it was first started as a task of the
   session, which such a task's time limit would have stopped; it was
   stopped after 13 jobs, their records removed, and started again
   detached at 10:25 UTC (`v1/campaign/restart_note.txt`). Told to the
   author on 3 December.
6. **A test of V1 corrected after the change** (9a97f1c), above, "The CI".
7. **C11 and C12 added** by the author's decision, on 4 December.

## What follows

The release of 1.6, as for 1.4: its plan written before its first
measurement, with 1.5.1 from PyPI as the reference, then M1 to M5 and gate
18, where the author decides the publication. M2 runs Dvar, k20u and TF78
with added variables beside the benches of the earlier releases; M3
measures again every public figure V1 can move, among them point 9 of
`LIMITATIONS.md`; the documents follow (the limits, the CHANGELOG, the
pages of what's new, of units for C6, of features for C8, of usage for
`seed=None`, in both languages), and the console's pages for C11 and C12.

## Files

- `PLAN.md`: the plan, gate 17, and the addition of C11 and C12.
- `var_bench.py`, `check_var_bench.py`, `check_var_bench.txt`,
  `count_cells.py`: the bench of the variables and its checks.
- `baseline_tf78.*`: the baseline of TF78 with added variables.
- `corrections/`: the tests of C6, C8, C10, C11 and C12 on 1.5.1, the suite
  after each correction, A1 of the first three, and `c11_c12/` for A1 of
  the last two.
- `v1/`: the tests of V1 on 1.5.1, its mechanics, its campaign and
  confirmation (`campaign/`), and `golden_numpy/` for its corrected test.
- `c10/`: the report of C10 and the faults of the console.
