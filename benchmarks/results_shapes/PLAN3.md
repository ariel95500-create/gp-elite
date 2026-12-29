# Third plan of the trial "shape seeds"

Written on 29 December 2026 at 09:42 UTC, after the results of the second
version (`RESULTS2.md`) and before any measurement this plan judges. Same
method, same machine, seed 0, both engines side by side. It adopts nothing.

## Where it comes from

With a pool that has a sine and a cosine, the second version looked for an
oscillation as soon as a scan saw one, and then left out the stages that find
the ordinary shapes. A scan often sees one where there is none: over less than
a turn, a sine follows any smooth curve. Two laws of the author showed it.

## The change

1. **The ordinary shapes are always tried**, with a sine or without, and all the
   forms are compared at the end by the same score. An oscillation alone ends
   the search only when more than three quarters of a turn show.
2. **An oscillation is grown from the argument the scan found**, which stays as
   it is while the other terms are added, instead of being fitted alone first.
   Nothing is added once nothing is left to explain. Two slower routes, which
   this makes useless, are gone.
3. **With a sine and a cosine, a form pays for luck**: 8 units for each term
   beyond the first, 6 for an oscillation of which less than a third of a turn
   shows.
4. **A form the engine cannot write** (an exponent above 6 for instance) no
   longer takes the place of one it can. This is the only change for a pool
   without sine and cosine.

## What served to write it, and judges nothing

The development laws of the second version, the six laws of the author, and the
ten equations of F41 that have a sine or a cosine, without noise and on the
draws 0, 10, 11 and 12 of the noise. On the nineteen laws without oscillation,
the stage alone now puts the law first in 52 cases of 57 with the sine allowed
(23 with the second version), and in 31 of 32 on the eight laws that have one
(28).

## What need not be measured again

Of the 327 pairs of fits of the second campaign, 265 have a pool without sine
and cosine. Each was started again with both versions, and the seeds they place
were compared: they are the same to the last digit in 252, and the other 13 are
run again.

## The benches

A is gp-elite 1.6.0 from PyPI, B the wheel of this commit.

- **LH20c** (`hidden_laws.py`): twenty new laws of the generator of LH20, none
  with an oscillation, fitted with the pool `full`. The case the second plan
  missed. The second version runs on them too, reported only.
- **LT12b**: twelve new laws with a sine or a cosine, pool `trig`.
- **The ten equations of F41 with a sine or a cosine**: without noise, and with
  1 % and 10 % on two new draws of the noise (3 and 4).
- **The 13 fits** whose seeds changed.
- **The six laws of the author**, reported only.

None of the 32 new laws has been displayed.

## Criteria

The correction holds when all of these hold:
1. **The defect is gone.** LH20c: the law in at least 8 more fits than A (of
   20).
2. **The oscillations.** LT12b: the law in at least 5 more fits than A (of 12).
3. **The equations.** At 1 % and at 10 %: no fewer structures than A (of 20
   each), and at least 5 more for the two together (of 40). Without noise: no
   fewer exact laws than A (of 10).
4. **The rest does not move.** With the 13 fits in place of the old ones, the
   criteria of `PLAN2.md` still hold.
5. **Tests.** The test suite passes.

Not measured here, as before: seeds 1 to 4, the units kinds, the frozen test
sets, the tables of a TP, the time of a fit under the defaults.
