# M5, second independent review: the corrections themselves (30 November 2026)

An agent that had seen neither the work nor the other review checked the
seven corrections of the first candidate, HEAD 00f6209, against 1.5.0 from
PyPI: does each do what it says, in every case and not only in the case its
test tries, and nothing else (`m5/review2_report.md`, its scripts and
outputs in `m5/review2/`, about 500 small fits in all, and 14 mutants of the
corrections). It disclosed that one `git status` printed the names of files
of the first review, and that it used none of them. It found that no
correction changes a model at equal inputs, that the `gp_elite/` of 1771664
is byte for byte the 1.5.0 published on PyPI, and that the 20 tests fail on
1.5.0 as recorded and pass on the candidate. It reported 12 findings. Each
was checked against the code or the script it names, and holds.

The code was corrected in a round of its own (`../PLAN.md`, "After M5"):
the tests first (5004732, `m5/after/new_tests_before_their_corrections.txt`),
then one commit per correction, the whole suite after each
(`m5/after/suite_after_each_m5_correction.txt`), then a second candidate
measured again (`README.md`, "The second candidate"). The scripts of the
review that probe the behaviour of the corrections (s03 to s10) were run
again, unchanged but for the engine, on the second candidate
(`m5/after/review2_again.sh`, `m5/after/review2_again/`): each correction
does what the table below says. On a first build of that candidate they
printed one message that read badly, which fddf51b rewords (finding 2).

| # | Finding | What was done |
|---|---|---|
| 1 | Option 7 of the console still fails, after the fit, on any table under 30 rows: `r2_validation` is None there and was formatted with `:.4f`; `test_9` stopped at the call, so it never saw it | 6429c80: option 7 prints n/a, as `SRResult` does. A new test runs option 7 to its end on 20 rows, the fit real and made small |
| 2 | A key past the last column is still taken without a word, even when the names are known, as in `audit_pareto` | 4606ce4: refused with `ValueError` when the number of features is known, given by `feature_names=` and always in `audit_pareto`; without the names that number is not known, which the docstring and the units pages say. Tests: 2, "2", "X2", "X[2]" and 5 on two features, and keys counted from 1 in `audit_pareto`. fddf51b: the message says how many features there are and the range of an index ("2 names no feature: there are 2 features, so an index goes from 0 to 1") |
| 3 | The wrapper of correction 2 moves the warning of an inexact formula into the package and hides the signature (`__kwdefaults__` None, `getfullargspec` reporting `(*args, **kwargs)`) | a0a7960: the state is saved at the top of `symbolic_regression` and put back in a `finally` around its whole body, which is the body of the first candidate statement for statement (`ast.dump`), only indented. New tests, passing on 1.5.0 and failing on the first candidate (`tests/test_corrections_1_5_1_unchanged.py`): the warning names the caller's file, through the estimator it names `sklearn_api.py`, and the signature is the function's own |
| 4 | The tests would pass several wrong or partial corrections: 9 of 14 mutants pass | 26 new tests in `tests/test_corrections_1_5_1.py` and 6 in `tests/test_corrections_1_5_1_unchanged.py`. The 14 mutants made again on the corrected code, with 7 more for the cases the round adds, are all caught by the tests of the same commit (`m5/after/mutants_again.*`) |
| 5 | "None of which changes a model" holds at equal inputs, not for a script that draws its data after a fit | The CHANGELOG and both usage pages say it: such a script gets other data than with 1.5.0, and so other models |
| 6 | `extrapolate_feature` truncates bools and floats instead of refusing them; the refusal leaves the generic mode of the engine set | d787b85: a bool, a NumPy bool or a float is refused, 1.0 included; integers and NumPy integers in range are taken as before. The mode set before the refusal is left as it is: 1.5.0 did the same for an unknown name, and the next fit sets it again, as the audit found |
| 7 | An operator right after `(` is still read as a unit (`(*)`), and the new exponent of a group makes `(*)^2` accepted, which 1.5.0 refused | 9e903ee: an operator where a unit is expected is refused, as a number is. The texts of `checks/units_text.py` read again: of 4,702, `(*)` alone changes, from a dimension to refused, and none refused becomes a dimension (`m5/after/units_round.*`); `(*)^2` is refused again |
| 8 | Units that are not a text, a mapping or pairs, read by 1.5.0, are refused | 4606ce4: a value that is not a text is taken as 1.5.0 took it, for a feature and for the target; None, 1 and True raise as in 1.5.0 when the feature is used |
| 9 | A key written in digits is read as a name before an index, unlike 1.5.0 | 4606ce4: digits are an index first, as in 1.5.0; a test with the names `['1', '0']` |
| 10 | Messages: the message of a key that names no feature names an argument `audit_pareto` does not take; `'X²'` fails in `int()`; with `n_bootstrap=0`, "all runs failed" and `error: None`; the new message of `extrapolate_feature` is in French | 4606ce4: the message lists the features when their names are known and names no argument; digits are ASCII digits only. fb82ec2: with no run asked, no error and no failure is said. The message of `extrapolate_feature` stays in French, as the message of an unknown name just above it in the same block |
| 11 | Docstrings: `_feature_index` does not read keys as `units=` does; `check_dimensions` claims more than the code; `audit_pareto` says nothing of names, texts or the error; `symbolic_regression` says neither what `seed=None` gives nor that the generators are left as found | 4606ce4: the docstrings of `_feature_index`, `check_dimensions` and `audit_pareto` say what they read and when they raise. a0a7960: the docstring of `symbolic_regression` says both |
| 12 | The CHANGELOG says `mse_train` was "1,000 too large", true only when the target is not rescaled; the message of 6a34791 says a misspelled `seed=` reaches the `kwargs` of `stability_analysis` | The CHANGELOG says 1,000 in the units of the search, 1,000 × 10^(2k) for a target the search divides by 10^k, and the condition, predictions that vary by less than 1e-6 on the training rows. The message of 6a34791 stays, since history is not rewritten: `seed` is a named parameter of `stability_analysis` and never reaches its `kwargs`, as the review found |
