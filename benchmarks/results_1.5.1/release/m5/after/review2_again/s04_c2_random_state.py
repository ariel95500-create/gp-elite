"""M5, review 2, correction 2: the caller's random generators around a fit.

    python s04_c2_random_state.py PROBE

One probe per call (each in a fresh process), run with each engine by
s04_c2_random_state.sh. Fits: 2 or 3 generations on 60 rows.
"""
import inspect
import os
import random
import sys
import warnings

import numpy as np

Q = dict(generations=3, parallel=False, verbose=False)


def data(seed=0, n=60):
    X = np.random.RandomState(seed).uniform(1, 4, (n, 2))
    return X, X[:, 0] * X[:, 1]


def draws():
    """Four draws that read every part of both states, the gauss caches too."""
    return (random.random(), random.gauss(0, 1), float(np.random.rand()), float(np.random.normal()))


def caller_state(s):
    random.seed(s)
    np.random.seed(s)
    random.gauss(0, 1)              # leaves a gauss_next in random's state
    np.random.normal()              # leaves a cached gaussian in numpy's state


def check(label, action, s=123):
    caller_state(s)
    expected = draws()
    caller_state(s)
    try:
        info = action()
    except BaseException as e:      # noqa: B902 -- the probe wants KeyboardInterrupt too
        info = "raised %s: %s" % (type(e).__name__, str(e)[:60])
    got = draws()
    print("  %-58s restored: %-5s | %s" % (label, got == expected, info))


