# Version 1.5.1: the corrections of the audit that change no model

`PLAN.md`, validated by the author on 30 November 2026 (gate 15), before
any change to the code.

## The corrections

The tests first: `../../tests/test_corrections_1_5_1.py`, 20 tests, written
and committed (2ce686a) before any correction. On gp-elite 1.5.0 installed
from PyPI all 20 fail, each for the reason the audit gives
(`c1_new_tests_on_1.5.0.txt`). Then one commit per correction:

| # | correction | commit |
|---|---|---|
| 1 | `mse_train` of a constant model is its mean squared error | 1dc3886 |
| 2 | a fit leaves the caller's random generators as they were | 792e24e |
| 3 | an integer `extrapolate_feature` must be a column index | 0cad0c4 |
| 4 | units as text: a group takes an exponent, a number is refused | 2c258f2 |
| 5 | `check_dimensions` reads features by `Xi` or name, units as text | cedd715 |
| 7 | `stability_analysis` says why every run failed | 6a34791 |
| 9 | option 7 of the console imports the API of the package | 3cae5f7 |

Correction 4 was checked on 4,702 unit texts (`checks/units_*`): of the
4,108 that 1.5.0 parses, 4,078 parse the same with 1.5.1, and the 30 others
are malformed texts (an empty group, or an operator before `)`) that 1.5.0
turned into a dimension `)`.

## The criteria, on the commit of the last correction (3cae5f7)

`run_criteria.sh`, committed before it ran, one step after the other on 30
November 2026 from 09:13 to 10:24 UTC (`criteria.log`), the working tree in
`/venv15s` against 1.5.0 from PyPI in `/venv15p`:

| criterion | what was measured | record |
|---|---|---|
| C1, each correction tested | the 20 tests fail on 1.5.0 and pass on 1.5.1 | `c1_new_tests_on_1.5.0.txt`, `c3_pytest_*.txt` |
| C2, the same models | A1 of 1.5 in full, all identical: the 13 configurations, the 615 fits of F41, U41 and F41N1 with the defaults, the 400 of the TP diagnostic, the console; no model was a constant, so no `mse_train` differs | `c2_a1.txt`; raw run `a1_runs/a1_151` against `../results_1.5/split/a1/runs/a1_rel2` |
| C3, the tests | 299 passed under Python 3.9.25, 3.11.18 and 3.14.6 (the 279 of 1.5.0 and the 20 of the corrections) | `c3_pytest_*.txt` |
| C4, the speed | 205 fits of F41 per engine, interleaved, alone on the machine: 693.1 s for 1.5.0, 696.1 s for 1.5.1, a ratio of 1.0043, the same formula in all 205; the import 0.098 s and 0.099 s | `c4_a3.txt`, `c4_a3_timing.jsonl` |

The run of 1.5.0 that C2 compares with is that of the wheel of its second
candidate (`a1_rel2`), whose 29 files of `gp_elite/` are those published on
PyPI (`../results_1.5/release/publish/files.txt`).

## The release

`release/`: the candidate f3eb5d3, M1 (C2 and C4 on its wheel), M4, then
M5 and gate 16.
