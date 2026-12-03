# M5, review 2: the corrections of 1.5.1 themselves

| | |
|---|---|
| Commit reviewed | `00f6209`, branch `claude/peaceful-knuth-4q7m4p`. During the review the branch moved on (to `f983938` at the time of writing) through commits that add the reviews' files and some records under `benchmarks/`. `gp_elite/`, `tests/`, `CHANGELOG.md`, `benchmarks/results_1.5.1/PLAN.md`, `docs/`, `README.md` and `pyproject.toml` are identical to `00f6209` (s01, and `git diff --stat 00f6209 HEAD` on those paths). |
| Date | 30 November 2026 |
| Compared | gp-elite 1.5.0 from PyPI (`/venv15p`) against the wheel of the candidate (`/venv151r`, whose `gp_elite/` is that of `00f6209`). Every script ran from `/tmp/m5r2`, outside the repository, with `PYTHONHASHSEED=0` and one BLAS thread. I also ran the tests of 1.5.1 against 14 mutants of `gp_elite/` of `00f6209`. |
| Environments | `/venv15p` and `/venv151r` (Python 3.11.18). `/venv15s` served only as a plain Python for the comparison scripts, which import no engine. Nothing was installed into any environment: the PyPI wheel was downloaded into `/tmp/m5r2`. |
| Fits | About 165 small fits per full run of `run_all.sh` (2 or 3 generations on 20 to 60 rows, sequential except 4 with `parallel=True`). About 500 in all, counting the runs made while writing the scripts. In addition, `parse_unit_string` parsed 579,230 unit texts with each engine. |
| Independence | I read nothing under `release/m5/` except this folder. Early in the review, one `git status` printed the names (not the contents) of files in the first review's folder. None of them is used here. Of the commits added to the branch during the review (the first review's files, and records written after it), I read only their subjects and which paths they touch, to check that none of the reviewed files changed. |

Scripts and outputs are in `review2/`. `run_all.sh` reruns every script and rewrites every output, which takes a little over 2 minutes.

| script | what it does | output |
|---|---|---|
| `s01_identity.sh` | Compares the SHA-256 of the 1.5.0 wheel downloaded from PyPI with the recorded one. Compares the wheel's `gp_elite/` with `1771664`. Checks `/venv15p` against its RECORD and against `1771664`, and `/venv151r` and the working tree against `00f6209`. Lists what each correction commit touches. | `s01_identity.txt` |
| `s02_tests.sh` | Runs the 20 tests of `tests/test_corrections_1_5_1.py` on 1.5.0 and on the candidate, with the line of each failure. | `s02_tests.txt` |
| `s02_mutants.py` | Runs the same tests on 14 mutants, each a wrong or partial version of one correction. | `s02_mutants.txt` |
| `s03_c1_mse_train.py` | 12 fits per engine: constant targets, rescaled targets, no hold-out, under 30 rows, `robust`, `restarts`, non-constant models. Compares `mse_train` with an MSE computed independently on the training rows, then compares the two engines field by field. | `s03_c1_mse_train.txt` |
| `s04_c2_random_state.py`, `.sh` | Checks the caller's generators after a fit that returns, raises (`ValueError`, an exception inside the evolution, `KeyboardInterrupt`), goes through `GPEliteRegressor`, `stability_analysis` or `restarts`, or runs in parallel. Also checks the model against the caller's state, a script that draws its data after a fit, an unseeded script, where the inexact-formula warning points, and introspection. | `s04_c2_random_state.txt` |
| `s05_c3_extrapolate.py` | 25 values of `extrapolate_feature`, with the search replaced by a stub that records the axis it is given. Then `restarts=2` with the real engine. | `s05_c3_extrapolate.txt` |
| `s06_units_eval.py`, `s06_units_compare.py` | `parse_unit_string` on every string of 1 to 5 tokens over 14 tokens, plus 67 hand-written texts, with each engine. Sorts every text into a class and checks independently why each refusal happens. Also covers `units=` of a fit. | `s06_units.txt` |
| `s07_c5_dimensions.py` | Keys, values and targets given to `check_dimensions`; `audit_pareto` on 2 fits per engine; `units=` on the same keys. | `s07_c5_dimensions.txt` |
| `s08_c7_stability.py` | `stability_analysis` when every run, one run or no run fails, and when all complete. | `s08_c7_stability.txt` |
| `s09_c9_console.py` | Runs option 7 through the `gp-elite` entry point (`cli.main`), from a folder without `api.py`, on 20, 29, 30 and 60 rows. The real fit runs, made small. | `s09_c9_console.txt` |
| `s10_same_process.py`, `s10_compare.py` | 11 fits and one `stability_analysis` in a single process per engine, compared field by field. | `s10_same_process.txt` |
| `run_all.sh` | Runs all of the above. | the outputs above |

