# Results of the third plan

Measured on 29 December 2026, 09:48 to 11:05 UTC, by the plan of `PLAN3.md`,
committed before (`e5c3c11`). Same machine and packages as before, seed 0 only.

**Four criteria hold and one misses by one fit.** The defect of the second
version is gone. On the ten equations with a sine or a cosine, under noise, the
gain is 4 structures of 40 where the plan asked for 5.

| criterion | 1.6.0 | third version | |
|---|---|---|---|
| 1. LH20c, the law, pool `full` (of 20) | 3 | 18 | at least 8 more: holds |
| 2. LT12b, the law, pool `trig` (of 12) | 2 | 11 | at least 5 more: holds |
| 3. ten equations, 1 %, draws 3 and 4 (of 20) | 11 | 14 | no fewer: holds |
| 3. ten equations, 10 %, draws 3 and 4 (of 20) | 4 | 5 | no fewer: holds |
| 3. the two together (of 40) | 15 | 19 | at least 5 more: **does not hold** |
| 3. ten equations, no noise (of 10) | 5 | 7 | no fewer: holds |
| 4. criteria of `PLAN2.md`, 13 fits replaced | | | hold (below) |
| 5. test suite | | 407 passed | holds |

At 10 % of noise, two of the formulas returned are the law: on III.17.37,
β·(1 + α·cos θ), the third version gives 1.014·β·α·cos(1.002·θ) + 0.985·β on
draw 3. The bench does not count them, because the engine has tied two of these
constants in its own units and the bench can no longer adjust them one by one.
The criterion was written with the count of the bench, and it stands.

## New laws

On LH20c the median error on new points goes from 3.9 % of the spread of the
target to 0.15 %, and from 6.0 % to 0.14 % up to 50 % beyond the range of the
data. On LT12b, from 19 % to 0.16 %, and from 65 % to 0.16 %.

The second version was run on LH20c too: 16 laws of 20. The defect cost less on
new laws than the development laws made one fear.

The generator of LH20c and LT12b only uses functions the stage knows. This is
the favourable case; for the other one, see LU12 in `RESULTS2.md`.

## The whole bench, with the final version

Fits whose seeds are the same as those of the second version are taken from its
records, the others were run again (`PLAN3.md`); the ten equations with a sine
or a cosine are on draws 3 and 4 of the noise, the others on draws 1 and 2.

| | 1.6.0 | third version | lost |
|---|---|---|---|
| F41, exact laws (of 41) | 34 | 37 | none |
| F41N1, structures (of 82) | 61 | 66 | I.26.2 once |
| F41N10, structures (of 82) | 39 | 42 | II.11.27 once |
| the two together (of 164) | 100 | 108 | |
| LH20b (of 20) | 5 | 17 | none |
| LT12 (of 12) | 0 | 11 | none |
| LU12, functions unknown to the stage (of 12) | 1 | 2 | none |
| R6, median test R² of the 30 folds | 0.808 | 0.808 | |
| R7raw, median test R² of the 35 folds | 0.867 | 0.867 | |
| R6 and R7raw, collapses out of domain (of 13) | 4 | 3 | |

`PLAN2.md` asked for at least 8 more structures under noise: 8 is what there is.

The two laws lost have the same cause. On II.11.27 at 10 %, the stage places a
polynomial that looks like the law and fits better than the seeds already there.
On I.26.2, asin(n·sin θ), it does not know the arcsine and places n·sin θ times
an exponential of n; the search keeps it, where 1.6.0 finds the arcsine.

Of the 24 laws of LT12 and LT12b, two are still missed. Both have an amplitude
that varies a lot, a power times an exponential. On one of them the first check
of the stage takes the oscillation for noise and gives up. The other was found
by the second version.

## Real data

One table changes: the friction in rough pipes (`nikuradse_1`, R7raw). The test
R² of its five folds goes from 0.983–0.993 to 0.998–0.999, with formulas of 49
to 56 nodes instead of 53 to 74. Out of domain it is 0.94; that of 1.6.0 moves
from one run to the next, −5.4 then −0.9, since the fit stops at its time limit.
These formulas predict better; they are not laws one can read.

## Time

The stage takes 4.5 s at the median on LH20c and 8.8 s at most, 1.1 s and 8.7 s
on LT12b, both fits running side by side.

## The six laws of the author (reported)

They served to correct the version: they show that the defect is corrected, not
what the version does on laws it does not know.

| law | 1.6.0 | third version |
|---|---|---|
| 1. 1.8·sin(1.4·x2)·exp(−0.12·x3) + 0.4·√x1 | no (262) | yes, with the pool `full` |
| 2. noise, no law | none claimed | none claimed |
| 3. 3.5·tanh(0.7·max(0, x1 − 2.2)) + 0.25·x4 | no (7.0) | no (2.3) |
| 4. 4.2·x2·x3/(x1 + 1) | yes | yes |
| 5. 2.4·log(x1 + 1) − 0.65·x3^1.15 + 1.5 | no (6.3) | no (0.4) |
| 6. 1.2·x1 + 0.9·x2·log(x4 + 1) | no (5.1) | yes, in the four fits |

In brackets, the error up to 50 % beyond the range, in per cent of the spread of
the target.

## Two omissions

The script of the campaign listed 12 of the 13 fits to run again. The last one,
III.19.51 at 10 % on draw 1, was run just after it: both versions return the law.
And the plan forgot that LT12, one of the criteria of `PLAN2.md`, has a sine: it
was run again with the final version after the campaign.

## Before it is adopted

This is one seed. The rules of the project ask for a campaign: seeds 0 to 4,
the units kinds, the frozen test sets, the tables of a TP, and the time of a fit
under the defaults. Points to look at first:
- a form of the stage can still take the place of a better answer under noise
  (I.26.2, II.11.27);
- the first check gives up on an oscillation whose amplitude varies a lot;
- the stage is off under `units=`.

## To run it again

```bash
TRIG=II.15.4,I.18.12,III.15.12,I.26.2,I.30.5,I.37.4,I.50.26,II.6.15b,III.9.52,III.17.37
H=benchmarks/results_shapes/hidden_laws.py
P="--python A/bin/python --python B/bin/python"
Q="--python A/bin/python --out a.jsonl --python B/bin/python --out b.jsonl --pairs 1 --seeds 0"
for s in LH20c LT12b LT12; do
  python $H run --set $s $P --out $s.a.jsonl --out $s.b.jsonl
  python $H summary --set $s $s.a.jsonl $s.b.jsonl
done
python benchmarks/phase1_bench.py run-paired $Q --kinds feyn --problems $TRIG
python benchmarks/phase1_bench.py run-paired $Q --kinds feyn_n1,feyn_n10 --problems $TRIG --noise-draws 3,4
# the 13 fits whose seeds changed
python $H run --set LH20b --only 14,17 $P --out LH20b.a.jsonl --out LH20b.b.jsonl
python $H run --set LU12 --only 0,2,3 $P --out LU12.a.jsonl --out LU12.b.jsonl
python benchmarks/phase1_bench.py run-paired $Q --kinds realraw --problems nikuradse_1
python benchmarks/phase1_bench.py run-paired $Q --kinds feyn_n10 --problems I.15.10,II.2.42,III.19.51 --noise-draws 1,2
```

A: `gp-elite==1.6.0` from PyPI; B: the wheel of commit `e5c3c11`. The records
are in `records/third/`.

In that commit the stage always runs. In the following ones it is an option of
the engine, `shape_seeds=True`, off by default: `hidden_laws.py` turns it on by
itself, `phase1_bench.py` does not.
