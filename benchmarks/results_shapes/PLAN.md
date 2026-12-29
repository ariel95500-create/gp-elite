# Plan of the trial "shape seeds"

Written on 29 December 2026 at 01:13 UTC, before any measurement this plan
judges. Method as for the changes of the previous versions: one process per
fit, `PYTHONHASHSEED=0`, one BLAS thread, both engines side by side, criteria
written first, results published either way.

This is a trial on one seed. It can say that the stage deserves a campaign of
the project (five seeds, units, frozen test sets) or that it does not. It does
not adopt anything: that is the decision of the author.

## Where it comes from

On 28 and 29 December 2026, 1.6.0 was tried on ten laws drawn at random, whose
answers were sealed. It returned the law on one of them, and on one again
without any noise. The cause was read in `seeds.py`:
- the finder of the binomial forms tries inner monomials with the exponents
  −2, −1, 1 and 2 only (`_BINOM_EXPS`), and nine of the ten laws have a
  half-integer exponent somewhere;
- no finder knows 1 − exp(−u) nor log(1 + u), nor two shapes in a product.

With the half-integers added to `_BINOM_EXPS`, and nothing else, the law came
back on five of the ten (one seed). These ten laws served to find the cause and to
write the stage: they judge nothing here.

## The change

`shapes.py` fits y = a0 + Σ b·Π|x|^p·φ(c·Π|x|^a), with real exponents, from a
fixed number of starts; it then sets the exponents to natural values as long
as the price of a parameter (BIC) pays for it. `shape_seeds.py` writes the
best forms as trees and places at most six of them, under the threshold of the
noise-tolerant seeds (1.5 % of the variance).

What does not change:
- a fit where an exact seed (B1, E1) is placed: the stage does not run;
- a fit under `units=`, or of fewer than 30 rows: the stage is off;
- data that a smooth fit follows with more than 10 % of the variance left: the
  stage returns at once;
- the search, the final choice and the printed formula.

## A first version, tried on the laws of the author

A first version was final (sha256 of its `shapes.py`: `5dd26073…`) before the
six laws the author invented on 29 December were read. Four fits per version
and per law (two pools, two seeds, 30 s), the fit with the best hold-out kept:
1.6.0 returned the law on one of the five, the first version on two; neither
announced a law on the sixth, which is pure noise.

That version stopped its loops by the clock. The same call could then return
another model on another machine, or under another load, which the engine
guarantees not to do. The version of this plan counts its work instead, skips
the data too noisy for it, and is off under units. It was written after the
laws of the author were known: they are run again and reported, and decide
nothing.

## The benches

A is gp-elite 1.6.0 from PyPI, B the wheel of this branch, in two fresh
environments with the same packages. Seed 0, 30 s per fit, two cores.

- **LH20** (`hidden_laws.py`): twenty laws drawn from a fixed seed, 1 % noise,
  one column of four that plays no part. Not read before the engine is final.
  It is the generator of the ten laws above, which the author of the stage
  knew: LH20 measures new laws of a known family, not any law.
- **F41, F41N1, F41N10**: the decision bench without noise, with 1 % and 10 %
  (`phase1_bench.py run-paired --seeds 0`).
- **R6, R7raw**: its real data.
- **The six laws of the author**, reported only.

## Criteria

The stage deserves a full campaign when all of these hold:
1. **Gain.** On LH20, B returns the law in at least 5 more fits than A (of 20).
2. **No loss without noise.** F41: no fewer exact laws than A minus 1 (of 41).
3. **No loss under noise.** F41N1 and F41N10: each no fewer structures than A
   minus 1 (of 41).
4. **Real data.** The median test R² of the folds of R6 is not more than 0.005
   below A's, and R6 and R7raw have not more than 1 more collapse out of
   domain than A.
5. **Tests.** The test suite passes, with the tests of the stage.

Reported beside the criteria, deciding nothing: the seeds placed, the time of
the stage, the laws lost and gained one by one.

Not measured here: seeds 1 to 4, the units kinds, the frozen test sets, the
tables of a TP, the time of a fit under the defaults.
