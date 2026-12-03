"""M5, review 2, correction 3: the values of extrapolate_feature.

No fit runs: core.evolve is replaced by a stub that records the axis the
search would use (cfg.EXTRAPOLATION_FEATURE) and stops. For each value, the
engine either refuses it before the search (the exception) or hands the
search an axis. Then, with the real engine and restarts=2 (3 generations),
what a value the search is handed does: whether the fit completes.

    python s05_c3_extrapolate.py
"""
import warnings

import numpy as np


class _Stop(Exception):
    pass


def main():
    import gp_elite
    from gp_elite import symbolic_regression
    from gp_elite import core
    warnings.simplefilter("ignore")
    print("engine", gp_elite.__version__)
    X = np.random.RandomState(0).uniform(1, 4, (60, 2))
    y = X[:, 0] * X[:, 1]
    seen = {}
    real = core.evolve

    def stub(gen, cfg, *a, **k):
        seen["axis"] = getattr(cfg, "EXTRAPOLATION_FEATURE", None)
        seen["mode"] = getattr(cfg, "EXTRAPOLATION_MODE", None)
        raise _Stop()

    values = [0, 1, 2, -1, -2, 10, np.int64(1), np.int64(2), np.int32(-1), True, False, np.bool_(True),
              1.0, 1.9, -0.5, -0.99, 2.0, np.float64(0.7), float("nan"), "X1", "X[1]", "1", "b", "", None]
    print("2 columns named X0, X1 (the default); restarts=1; the axis the search is handed, or the refusal:")
    core.evolve = stub
    for v in values:
        seen.clear()
        try:
            symbolic_regression(X, y, seed=0, extrapolate_feature=v, generations=3, parallel=False)
            out = "ran without the search (?)"
        except _Stop:
            out = "search handed axis %r (extrapolation mode %s)" % (seen.get("axis"), seen.get("mode"))
        except Exception as e:
            out = "%s: %s" % (type(e).__name__, str(e)[:80])
        print("  extrapolate_feature=%-18r -> %s" % (v, out))
    core.evolve = real
    print("the same names given as feature_names=['a', 'b']:")
    core.evolve = stub
    for v in ("a", "b", "X1", 1, True):
        seen.clear()
        try:
            symbolic_regression(X, y, ["a", "b"], seed=0, extrapolate_feature=v, generations=3, parallel=False)
        except _Stop:
            print("  extrapolate_feature=%-18r -> search handed axis %r" % (v, seen.get("axis")))
        except Exception as e:
            print("  extrapolate_feature=%-18r -> %s: %s" % (v, type(e).__name__, str(e)[:80]))
    core.evolve = real
    print("with the real engine, restarts=2, generations=3 (the choice among restarts reads the axis):")
    for v in (1, -1, 2, True, -0.5):
        try:
            r = symbolic_regression(X, y, seed=0, extrapolate_feature=v, restarts=2, generations=3, parallel=False)
            print("  extrapolate_feature=%-18r -> ran: %s" % (v, r.expression))
        except Exception as e:
            print("  extrapolate_feature=%-18r -> %s: %s" % (v, type(e).__name__, str(e)[:80]))
    # the engine's global state after a refused value (left set, as before for a refused name)
    try:
        symbolic_regression(X, y, seed=0, extrapolate_feature=5, generations=3, parallel=False)
    except Exception:
        pass
    print("after a refused extrapolate_feature=5: core._GENERIC_CSV_MODE =", core._GENERIC_CSV_MODE,
          "| CSV_FEATURE_NAMES =", core.CSV_FEATURE_NAMES)


if __name__ == "__main__":
    main()
