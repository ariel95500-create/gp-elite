"""M5, review 2, correction 1: mse_train of a constant model.

For each case, one small fit (3 generations, sequential, seed 0 unless
said), then: the model, its size, mse_train and mse_validation as the result
reports them, and the mean squared error of the model on the training rows
computed here independently (on the rows the engine kept for training, in
its own units, times y_scale**2; on all the rows when there is no
hold-out). Run once per engine; s03_compare.py puts the two side by side.

    python s03_c1_mse_train.py OUT.json
"""
import json
import sys
import warnings

import numpy as np


def main(out):
    import gp_elite
    from gp_elite import symbolic_regression
    from gp_elite import core
    warnings.simplefilter("ignore")
    X = np.random.RandomState(0).uniform(1, 4, (60, 2))
    Xs = X[:20]
    cases = [
        ("A constant 3 (audit B)", X, np.full(60, 3.0), {}),
        ("B normal(0,1) (2nd y of test_1)", X, np.random.RandomState(1).normal(0, 1, 60), {}),
        ("C constant 5e6 (target scaled)", X, np.full(60, 5e6), {}),
        ("D constant 1e-9 (target scaled)", X, np.full(60, 1e-9), {}),
        ("E 3 + normal(0, 0.01)", X, 3 + np.random.RandomState(2).normal(0, 0.01, 60), {}),
        ("F constant 3, validation_split=0", X, np.full(60, 3.0), dict(validation_split=0.0)),
        ("G constant 3, 20 rows (small path)", Xs, np.full(20, 3.0), {}),
        ("H X0*X1 (non-constant)", X, X[:, 0] * X[:, 1], {}),
        ("I 2 + 1e-7*X0 (target scaled)", X, 2 + 1e-7 * X[:, 0], {}),
        ("J constant 3, robust=True", X, np.full(60, 3.0), dict(robust=True)),
        ("K constant 3, restarts=2", X, np.full(60, 3.0), dict(restarts=2)),
        ("L 3 + 1e-4*normal (std 1e-4)", X, 3 + 1e-4 * np.random.RandomState(3).normal(0, 1, 60), {}),
    ]
    rows = {"engine": gp_elite.__version__, "file": gp_elite.__file__, "cases": []}
    for name, Xc, yc, kw in cases:
        q = dict(generations=3, parallel=False, verbose=False, seed=0)
        q.update(kw)
        r = symbolic_regression(Xc, yc, **q)
        node_eval = r.eval_node if r.eval_node is not None else r.node
        vx, tx, ty = (getattr(core, n, None) for n in ("_VAL_XS", "_VAL_TRAIN_XS", "_VAL_TRAIN_YS"))
        if vx is not None and tx is not None and ty is not None and len(ty):
            p = np.asarray(core.evaluate_vector(node_eval, tx), dtype=float)
            indep = float(np.mean((p - np.asarray(ty)) ** 2)) * float(r.y_scale) ** 2
            rows_used = "train rows (%d)" % len(ty)
            std_p = float(np.std(p))
        else:
            p = np.asarray(r.predict(Xc), dtype=float)
            indep = float(np.mean((p - yc) ** 2))
            rows_used = "all rows (%d)" % len(yc)
            std_p = float(np.std(p)) / float(r.y_scale)
        rows["cases"].append(dict(case=name, expression=r.expression, size=int(r.size),
                                  mse_train=float(r.mse_train),
                                  mse_validation=None if r.mse_validation is None else float(r.mse_validation),
                                  independent_mse_train=indep, rows=rows_used,
                                  y_scale=float(r.y_scale), std_pred_search_units=std_p))
        c = rows["cases"][-1]
        print("%-36s %-28s size %2d  mse_train %-12.6g indep %-12.6g mse_val %-12s y_scale %g  std(pred) %.3g"
              % (name, r.expression[:28], r.size, c["mse_train"], indep,
                 "None" if c["mse_validation"] is None else "%.6g" % c["mse_validation"],
                 c["y_scale"], std_p))
    json.dump(rows, open(out, "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1])