## What holds overall

At equal inputs, no correction changes a model that a fit returns, its formula, or any field except `mse_train` of a constant model: 12 fits per engine (s03), 11 fits and a stability analysis in one process (s10), and seeded, unseeded and parallel fits (s04) all match 1.5.0 apart from that field, and the `gp_elite/` of `1771664` is byte for byte the 1.5.0 on PyPI (s01). **Correction 1** holds and does nothing else: it tests for a constant exactly as the penalty does (same predictions, same rows, same 1e-6), so it removes exactly the 1,000 the search adds, and because the search rescales any target whose spread falls outside [1e-3, 1e3], the absolute threshold stays below a thousandth of the target's spread. **Correction 2** holds on return, on any exception including `KeyboardInterrupt`, and through the estimator, `stability_analysis`, `restarts`, `time_limit` and parallel fits (direct calls of the engine and the console are not covered, nor meant to be), but it does one thing more: the inexact-formula warning now points into `gp_elite/api.py` (finding 3); by design, a script that draws its data after a fit now gets other data (finding 5). **Correction 3** holds for integers, NumPy integers included, but truncates bools and floats instead of refusing them (finding 6). **Correction 4** holds: no well-formed text among 6,045 is read differently and every refusal is a number, an empty group or a stray `)`; but an operator right after `(` is still read as a unit, and the new group exponent accepts such texts too (finding 7). **Correction 5** reads `Xi`, names and unit texts as it says, but a key beyond the last column is still taken without a word (finding 2); it also refuses a few values 1.5.0 read correctly and reads digit keys as names first (findings 8, 9). **Correction 7** holds and does nothing else. **Correction 9** fixes the import, but the option it was meant to make run still fails after the fit on any table under 30 rows, the test's own table included (finding 1).

## Findings, by weight

### 1. Option 7 still fails, after the fit, on any table under 30 rows

- **Where:** `gp_elite/console.py:1119`, reached since the import at 1103 was fixed (correction 9, `3cae5f7`); `tests/test_corrections_1_5_1.py:137-155`.
- **Claim:** "imports the API of the package, so that it runs once GP_ELITE is installed" (PLAN.md 60-61). "Option 7 of the console (forecasting) runs once GP_ELITE is installed" (CHANGELOG.md 28).
- **What the code does:**
  - The API now imports from any folder and the fit runs.
  - On a table under 30 rows, the result comes from the small-table path, which has no hold-out, so `r7.r2_validation` is `None`.
  - Line 1119, `print(f"  R² (val)  : {r7.r2_validation:.4f} ...")`, then raises `TypeError: unsupported format string passed to NoneType.__format__`, right after the model is printed.
  - Through the `gp-elite` entry point the user sees "ERREUR FATALE — traceback complet", gets no projection, and the command exits with status 1.
  - The boundary is exact: 20 and 29 rows fail; 30 and 60 rows run to the end (s09).
  - The 20-row table of `test_9` is one of the failing cases. The test replaces `symbolic_regression` with a stub that raises at the call, so nothing after the call ever runs. A mutant that raises right after the fit passes the test (`c9_broken_after_the_fit`, s02_mutants).
  - In 1.5.0 the option stopped earlier with "[ERROR] api.py must be in the same folder", and the menu returned normally.
  - Forecasting a short series (twenty yearly values, say) is a natural use of this option.