def main(probe):
    import gp_elite
    from gp_elite import symbolic_regression, stability_analysis, GPEliteRegressor
    from gp_elite import core
    print("engine %s | probe %s" % (gp_elite.__version__, probe))
    X, y = data()
    yn = y + np.random.RandomState(5).normal(0, 0.5, 60)

    if probe == "audit_C":
        # the audit's case C, word for word
        r = np.random.RandomState(0)
        X = r.uniform(1, 4, (60, 2)); y = X[:, 0] * X[:, 1]
        symbolic_regression(X, y + r.normal(0, 0.5, 60), **Q)
        random.seed(12345); np.random.seed(12345)
        symbolic_regression(X, y + r.normal(0, 0.5, 60), **Q)
        after = (random.random(), float(np.random.rand()))
        random.seed(12345); np.random.seed(12345)
        without = (random.random(), float(np.random.rand()))
        print("  after the fit: %r | without a fit: %r | equal: %s" % (after, without, after == without))

    elif probe == "restore":
        for seed in (None, 0, 7):
            check("symbolic_regression(seed=%r)" % (seed,),
                  lambda: symbolic_regression(X, yn, seed=seed, **Q).expression)
        check("symbolic_regression(seed=5, time_limit=-1) (raises)",
              lambda: symbolic_regression(X, y, seed=5, time_limit=-1, **Q))
        check("symbolic_regression(seed=5, restarts=2, time_limit=60)",
              lambda: symbolic_regression(X, yn, seed=5, restarts=2, time_limit=60, **Q).expression)
        real = core.evolve

        def boom(*a, **k):                  # the engine draws, then fails
            random.random(); np.random.rand()
            raise RuntimeError("inside the evolution")

        def interrupt(*a, **k):
            random.random(); np.random.rand()
            raise KeyboardInterrupt("inside the evolution")
        core.evolve = boom
        check("an exception inside the evolution", lambda: symbolic_regression(X, y, seed=3, **Q))
        core.evolve = interrupt
        check("KeyboardInterrupt inside the evolution", lambda: symbolic_regression(X, y, seed=3, **Q))
        core.evolve = real
        check("GPEliteRegressor(random_state=0).fit",
              lambda: GPEliteRegressor(generations=3, parallel=False, random_state=0).fit(X, yn).equation_)
        check("GPEliteRegressor(random_state=None).fit",
              lambda: GPEliteRegressor(generations=3, parallel=False, random_state=None).fit(X, yn).equation_)
        check("stability_analysis(n_bootstrap=2)",
              lambda: [f for f, _, _ in stability_analysis(X, yn, n_bootstrap=2, generations=2, parallel=False,
                                                           verbose=False)["forms"]])
        check("core.evolve called directly (not a fit of the API)",
              lambda: "%s" % type(core.make_cfg_nd).__name__ and _direct_evolve(core, X, y))

    elif probe == "parallel":
        check("symbolic_regression(seed=0, parallel=True)",
              lambda: symbolic_regression(X, yn, seed=0, generations=3, parallel=True, verbose=False).expression)
        check("symbolic_regression(seed=None, parallel=True)",
              lambda: symbolic_regression(X, yn, seed=None, generations=3, parallel=True, verbose=False).expression)

    elif probe == "caller_state_and_model":
        # with seed=None, does the model depend on the caller's state? (it must not)
        out = []
        for s in (1, 2):
            caller_state(s)
            out.append(symbolic_regression(X, yn, seed=None, **Q).expression)
        out.append(symbolic_regression(X, yn, seed=None, **Q).expression)       # right after another fit
        print("  seed=None after caller states 1, 2, then after a fit: %r | all equal: %s" % (out, len(set(out)) == 1))

    elif probe == "interleaved":
        # a script seeded once, which draws each data set from the global
        # generator and fits it: what data does it fit, and what model?
        np.random.seed(42)
        for k in range(3):
            Xk = np.random.uniform(1, 4, (60, 2))
            yk = Xk[:, 0] * Xk[:, 1] + np.random.normal(0, 0.3, 60)
            r = symbolic_regression(Xk, yk, seed=0, **Q)
            print("  problem %d: sum(X) %.12f | model %s | mse_validation %.6g" % (k + 1, Xk.sum(), r.expression,
                                                                                 r.mse_validation))

    elif probe == "unseeded":
        # a script that never seeds: its draws after a fit
        symbolic_regression(X, y, seed=0, **Q)
        print("  draws after a fit, the caller never seeded: %r" % (draws(),))

    elif probe == "warning_location":
        import gp_elite.api as API
        real = API._formula.raw_formula

        def inexact(node, scaler, X_raw, feature_names=None, predictions=None):
            rf = real(node, scaler, X_raw, feature_names, predictions)
            rf.exact, rf.rows_off, rf.max_error = False, 2, 0.5
            return rf
        API._formula.raw_formula = inexact
        for label, call in (("symbolic_regression from this script",
                             lambda: symbolic_regression(X, y, seed=0, **Q)),
                            ("GPEliteRegressor.fit from this script",
                             lambda: GPEliteRegressor(generations=3, parallel=False).fit(X, y))):
            with warnings.catch_warnings(record=True) as caught:
                warnings.simplefilter("always")
                call()
            for w in caught:
                if "departs from predict()" in str(w.message):
                    import linecache
                    print("  %-40s -> warning attributed to %s:%d  [%s]"
                          % (label, os.path.relpath(w.filename, os.path.dirname(os.path.dirname(gp_elite.__file__)))
                             if "gp_elite" in w.filename else os.path.basename(w.filename), w.lineno,
                             linecache.getline(w.filename, w.lineno).strip()))
        # a filter set by the caller for its own module
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            warnings.filterwarnings("ignore", category=RuntimeWarning, module="__main__")
            symbolic_regression(X, y, seed=0, **Q)
        print("  with filterwarnings('ignore', RuntimeWarning, module='__main__'): %d warning(s) still shown"
              % sum("departs from predict()" in str(w.message) for w in caught))
        API._formula.raw_formula = real

    elif probe == "introspection":
        f = symbolic_regression
        print("  inspect.signature: %s" % (str(inspect.signature(f))[:90] + "..."))
        print("  __name__ %r, __wrapped__: %s, __code__.co_name %r" % (f.__name__, hasattr(f, "__wrapped__"),
                                                                     f.__code__.co_name))
        print("  __kwdefaults__: %s" % (None if f.__kwdefaults__ is None else "%d keyword defaults" % len(f.__kwdefaults__)))
        spec = inspect.getfullargspec(f)
        print("  inspect.getfullargspec: args %s, varargs %s, varkw %s, kwonlyargs %d"
              % (spec.args, spec.varargs, spec.varkw, len(spec.kwonlyargs)))
        import pickle
        print("  pickled and loaded back, the same object: %s" % (pickle.loads(pickle.dumps(f)) is f))


def _direct_evolve(core, X, y):
    """A direct call of the engine (as the console makes): not covered."""
    import io, contextlib
    core._GENERIC_CSV_MODE = True
    core.CSV_FEATURE_NAMES = ["X0", "X1"]
    cfg = core.make_cfg_nd(n_features=2, x_min=-2.0, x_max=2.0, fast=False, ultrafast=True,
                           thorough=False, use_seeding=False, use_lib=True, use_cograph=True, use_seqmem=True)
    cfg.GENERATIONS = 2
    cfg.WRITE_LOG_CSV = False
    cfg.PARALLEL_ISLANDS = False
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            best, _, _ = core.evolve(lambda Xm: np.zeros(Xm.shape[0]), cfg, problem_key="GENERIC_CSV",
                                     X_override=X / X.max(axis=0), y_override=y)
        return core.to_string(best)
    finally:
        core._GENERIC_CSV_MODE = False


if __name__ == "__main__":
    main(sys.argv[1])
