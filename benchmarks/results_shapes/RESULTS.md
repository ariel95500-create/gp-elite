# Results of the trial "shape seeds"

Measured on 29 December 2026, 01:19 to 03:00 UTC, by the plan of `PLAN.md`,
written and committed before. Python 3.13.18, NumPy 2.6.0, two cores, one fit
of each version at a time. Seed 0 only.

**The five criteria hold.** The stage deserves a full campaign. It is not
adopted, and it has a weakness under noise to correct first (below).

| criterion | 1.6.0 | this branch | |
|---|---|---|---|
| 1. LH20, the law returned (of 20) | 3 | 15 | at least 5 more: holds |
| 2. F41, exact laws (of 41) | 34 | 35 | at most 1 fewer: holds |
| 3. F41N1, structures (of 41) | 30 | 29 | at most 1 fewer: holds, just |
| 3. F41N10, structures (of 41) | 20 | 19 | at most 1 fewer: holds, just |
| 4. R6, median test R² of the 30 folds | 0.808 | 0.808 | holds |
| 4. R6 and R7raw, collapses out of domain (of 13) | 4 | 3 | holds |
| 5. test suite | | 385 passed | holds |

## What it gains

- **LH20.** The median error on new points goes from 3.0 % of the spread of
  the target to 0.13 %. Of the five laws still missed, three multiply two
  shapes and two have a single 1 − exp(−u) or log(1 + u); the formulas
  returned are within 0.6 % of the law, less than the 1 % of noise.
- **F41 without noise.** I.11.19, a sum of three products, comes back exact.
- **F41N10.** I.40.1 comes back.

LH20 is the favourable case: every shape of its generator is in the library of
the stage. It shows that the cause read in `seeds.py` was the right one, not
what the stage does on any law.

## What it loses

Under noise a form of the stage can take the place of the law. Three laws are
lost, one is gained:

| | law | what the branch returns |
|---|---|---|
| 1 % | II.11.27, n·α·ε·E/(1 − n·α/3) | the same product with exp(0.42·n·α) |
| 10 % | I.18.12, r·F·sin θ | a parabola in θ |
| 10 % | III.15.12, 2U·(1 − cos(k·d)) | k²·d² times an exponential |

Two of the three have a sine or a cosine, which the stage does not know. On
III.15.12 the form fits the test rows better than the formula of 1.6.0 (1 − R²
of 2.5e-4 against 4.2e-4) and does worse out of the domain (0.056 against
0.0013).

## Real data

The formula is the same as that of 1.6.0 in 71 of the 78 fits: 28 of 30 and 5
of 6 on R6, 32 of 35 and 6 of 7 on R7raw.

## Time

On LH20 the stage takes 1.2 to 5.9 s, 1.6 s at the median. It also runs after
an exact power law, where it is of no use: on F41 without noise the median fit
goes from 0.3 s to 2.0 s.

## The six laws of the author (reported, decide nothing)

Two pools and two seeds, 30 s, the fit with the best hold-out kept. In
brackets, the error up to 50 % beyond the range of the table, in per cent of
the spread of the target (`author_laws/`).

| law | 1.6.0 | first version | this branch |
|---|---|---|---|
| 1. 1.8·sin(1.4·x2)·exp(−0.12·x3) + 0.4·√x1 | no (262) | no (105) | no (42) |
| 2. noise, no law | none claimed | none claimed | none claimed |
| 3. 3.5·tanh(0.7·max(0, x1 − 2.2)) + 0.25·x4 | no (7.0) | no (2.5) | no (2.3) |
| 4. 4.2·x2·x3/(x1 + 1) | yes | yes | yes |
| 5. 2.4·log(x1 + 1) − 0.65·x3^1.15 + 1.5 | no (6.3) | no (0.5) | no (0.4) |
| 6. 1.2·x1 + 0.9·x2·log(x4 + 1) | no (5.1) | yes | yes |

"None claimed": the R² on the hold-out is negative for every version.

## Before a full campaign

1. Under noise, place a form of the stage only when it fits better than the
   noise-tolerant seeds by more than the noise explains.
2. Do not run after an exact power law.
3. Give the stage the sine and the cosine.

Each is a change of the engine, to be measured again.

## To run it again

```bash
python benchmarks/results_shapes/hidden_laws.py run --python A/bin/python --python B/bin/python --out a.jsonl --out b.jsonl
python benchmarks/results_shapes/hidden_laws.py summary a.jsonl b.jsonl
python benchmarks/phase1_bench.py run-paired --python A/bin/python --out a.jsonl --python B/bin/python --out b.jsonl \
       --pairs 1 --kinds feyn,feyn_n1,feyn_n10,real,realraw --seeds 0
```

A: `gp-elite==1.6.0` from PyPI; B: the wheel of this branch. The records are in
`records/`.