- **Kind:** defect: the correction is incomplete, since the option runs only from 30 rows. Also a test gap.

### 2. A key beyond the last feature is still taken without a word

- **Where:** `gp_elite/dimensions.py:158-171` (`_feature_index`), its docstring at 200-201, and `audit_pareto` at 227-237 (correction 5, `cedd715`).
- **Claim:** "A key that names no feature raises `ValueError`, where today the feature is taken as dimensionless" (PLAN.md 53-55; CHANGELOG.md 24-25; docstring of `check_dimensions`).
- **What the code does:**
  - An index, `X[i]` or `Xi` is returned whatever its value. It is never checked against the number of features, even when that number is known: when `feature_names=` is given, and always in `audit_pareto`, which passes the result's names. Only a negative index is refused (160-161).
  - A key past the last column lands on a leaf that does not exist. The feature it was meant for stays dimensionless, silently. That is the symptom of audit point 5.
  - Keys `2`, `5`, `'X5'` and `'X[5]'` on two features all give `(False, 'output is [s / m] but target is [kg s / m]')` with no error (s07 §1).
  - 1-based keys `{'X1': kg, 'X2': m/s}`, meant for X0 and X1: 1.5.1 gives X1's unit to the second column and ignores `'X2'`. It then flags the correct law X0/X1 ("output is [1 / kg]") without an error. The integer keys `{1: kg, 2: m/s}` give the same result, with or without `feature_names=['mass', 'speed']` (s07 §2).
  - `audit_pareto(r, {0: kg, 5: m/s})` returns "0/1 sound" with no error (s07 §6).
- **Kind:** defect (incomplete).

### 3. The wrapper of correction 2 moves the inexact-formula warning into the package

- **Where:** `gp_elite/api.py:493-513`, the wrapper of correction 2 (`792e24e`), together with the warning at `api.py:1042-1051`.
- **Claim:** "The fit is the same, and so is its model" (commit). "The fit itself, and so its model, is unchanged" (docstring). No other change is mentioned.
- **What the code does:**
  - The wrapper adds a frame between the caller and the body of `symbolic_regression`.
  - The warning that the printed formula departs from `predict()` uses `stacklevel=2`. In 1.5.0 that named the caller's line. It now names the wrapper, `gp_elite/api.py:506 [return fit(*args, **kwargs)]`, for a direct call (1.5.0: the script's own line) and through `GPEliteRegressor.fit` (1.5.0: `sklearn_api.py:117`) (s04 `warning_location`).
  - A filter the caller sets on its own module no longer catches it. With `filterwarnings('ignore', RuntimeWarning, module='__main__')`, 1.5.0 shows 0 warnings and 1.5.1 shows 1.
  - Introspection changes too:
    - `symbolic_regression.__kwdefaults__` is `None` (19 defaults in 1.5.0);
    - `inspect.getfullargspec` reports `(*args, **kwargs)`;
    - `__code__.co_name` is `'wrapper'`.
  - `inspect.signature`, `help()` and pickling are unchanged (s04 `introspection`).
- **Kind:** regression, a side effect of correction 2 that none of its texts mentions.

### 4. The tests would pass several wrong or partial corrections

- **Where:** `tests/test_corrections_1_5_1.py` (`2ce686a`).
- **What holds:** all 20 tests fail on 1.5.0 from PyPI, each at the line and for the reason given in `c1_new_tests_on_1.5.0.txt` (s02_tests reproduces it), and all pass on the candidate.
- **What the tests miss:** 9 of the 14 mutants pass (s02_mutants).

