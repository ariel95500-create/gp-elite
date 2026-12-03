"""M5, review 2, correction 7: stability_analysis when its runs fail.

Small runs (2 generations, 40 rows, n_bootstrap 2 or 3, sequential).

    python s08_c7_stability.py
"""
import contextlib
import io
import warnings

import numpy as np


def run(label, f):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        try:
            res = f()
        except Exception as e:
            res = "raised %s: %s" % (type(e).__name__, e)
    printed = [l for l in buf.getvalue().splitlines() if l.strip()]
    if isinstance(res, dict):
        res = {k: (v if k != "forms" else len(v)) for k, v in res.items()}
    print("  %s\n     result: %s\n     printed: %s" % (label, res, printed[-1][:110] if printed else "(nothing)"))


def main():
    import gp_elite
    import gp_elite.stability as S
    from gp_elite import stability_analysis
    warnings.simplefilter("ignore")
    print("engine", gp_elite.__version__)
    X = np.random.RandomState(0).uniform(1, 4, (40, 2))
    y = X[:, 0] * X[:, 1]
    q = dict(generations=2, parallel=False)
    run("every run fails (operators='phsyical'), verbose=False",
        lambda: stability_analysis(X, y, n_bootstrap=2, operators="phsyical", verbose=False, **q))
    run("every run fails (operators='phsyical'), verbose=True",
        lambda: stability_analysis(X, y, n_bootstrap=2, operators="phsyical", verbose=True, **q))
    run("every run fails (a misspelled keyword, generation=2), verbose=True",
        lambda: stability_analysis(X, y, n_bootstrap=2, generation=2, parallel=False, verbose=True))
    run("n_bootstrap=0 (no run at all), verbose=True",
        lambda: stability_analysis(X, y, n_bootstrap=0, verbose=True, **q))
    run("seed given through **{'seed': 1} (the commit's 'seed= passed in kwargs')",
        lambda: stability_analysis(X, y, n_bootstrap=2, verbose=False, **dict(q, seed=1)))
    real = S.symbolic_regression
    calls = []

    def first_fails(*a, **k):
        calls.append(1)
        if len(calls) == 1:
            raise ValueError("the first run fails")
        return real(*a, **k)
    S.symbolic_regression = first_fails
    run("the first of 3 runs fails, the others complete, verbose=False",
        lambda: stability_analysis(X, y, n_bootstrap=3, verbose=False, **q))
    S.symbolic_regression = real
    run("every run completes, verbose=False (the keys of the result)",
        lambda: stability_analysis(X, y, n_bootstrap=2, verbose=False, **q))


if __name__ == "__main__":
    main()
