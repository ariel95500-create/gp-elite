# The radius of giant planets: the formula checked

On the radius of 511 giant planets, gp-elite with `shape_seeds=True` had returned
(`../RESULTS5.md`)

    R = 1.0126 + 0.605 * S / M^(1/3) * exp(-3.244 * sqrt(Z) / T^3)

M and R are the mass and the radius of the planet (Jupiter = 1), T its temperature
in thousands of kelvins, Z the metals of its star (10 to the power [Fe/H]), S the
mass of its star (Sun = 1). Does each piece hold? Measured on 30 December 2026,
with rules written before each test (`RULES.fr.md`, in French). All the figures
below are in `output.txt`.

## In short

- **The star counts, by its temperature rather than by its mass.** At equal heat
  received, the planets of hotter stars are more swollen, and S was standing for
  that. One Jupiter mass at 1750 K: R = 1.32 around a star of 5200 K, 1.46 around
  one of 6500 K. This is not new: Jin et al. published it in January 2025.
- **The metals: a known decrease, and a question left open.** The planets of
  metal-rich stars are smaller, by 0.06 dex per dex, as published. The formula says
  more, that metals *delay* the swelling. That can be neither shown nor excluded:
  it would take some 2,500 planets of this quality, four times what there is.
- **It predicts as well as the best published relation, and the temperature of the
  star improves both a little.** Constants fitted on the planets known at the end of
  2018, then 291 others: a median error of 5.6 %, against 6.2 % for Sestovic et al.
  2018; 5.5 % each with Thorngren et al. 2021, where theirs applies. There, the
  temperature of the star lowers the root mean square error of both by 4 %.
- **Its exact form is not settled.** Of 1,900 formulas of the same length, 8 do as
  well as one another; all have the temperature of the star, none is this one.

## The star: mass or temperature?

The swelling is multiplied by the mass of the star, or by its temperature, to a free
power. The model resists a star badly measured, and it counts that a search from the
ground misses shallow transits. The radius of the planet and the quantity of the star
come from two sources, so that they share no error, then the other way round. In
brackets, the 95 % interval; then the gain in 2 ln(likelihood), 3.84 being the usual
threshold.

| radius, star | mass, 635 planets | temperature, 635 | mass, 309 from space | temperature, 309 |
|---|---|---|---|---|
| Gaia, archive | 0.4 [0.1 ; 0.7], 9 | 1.8 [1.1 ; 2.9], 40 | 0.5 [-0.8 ; 1.1], 2 | 3.2 [2.2 ; 4.6], 36 |
| archive, Gaia | 0.7 [0.4 ; 1.1], 17 | 2.0 [1.5 ; 3.0], 57 | 0.5 [-0.5 ; 1.3], 2 | 3.4 [2.4 ; 5.8], 29 |
| Gaia, Gaia | 0.5 [0.1 ; 0.9], 7 | 1.7 [0.9 ; 2.7], 29 | 0.3 [-1.0 ; 0.9], 1 | 2.9 [1.9 ; 4.8], 27 |
| archive, archive | 0.9 [0.7 ; 1.2], 58 | 2.0 [1.5 ; 2.9], 56 | 0.9 [0.0 ; 1.6], 9 | 3.1 [1.9 ; 4.8], 27 |

By the rule written first, the mass of the star counts. With both in the model, only
the temperature stays: -0.1 [-0.5 ; 0.1] and -0.2 [-0.8 ; 0.2] for the mass, 2.0
[1.3 ; 3.1] and 2.3 [1.6 ; 3.8] for the temperature.

The checks of the temperature, written before they were run, all hold: the power
stays above zero, in both crossings.

| check | radius Gaia, star archive | radius archive, star Gaia |
|---|---|---|
| planets found from space | 3.2 [2.2 ; 4.6] | 3.4 [2.4 ; 5.8] |
| three other curves for the swelling | 2.0 to 2.3 | 2.0 to 2.4 |
| star's radii wrong with its temperature | 2.5 [1.8 ; 3.5] | 2.1 [1.6 ; 3.1] |
| with the period of the orbit | 1.8 [1.1 ; 3.0] | 2.2 [1.7 ; 3.4] |
| planets found by 2018 | 1.6 [0.6 ; 2.5] | 1.8 [1.1 ; 2.6] |
| planets found since 2019 | 2.0 [1.3 ; 3.8] | 2.2 [1.3 ; 4.0] |
| *not planned:* with the age of the star | 1.1 [0.4 ; 2.4] | 1.5 [0.6 ; 2.6] |