| test | gap | mutants that pass |
|---|---|---|
| `test_1` (30-38) | The only strict check is a constant with zero error. The other check is a bound by the largest squared error. Its second target does yield a constant, `'0'`, whose `mse_train` is 0.94 (s03 case B), but only that bound is checked. | `mse_train` reported as 0 for every constant; computed on all rows, hold-out included |
| `test_4` (90-94) | The stray `)` that the commit says is refused is never tried. | refusal of a stray `)` removed |
| `test_5` (100-116) | Only one feature is named, and the audited product `X0*X1` under `kg*m/s` is symmetric in its two features. The refusal of a negative index is never tried, and neither is a key out of range (finding 2). | name-to-column mapping reversed; `Xi` read on its first digit only; negative index accepted |
| `test_7` (121-127) | The message printed when `verbose` ("also printed when verbose", plan) is never read. The first and last exceptions are identical in the test. | message removed; last exception kept instead of the first |
| `test_9` (137-155) | The stub stops at the call (finding 1). | option 7 raising right after the fit |

- **Mutants caught:** generators restored only on return; numpy restored only; upper bound only; no exponent on a group; `audit_pareto` without the names.
- **Kind:** test gap.

### 5. "None of which changes a model" is true of a fit, not of every script

- **Where:** CHANGELOG.md 5-7 and 12-14; PLAN.md 35-40.
- **Claim:** none of the corrections changes a model; with correction 2, "the models do not change".
- **What the code does:**
  - This is true at equal inputs (s03, s04, s10, and C2).
  - Correction 2, however, changes the inputs of a script that draws its data from the global generators after a fit. Seeded once with `np.random.seed(42)`, three data sets drawn and fitted in turn differ from the second one on. Problem 2:
    - `sum(X)`: 304.5635 with 1.5.0, 303.4643 with 1.5.1;
    - model: `0.0962904 + 0.98002 * X0 * X1` with 1.5.0, `0.0562691 + 0.988386 * X0 * X1` with 1.5.1 (s04 `interleaved`).
  - A script that never seeds no longer gets the same draws after a fit from one run to the next. They were identical across runs with 1.5.0 and differ with 1.5.1 (s04 `unseeded`).
  - This is the purpose of the correction. But a user who reruns such a script will see different models, while the headline says no model changes. One sentence in the CHANGELOG would cover it.
- **Kind:** wording.

### 6. `extrapolate_feature` truncates bools and floats instead of refusing them

- **Where:** `gp_elite/api.py:722-727` (correction 3, `0cad0c4`).
- **Claim:** "It must be the index of a column, from 0 to the number of columns minus one; otherwise `ValueError`" (PLAN.md 42-44; CHANGELOG.md 15).
- **What the code does:**
  - `int()` runs before the range check, so a bool or a float is truncated and accepted (s05):
    - `True` → column 1, `False` → 0, `np.True_` → 1;
    - `1.9` → 1; `-0.5`, `-0.99` and `np.float64(0.7)` → 0;
    - `2.0` is refused.
  - `extrapolate_feature=True` is an easy slip for `extrapolate=True`. With two or more columns it silently picks the second one. 1.5.0 did the same for these values.
  - The same function refuses bools and non-integers for `patience` (683-686).
  - Integers and NumPy integers are checked as claimed, before any search runs.
- **Also:** like an unknown name in 1.5.0, the refusal comes after the engine's mode is set (`core._GENERIC_CSV_MODE = True` at 664) and outside the `try/finally` that resets it. A refused call therefore leaves the mode set (s05, last line). The audit found this harmless, since the next fit resets it.
- **Kind:** defect (incomplete; low).

### 7. An operator right after `(` is still read as a unit, and the group exponent extends it

- **Where:** `gp_elite/dim_search.py:718-737` (`factor`) and 707-716 (`exponent`) (correction 4, `2c258f2`).
- **Claim:** a number where a unit is expected (except the 1 of `1/s`), an empty group and a stray `)` raise `ValueError`, where "they became dimensions of their own" (commit; PLAN.md 45-49).
- **What holds:** all three refusals (s06):
  - every one of the 13,268 texts that 1.5.0 parsed and 1.5.1 refuses has a number other than 1 where a unit is expected, an empty group, or a `)` after an operator or at the start;
  - 0 of the 6,045 texts that both parse get a different dimension;
  - all 49 texts newly parsed raise a group to a power.
