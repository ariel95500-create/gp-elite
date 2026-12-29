# Second plan of the trial "shape seeds"

Written on 29 December 2026 at 04:43 UTC, after the results of the first
version (`RESULTS.md`) and before any measurement this plan judges. Same
method: one process per fit, `PYTHONHASHSEED=0`, one BLAS thread, both engines
side by side, criteria written first, results published either way.

It is still a trial on one seed, and it still adopts nothing.

## Where it comes from

The first version held its criteria and lost three laws under noise: II.11.27
at 1 %, I.18.12 and III.15.12 at 10 %. The cause was read in the fits. In all
three, the law was already among the noise-tolerant seeds and fitted as well as
anything can. The stage added shorter forms that look like the law on the
range of the data, and the final choice prefers the shorter of two formulas
that fit as well: it had been given a wrong candidate.

## The change

1. **A margin on the seeds already there.** The constants of the power laws and
   of the noise-tolerant seeds are fitted by the engine, as those of the forms
   are. The forms are placed only when the best of them beats all these seeds
   by 10 units of BIC, constants and exponents priced; then only the forms
   within 6 units of the best.
2. **Not after an exact power law**, where the stage was of no use.
3. **Sine, cosine and 1 − cos**, only with a pool that has the sine and the
   cosine (`trig`, `full`), not with the default one. A scan finds the
   frequency of an oscillation; the other terms are then added one at a time,
   or the oscillation is fitted beside a smooth function of the columns, which
   closed forms then replace.
4. A shape is also tried against its look-alikes before the last choice, and
   the fits on log|y| accept more changes of sign than before.
5. The work of a call is bounded: at most 2,000 least squares, 3,500 when an
   oscillation shows, on at most 400 rows.

Unchanged: off under `units=`, below 30 rows and in extrapolation mode; nothing
on data that a smooth fit follows with more than 10 % of the variance left; the
search, the final choice and the printed formula.

## What served to write it, and judges nothing

- The ten laws of the first trial and nine others; eight laws with a sine or a
  cosine written for this version, one of which is the first law of the author.
- **The 41 equations of F41**, without noise and with the first draw of the
  noise, by fits of one generation: the version was developed against them. On
  that draw, one generation gives 34 structures of 41 at 1 % (28 for 1.6.0) and
  23 at 10 % (16). These figures are not results.
- LH20, whose laws are now known.

So the draws of the noise below are new, but not the equations: they show that
the gain does not come from one draw. Only the new laws show what the version
does on laws it was not written against.

## The benches

A is gp-elite 1.6.0 from PyPI, B the wheel of this branch, in two fresh
environments with the same packages. Seed 0, 30 s per fit, two cores.

- **LH20b** (`hidden_laws.py`): twenty new laws of the generator of LH20, of
  which the stage knows every function.
- **LT12**: twelve laws with a sine or a cosine, pool `trig`.
- **LU12**: twelve laws with a function the stage does not know (arctangent,
  bump, logistic step, a column as an exponent...). The case where a look-alike
  is all it can offer.
- **F41**, without noise.
- **F41N1 and F41N10, draws 1 and 2 of the noise** (`--noise-draws 1,2`): 82
  fits each.
- **R6, R7raw**: the real data.
- **The six laws of the author**, reported only.

None of the 44 new laws has been displayed: it has only been checked that their
values are finite and that they use two or three columns.

## Criteria

The correction holds, and the stage deserves a full campaign, when all of these
hold:
1. **No loss under noise.** F41N1 and F41N10, draws 1 and 2: each kind, no
   fewer structures than A (of 82).
2. **A gain under noise.** The two kinds together: at least 8 more structures
   than A (of 164).
3. **No loss without noise.** F41: no fewer exact laws than A (of 41).
4. **New laws.** LH20b: the law in at least 5 more fits than A (of 20). LT12:
   in at least 3 more (of 12).
5. **Real data.** The median test R² of the folds of R6 is not more than 0.005
   below A's, and R6 and R7raw have not more than 1 more collapse out of domain
   than A.
6. **Tests.** The test suite passes, with the tests of the stage.

Reported beside the criteria, deciding nothing: LU12, inside and beyond the
range of the data; the six laws of the author; every law lost, one by one; the
time of the stage.

Not measured here: seeds 1 to 4, the units kinds, the frozen test sets, the
tables of a TP, the time of a fit under the defaults.
