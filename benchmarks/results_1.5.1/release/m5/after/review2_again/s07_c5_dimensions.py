"""M5, review 2, correction 5: the keys and values check_dimensions and
audit_pareto accept, with 1.5.0 and with 1.5.1.

The tree is X[0] / X[1] (2 features) and the target kg / (m/s): with X0 in
kg and X1 in m/s, a key that reaches the right feature makes the check pass
("True, consistent"); a key read as no feature leaves X0 dimensionless
("output is [s / m]"); two features swapped give "[m / kg s]". Then
audit_pareto on small fits (3 generations), and the units= argument of a
fit on the same keys, which the docstring of _feature_index says
check_dimensions now reads alike.

    python s07_c5_dimensions.py
"""
import types
import warnings

import numpy as np


def show(label, f):
    try:
        out = f()
    except Exception as e:
        out = "%s: %s" % (type(e).__name__, str(e)[:100])
    print("  %-46s -> %s" % (label, out))


def main():
    import gp_elite
    from gp_elite import check_dimensions, audit_pareto, symbolic_regression
    from gp_elite.core import Node
    from gp_elite.dim_search import normalize_units_arg
    warnings.simplefilter("ignore")
    print("engine", gp_elite.__version__)
    t = Node("/"); t.left = Node("X[0]"); t.right = Node("X[1]")
    KG, MS, TGT = {"kg": 1}, {"m": 1, "s": -1}, {"kg": 1, "m": -1, "s": 1}

    print("1. the key of X0 (X1 given as 1: m/s), no feature_names:")
    for k in (0, np.int64(0), "0", "X[0]", " X[0] ", "X[00]", "X0", "X00", "x0", True, False, -1, 2, 5, "X5",
              "X[5]", 0.0, "mass", "X²"):
        show("key %r" % (k,), lambda k=k: check_dimensions(t, {k: KG, 1: MS}, TGT))
    print("2. 1-based keys, the mistake that a key out of range lets through:")
    show("{'X1': kg, 'X2': m/s} (meant X0, X1)", lambda: check_dimensions(t, {"X1": KG, "X2": MS}, TGT))
    show("{1: kg, 2: m/s} (meant 0, 1)", lambda: check_dimensions(t, {1: KG, 2: MS}, TGT))
    show("same, feature_names=['mass', 'speed']",
         lambda: check_dimensions(t, {1: KG, 2: MS}, TGT, feature_names=["mass", "speed"]))
    print("3. with feature_names (1.5.1 only; 1.5.0 has no such argument):")
    for names, fd in ((["mass", "speed"], {"mass": KG, "speed": MS}),
                      (["X1", "X0"], {"X1": KG, "X0": MS}),
                      (["X1", "X0"], {"X[0]": KG, "X[1]": MS}),
                      (["1", "0"], {"1": KG, "0": MS}),
                      (["1", "0"], {1: KG, 0: MS}),
                      (["mass", "speed"], {"X0": KG, "X1": MS}),
                      (["mass", "speed"], {"Mass": KG, "speed": MS})):
        show("names %r, %r" % (names, list(fd)),
             lambda names=names, fd=fd: check_dimensions(t, fd, TGT, feature_names=names))
    print("4. the values (key 0), target as a dict:")
    for v in (KG, "kg", "N/(m/s^2)", None, [("kg", 1)], types.MappingProxyType(KG), 1, np.int64(1), 1.0,
              np.float64(1.0), True, "kg*()", "(*)^2"):
        show("value %r" % (v,), lambda v=v: check_dimensions(t, {0: v, 1: MS}, TGT))
    print("5. the target:")
    for tg in (TGT, "kg/(m/s)", "kg*s/m", types.MappingProxyType(TGT), "", None, {}):
        show("target %r" % (tg,), lambda tg=tg: check_dimensions(t, {0: KG, 1: MS}, tg))
    print("6. audit_pareto on fits of y = X0 / X1 (3 generations):")
    X = np.random.RandomState(0).uniform(1, 4, (60, 2))
    y = X[:, 0] / X[:, 1]
    r = symbolic_regression(X, y, ["mass", "speed"], seed=0, generations=3, parallel=False)
    print("  names ['mass', 'speed']: model %s, %d entries on the front" % (r.expression, len(r.pareto or [])))
    for fd in ({0: KG, 1: MS}, {"X[0]": KG, "X[1]": MS}, {"mass": KG, "speed": MS}, {"mass": "kg", "speed": "m/s"},
               {"X0": KG, "X1": MS}, {"mass": KG, "sped": MS}, {0: KG, 5: MS}, {0: KG}):
        def f(fd=fd, r=r):
            rows = audit_pareto(r, fd, TGT, verbose=False)
            return "%d/%d sound; keys of a row: %s" % (sum(x["ok"] for x in rows), len(rows), sorted(rows[0]))
        show("feature_dims %r" % (fd,), f)
    r2 = symbolic_regression(X, y, ["1", "0"], seed=0, generations=3, parallel=False)
    print("  names ['1', '0'] (as a DataFrame with integer column labels gives): model %s" % r2.expression)
    for fd in ({"1": KG, "0": MS}, {0: KG, 1: MS}, {"X[0]": KG, "X[1]": MS}):
        def f2(fd=fd, r=r2):
            rows = audit_pareto(r, fd, TGT, verbose=False)
            return "%d/%d sound" % (sum(x["ok"] for x in rows), len(rows))
        show("feature_dims %r" % (fd,), f2)
    print("7. units= of a fit (normalize_units_arg), 2 features named X0, X1, on the keys of X0:")
    for k in (0, np.int64(0), "0", " X[0] ", "X0", True, -1, 0.0):
        def g(k=k):
            fd, _ = normalize_units_arg({k: "kg", 1: "m/s"}, "kg*m/s", 2, ["X0", "X1"])
            return {kk: dict(v) for kk, v in fd.items()}
        show("units key %r" % (k,), g)


if __name__ == "__main__":
    main()