- **What remains:**
  - An operator token right after `(` is still taken as a unit symbol: `'(*)'` → `{'*': 1}`, `'(/)'` → `{'/': 1}`, `'(^)'` → `{'^': 1}`, `'(*)*m'` → `{'*': 1, 'm': 1}`.
  - 81 texts of the corpus give a dimension named `*`, `/` or `^` with 1.5.1. 66 of them did so with 1.5.0 as well; 15 are new.
  - The 15 come from the group exponent: 1.5.1 accepts `'(*)^2'` → `{'*': 2}`, which 1.5.0 refused. The same happens through `check_dimensions` (s07 §4: value `'(*)^2'` → "output is [*^2 s / m]").
  - This is the same family as the `'()'` → `')'` of audit point 4, and concerns malformed texts only.
- **Kind:** defect (incomplete; low).

### 8. Some unit values that 1.5.0 read correctly are now refused

- **Where:** `gp_elite/dimensions.py:177-184` (`_as_dimension`) and 209-210 (correction 5).
- **Claim:** "its units may be a dictionary or a text" (PLAN.md 53). Nothing says that other values change.
- **What the code does:**
  - Anything that is not a `dict` is parsed as a text.
  - Refused now, read correctly by 1.5.0:
    - a list of pairs `[('kg', 1)]` for a feature;
    - a mapping that is not a `dict` (`types.MappingProxyType`), for a feature or for the target. The error is "unite invalide mappingproxy({...}) : caractere non autorise" (s07 §4-5).
  - Among values that 1.5.0 refused with a `TypeError`:
    - `1` and `np.int64(1)` are read as dimensionless, while `1.0` and `np.float64(1.0)` are refused;
    - `True` becomes a dimension named `'True'`.
- **Kind:** regression (minor: the documented form is a dict).

### 9. Digit keys are read as names first

- **Where:** `gp_elite/dimensions.py:166-171` (correction 5).
- **Claim:** "Keys given as indices or 'X[i]', as everywhere in the package and its benches, are read as before" (commit).
- **What the code does:**
  - 1.5.0 read a key written in digits (`'0'`, `'1'`) as a column index. 1.5.1 first reads it as a name, if it is one of the names.
  - A DataFrame with integer column labels gives names like `['1', '0']`. With such names out of their positional order, `audit_pareto` reverses its verdict on the same keys: `{'1': kg, '0': m/s}` on the model `1 / 0` is "0/1 sound" with 1.5.0 and "1/1 sound" with 1.5.1 (s07 §6).
  - The new reading matches `units=` (names before numbers) and is arguably the right one. But it is a change of reading that the commit does not list.
- **Kind:** does more than it says (low).

### 10. Messages

- **Where and what:**
  - `dimensions.py:160-161, 172-174`: when raised from `audit_pareto`, the message reads "check_dimensions: 'sped' names no feature; give its index, 'X[i]', 'Xi', or its name with feature_names=". `audit_pareto` has no `feature_names=`; it takes the result's names (s07 §6).
  - `dimensions.py:168-169`: `str.isdigit()` accepts superscript digits, so the key `'X²'` raises "invalid literal for int() with base 10: '²'" instead of the message above (s07 §1).
  - `stability.py:105-111`: with `n_bootstrap=0` no run fails, yet it prints "Stability: all runs failed. The first: None" and returns `error: None`. The docstring says `error` is present "only when every run failed" (s08).
  - `api.py:724-726`: the new message is in French. The other messages added by 1.5.1 are in English, though the module already mixes both languages.
- **Kind:** wording of messages.

### 11. Docstrings