- **The age may hold a part of it.** Hot stars are young, and a planet shrinks as it
  ages. With the age the power falls and stays above zero, but the ages are the
  worst measured of all these quantities.
- **It changes the prediction little**: on the 295 planets found since 2019, a root
  mean square error of 0.0497 in log10 instead of 0.0509, or 0.0522 instead of
  0.0534, and the same median error, 6 %.
- The planned repeat, on 147 planets of 0.1 to 0.36 Jupiter masses, can tell
  nothing: a true power of 1.8 would come out there at 1.6 ± 2.6.
- *A lead, not planned:* the heat received in the light under 400 nm alone, in place
  of all the heat, does as well on the 635 planets with no constant more (gains of 47
  to 55), less well on those found from space.

## What the first tests had said, and why it was wrong

The first tests were least squares (`first_pass.py`). With the values of the archive
the power of the mass of the star was 0.84 [0.59 ; 1.10], with those of Gaia 0.33
[-0.22 ; 0.89]: the mass of the star seemed to have no part. **One star did most of
that**: OGLE-TR-56, to which Gaia gives a radius of 2.37 Suns, the archive 1.36.
Without it the power is 0.58 [0.24 ; 0.98]; without the 23 stars on which the two
sources disagree most, 0.75 [0.45 ; 1.14].

| planned test | what came out |
|---|---|
| A. a bias of the searches from the ground | from space 1.01 [0.48 ; 1.58], but no gain on new planets: not settled |
| B. errors shared by the radius and the mass | they make up 0.39 [-0.02 ; 1.11] by themselves |
| C. another quantity of the star | its temperature does as well as its mass |
| D. temperatures of the planets made again | 0.76 [0.53 ; 0.99] instead of 0.86 |
| E. planets found since 2019 | with S 5.6 %, without 5.5 %: no gain |
| F. neighbouring formulas | not settled; done again below |
| G. the delay by the metals | ahead by 1 point of BIC where 6 were asked: not shown |
| H. masses of Gaia | wrong, see above |

## The metals: a delay or a decrease?

Both free at once: `e`, the same decrease of every radius, and `d`, the delay, a
temperature of swelling multiplied by 10 to the power d [Fe/H].

| | delay d | decrease e |
|---|---|---|
| **the test, 635 planets** | 0.05 [-0.02 ; 0.13] | -0.03 [-0.07 ; 0.01] |
| two other curves for the swelling | 0.065 and 0.050 | -0.025 and -0.035 |
| metals of SWEET-Cat only, 278 planets | 0.00 [-0.08 ; 0.09] | -0.05 [-0.11 ; -0.01] |
| values of the archive only | 0.04 [-0.02 ; 0.12] | -0.04 [-0.08 ; 0.00] |
| planets found from space | 0.14 [0.005 ; 0.31] | 0.01 [-0.05 ; 0.08] |
| planets found from the ground | 0.02 [-0.05 ; 0.09] | -0.06 [-0.10 ; -0.02] |
| *not planned:* temperature of the star added | 0.03 [-0.05 ; 0.12] | -0.04 [-0.08 ; 0.00] |

- By the rule written first, **not settled**: the interval holds 0, and 0.09, the value
  of a delay that would act alone.
- One of the two is needed: the decrease alone brings a gain of 27.8, the delay alone
  27.1, the two 30.5. The data do not say which.
- A part of the delay came from the temperature of the star: with it in the model, d
  falls from 0.050 to 0.027.
- By simulation, a delay of 0.05 with a decrease would be seen 4 times in 10 with 635
  planets, 6 in 10 with 1,270, 9 in 10 with 2,540.
- The repeat on planets of 0.1 to 0.36 Jupiter masses has no weight: a delay of 0.09
  would come out at 0.05 ± 0.18.

## Against the published relations

