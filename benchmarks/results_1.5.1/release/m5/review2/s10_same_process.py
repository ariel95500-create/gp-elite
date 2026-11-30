"""M5, review 2: several fits in ONE process, 1.5.0 against 1.5.1.

The criterion C2 of the plan compares fits run one per process. Two of the
corrections leave a trace that a later fit of the same process could meet:
correction 1 evaluates the returned model once more (the engine compiles a
tree after a few evaluations and keeps it), and correction 2 hands the
next fit the caller's generators instead of those the previous fit left.
This runs a sequence of small fits (3 generations, sequential) in one
process and writes every field of each result; s10_compare.py compares.

    python s10_same_process.py OUT.json
"""
import json
import sys
import warnings

import numpy as np


def fields(r):
    return dict(expression=r.expression, size=int(r.size), mse_train=float(r.mse_train),
                mse_validation=None if r.mse_validation is None else float(r.mse_validation),
                r2_validation=None if r.r2_validation is None else float(r.r2_validation),
                restarts_completed=int(r.restarts_completed),
                pareto=[(e.expression, int(e.size), float(e.mse_validation)) for e in (r.pareto or [])])


def main(out):
    import gp_elite
    from gp_elite import symbolic_regression, stability_analysis, GPEliteRegressor
    warnings.simplefilter("ignore")
    rs = np.random.RandomState(0)
    X = rs.uniform(1, 4, (60, 2))
    y = X[:, 0] * X[:, 1]
    yn = y + rs.normal(0, 0.3, 60)
    Q = dict(generations=3, parallel=False, verbose=False)
    seq = [
        ("1 X0*X1 seed 0", lambda: symbolic_regression(X, y, seed=0, **Q)),
        ("2 noisy seed None", lambda: symbolic_regression(X, yn, **Q)),
        ("3 constant 3 seed 0", lambda: symbolic_regression(X, np.full(60, 3.0), seed=0, **Q)),
        ("4 X0/X1 units kg, m/s", lambda: symbolic_regression(X, X[:, 0] / X[:, 1], ["m", "v"], seed=0,
                                                              units={"m": "kg", "v": "m/s"},
                                                              target_units="kg*s/m", **Q)),
        ("5 restarts 2, extrapolate_feature 1", lambda: symbolic_regression(X, yn, seed=0, restarts=2,
                                                                            extrapolate_feature=1, **Q)),
        ("6 robust", lambda: symbolic_regression(X, yn, seed=0, robust=True, **Q)),
        ("7 X0*X1 seed 0 again", lambda: symbolic_regression(X, y, seed=0, **Q)),
        ("8 constant 3 seed 0 again", lambda: symbolic_regression(X, np.full(60, 3.0), seed=0, **Q)),
        ("9 noisy seed None again", lambda: symbolic_regression(X, yn, **Q)),
        ("10 20 rows seed None", lambda: symbolic_regression(X[:20], yn[:20], **Q)),
        ("11 GPEliteRegressor", lambda: GPEliteRegressor(generations=3, parallel=False).fit(X, yn).model_),
    ]
    res = {"engine": gp_elite.__version__, "fits": []}
    for name, f in seq:
        r = f()
        res["fits"].append(dict(name=name, **fields(r)))
        print("%-38s %s" % (name, r.expression))
    st = stability_analysis(X, yn, n_bootstrap=2, generations=3, parallel=False, verbose=False)
    res["stability"] = dict(forms=[list(t) for t in st["forms"]], median_r2=st["median_r2"])
    print("%-38s %s" % ("12 stability_analysis", [f for f, _, _ in st["forms"]]))
    json.dump(res, open(out, "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1])
