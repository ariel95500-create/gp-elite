# Results of the second plan

Measured on 29 December 2026, 04:47 to 07:32 UTC, by the plan of `PLAN2.md`,
committed before (`172e864`). Same machine and packages as for `RESULTS.md`,
seed 0 only.

**The criteria hold, and the plan had a gap.** The laws lost under noise are
back. But two laws of the author showed a defect that no bench of the plan
could see: when the pool has a sine and a cosine, the second version may look
for an oscillation that is not there, and leave out the ordinary shapes. The
third version (`PLAN3.md`) corrects it.

| criterion | 1.6.0 | second version | |
|---|---|---|---|
| 1. F41N1, draws 1 and 2, structures (of 82) | 61 | 67 | no fewer: holds |
| 1. F41N10, draws 1 and 2, structures (of 82) | 38 | 45 | no fewer: holds |
| 2. the two kinds together (of 164) | 99 | 112 | at least 8 more: holds |
| 3. F41, exact laws (of 41) | 34 | 37 | no fewer: holds |
| 4. LH20b, the law (of 20) | 4 | 17 | at least 5 more: holds |
| 4. LT12, the law, pool `trig` (of 12) | 1 | 10 | at least 3 more: holds |
| 5. R6, median test R² of the 30 folds | 0.808 | 0.808 | holds |
| 5. R6 and R7raw, collapses out of domain (of 13) | 4 | 3 | holds |
| 6. test suite | | 400 passed | holds |

## What it gains and loses, law by law

| | gained | lost |
|---|---|---|
| no noise | I.11.19, I.37.4, III.17.37 | none |
| 1 %, draw 1 | I.16.6, I.37.4, III.17.37 | none |
| 1 %, draw 2 | I.16.6, I.37.4, III.17.37 | none |
| 10 %, draw 1 | I.18.12, I.27.6, I.37.4, I.40.1, II.6.15b, III.15.12 | II.11.27 |
| 10 %, draw 2 | I.40.1, II.6.15b | none |

The version was developed against these 41 equations, on another draw of the
noise: these figures show that the gain does not come from one draw, not that
it would be the same on other equations. LH20b, LT12 and LU12 were new.

On II.11.27, 1.6.0 returns the law with a tanh too many, which the count of
structures forgives, and the second version a polynomial that looks like it.

## Functions the stage does not know (LU12, reported)

The law comes back in 2 fits of 12, against 1. The formulas are closer to it:
the median error on new points goes from 3.7 % of the spread of the target to
0.31 %, and from 15 % to 1.5 % up to 50 % beyond the range of the data. On the
two bumps and on |x − c| nothing is placed, and nothing changes.

## Real data

The formula is that of 1.6.0 in 71 of the 78 fits. Of the seven others, two
come from fits where the stage places nothing: they stop at their time limit
after another number of generations.

## Time

The stage takes 4.3 s at the median on LH20b and 8.9 s at most, 1.7 s and 8.1 s
on LT12. It no longer runs after an exact power law: without noise, the median
fit of F41 takes 0.4 s, as with 1.6.0.

## The six laws of the author (reported)

Same protocol as in `RESULTS.md`: two pools, two seeds, the fit with the best
hold-out kept. In brackets, the error up to 50 % beyond the range, in per cent
of the spread of the target.

| law | first plan | second version |
|---|---|---|
| 1. 1.8·sin(1.4·x2)·exp(−0.12·x3) + 0.4·√x1 | no (42) | no (62) |
| 2. noise, no law | none claimed | none claimed |
| 3. 3.5·tanh(0.7·max(0, x1 − 2.2)) + 0.25·x4 | no (2.3) | no (2.3) |
| 4. 4.2·x2·x3/(x1 + 1) | yes | yes |
| 5. 2.4·log(x1 + 1) − 0.65·x3^1.15 + 1.5 | no (0.4) | no (0.4) |
| 6. 1.2·x1 + 0.9·x2·log(x4 + 1) | yes | no (0.5) |

**Law 6 is lost, and that is the defect.** With the default pool it comes back
in both fits. With `full`, in neither: a scan sees a wave, the forms with an
oscillation are tried, a look-alike without any is found on the way, and the
stage that finds the law is skipped. On law 3 the same happens, and with `full`
the formula is worse than with the default pool.

To size it, the stage alone was run on the nineteen laws without oscillation
that served to develop it, three draws each at 1 % of noise: the law comes
first in 51 cases of 57 when the sine is not allowed, in 23 when it is.

## One interruption

The environment stops a program after two hours. The run was stopped at 06:47
UTC, after nine of the 78 fits on real data, and went on one minute later from
its records, as the bench allows.

## To run it again

```bash
for s in LH20b LT12 LU12; do
  python benchmarks/results_shapes/hidden_laws.py run --set $s --python A/bin/python --python B/bin/python --out $s.a.jsonl --out $s.b.jsonl
  python benchmarks/results_shapes/hidden_laws.py summary --set $s $s.a.jsonl $s.b.jsonl
done
python benchmarks/phase1_bench.py run-paired --python A/bin/python --out a.jsonl --python B/bin/python --out b.jsonl \
       --pairs 1 --kinds feyn,real,realraw --seeds 0
python benchmarks/phase1_bench.py run-paired --python A/bin/python --out a.jsonl --python B/bin/python --out b.jsonl \
       --pairs 1 --kinds feyn_n1,feyn_n10 --seeds 0 --noise-draws 1,2
```

A: `gp-elite==1.6.0` from PyPI; B: the wheel of commit `172e864`. The records
are in `records/second/`.