- **Where and what:**
  - `dimensions.py:153-157`: `_feature_index` claims to read keys "as units= reads it". It does not quite:
    - it accepts NumPy integers, digit strings and padded keys, which `units=` refuses;
    - it refuses bools and negative integers, which `units=` reads as indices;
    - it does not require every feature, as `units=` does (s07 §7; §6: `{0: kg}` alone audits without a word).
  - `dimensions.py:188-201`: "A key that names no feature raises ValueError" is not true for a key out of range (finding 2). "The dimension by a dict or a unit text" leaves out None, `1` and a bool (finding 8).
  - `dimensions.py:219-224`: the docstring of `audit_pareto` is unchanged. It says nothing about the result's names, unit texts, or the `ValueError` it can now raise.
  - `api.py:602`: the docstring of `symbolic_regression` ("seed : graine de reproductibilité") says neither that `seed=None` gives the model of seed 0 (kept in 1.5.1, and stated in the usage page according to the plan) nor that the caller's generators are now left as they were found.
- **Kind:** wording of docstrings.

### 12. Two statements in the CHANGELOG and a commit

- **Where and what:**
  - **CHANGELOG.md 9-11, "it was 1,000 too large".** That is true only when the target is not rescaled. The search rescales a target whose spread (for a constant target, its largest |y|) lies outside [1e-3, 1e3]: it sees y/10^k, and `mse_train` was 1000·10^(2k) too large. That is 1e+17 for a constant 5e6 and 1e-15 for a constant 1e-9 (s03 cases C and D). The correction handles both (it gives 0.0).
  - **Commit `6a34791`, "a misspelled argument (operators='phsyical', or seed= passed in kwargs)".** `seed` is a named parameter of `stability_analysis`, so it can never reach `kwargs`. `**{'seed': 1}` simply runs (s08).
- **Kind:** wording.

## Checks that hold, for the record

- **Identity of 1.5.0 (s01):**
  - The wheel on PyPI has SHA-256 `56ae15b3…959b`, as recorded at publication, and its `gp_elite/` is that of `1771664` (29 files, identical).
  - `/venv15p` matches its RECORD (36 files, 0 differ), was installed from an index (no `direct_url.json`), and is identical to `1771664`.
  - `/venv151r` and the working tree are identical to `00f6209`.
  - Each correction commit touches only its own module.
- **Correction 1 (s03, s10):**
  - In all 12 cases, `mse_train` from 1.5.1 equals the MSE computed independently on the training rows. That includes no hold-out, under 30 rows, `robust`, `restarts=2`, and rescaled targets.
  - Every other field is identical to 1.5.0, and `mse_train` changes only for the constant models.
  - Nothing else in the package reads `mse_train`.
  - The extra evaluation of the model leaves later fits in the same process unchanged (s10).
- **Correction 2 (s04):**
  - The state is restored in every case listed above, including the gauss caches of both generators.
  - Models do not depend on the caller's state when `seed=None`, and are equal to 1.5.0 sequentially and in parallel.
- **Correction 3 (s05):** integers out of range are refused before the search, valid ones reach it unchanged, and names behave as before.
- **Correction 4 (s06):** besides the counts in finding 7, `units=` of a fit refuses `10*m`, `0` and `1.0`, where 1.5.0 made a dimension `'10'`, `'0'` or `'1.0'`. It accepts `(m/s)^2`, and reads `1`, None and dicts as before.
- **Correction 5 (s07):**
  - `X0`, names, padded `X[0]`, `X[00]` and unit texts for features and target work.
  - Bools, negatives, floats and unknown names are refused.
  - The rows of `audit_pareto` keep their keys (`expression`, `message`, `ok`, `size`).
- **Correction 7 (s08):**
  - When every run fails, the result carries `median_r2` NaN and `error` with the first exception, which is also printed when `verbose`.
  - A run that fails among others is skipped as before.
  - The keys of a successful result are unchanged.
- **Correction 9 (s09):** from a folder without `api.py`, option 7 reaches the package's API, and runs to the end from 30 rows up.