Values of Gaia, without the stars badly measured; constants fitted on the 227 planets
known at the end of 2018, published relations as they are.

| | 291 planets kept apart | the 186 where Thorngren et al. applies |
|---|---|---|
| the formula, without the star | 5.6 %, 0.0481 | 5.5 %, 0.0461 |
| the same, with the star's temperature | 5.8 %, 0.0469 | 5.5 %, 0.0443 |
| Thorngren et al. 2021, eq. 4 | | 5.5 %, 0.0468 |
| the same form, constants fitted likewise | | 5.3 %, 0.0469 |
| the same form, with the star's temperature | | 4.9 %, 0.0449 |
| Sestovic et al. 2018 | 6.2 %, 0.0521 | 6.1 %, 0.0505 |
| Edmondson et al. 2023 | 8.4 %, 0.0604 | 8.0 %, 0.0534 |
| a straight line in T | 7.6 %, 0.0552 | 7.4 %, 0.0520 |

Median error, then root mean square error of log10 R. What the temperature of the star
brings is small and seen on both forms: the interval of the difference is [-0.0027 ;
-0.0008] for the formula, [-0.0039 ; -0.0001] for that of Thorngren et al. With it,
neither form is ahead of the other.

On all the well measured planets, H being the temperature of the star over 5772 K:

    R = 1.04 + 1.00 / M^(1/3) * exp(-5.15 * sqrt(Z) / T^3)
    R = 1.03 + 0.75 * H^1.2 / M^(1/3) * exp(-4.05 * sqrt(Z) / T^3)

## The form

Of 1,900 formulas with three constants (19 curves for the swelling, 4 powers of the
mass, 5 places for the metals, 5 for the star), 8 are within 6 points of BIC of the
best, `1 - exp(-T^5 / (c sqrt(Z)))` with `H / M^(1/3)`. The formula above, with S, is
22 points behind. What they agree on: the mass of the planet to the power -1/3 or
-1/2, the metals inside the curve, the temperature of the star. Without the star, the
best is 27 points behind; without the metals, 16.

## What gp-elite does with the temperature of the star

Three seeds, 60 s, `shape_seeds=True`. A fit stops with the clock, so the text of a
formula can change from one machine to another.

- Values of the archive. Given M, T, Z and S, it uses S three times of three; given H
  in its place, H three times; given both, both three times:
  `1.017 + 0.576 * S / M^(1/3) * exp(-3.263 * sqrt(Z) / (T^3 * H))`.
- Values of Gaia. Given both, it keeps H and drops S three times of three. Given one
  of them, it uses H twice of three, S once.

## Limits

- These are the public planets that Jin et al. used too: a check with other sources
  and other care, not an independent confirmation.
- They read it otherwise: the heat received and the mass of the planet would be the
  main causes, and the star's temperature might play a part. Both are in the model
  here, and the temperature of the star stays.
- The star's temperature came up while its mass was being tested. Its rule was
  written after a first look at the 635 planets, its checks before they were run.
- "Kept apart" holds for the constants, not for the choice of what to put in the
  formula.

## To measure again

    python benchmarks/results_shapes/planets/check.py
    python benchmarks/results_shapes/planets/check.py method
    python benchmarks/results_shapes/planets/check.py engine
    python benchmarks/results_shapes/planets/first_pass.py

numpy and scipy are enough; `engine` needs this branch installed. `method` tries the
model on simulated planets: it returns the true power within 0.01, and its interval
holds it 9 times in 10 or more.

`planets.csv` holds 803 planets as the catalogues give them: `set` is `fit` (the 511),
`other` (138 measured less well) or `saturn` (154 of 0.1 to 0.36 Jupiter masses).
`publications.csv` holds the published values of the planets measured more than once.

## Sources

- Data: NASA Exoplanet Archive, operated by Caltech under contract with NASA; ESA
  mission Gaia, fourth data release, processed by the Gaia DPAC; SWEET-Cat (Sousa et
  al. 2024, arXiv:2409.11965).
- Jin et al. 2025, arXiv:2501.06395. Thorngren et al. 2021, arXiv:2101.05285. Sestovic
  et al. 2018, arXiv:1804.03075. Edmondson et al. 2023, arXiv:2310.16733.
