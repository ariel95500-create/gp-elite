"""Review 2 of 1.6.0: does V1 act on a table of at most six columns of one
sign? The finders count the columns of one sign on the rows they receive,
the training rows left by the API's hold-out (search._split_holdout:
VALIDATION_SPLIT 0.2, RandomState(HOLDOUT_SEED = 1234)), not on the table.

A table of 200 rows and 7 columns drawn in [1, 5], y = x0 / (1 + x1 x2 / x3),
a binomial law whose g has three columns. Column 6 plays no part; its sign
is flipped on one row, a hold-out row ("val") or a training row ("train"):
the table then has six columns of one sign either way.

"no_v1" replaces seeds._v1_first by a function returning None, which gives
the finders of 1.5.1 (every V1 branch is behind it), the rest of 1.6.0
unchanged. One fit per process, 3 generations, seed 0, no parallelism.

    cd /tmp/review2 && /venv16r/bin/python -I v1_holdout_rows.py {val|train} {v1|no_v1}
"""
import json
import sys

import numpy as np

import gp_elite
import gp_elite.core as C
from gp_elite import seeds, symbolic_regression

where, mode = sys.argv[1], sys.argv[2]
n = 200
X = np.random.RandomState(7).uniform(1.0, 5.0, (n, 7))
y = X[:, 0] / (1.0 + X[:, 1] * X[:, 2] / X[:, 3])
n_val = max(8, int(round(n * 0.2)))
perm = np.random.RandomState(1234).permutation(n)
val, tr = np.sort(perm[:n_val]), np.sort(perm[n_val:])
row = int(val[0]) if where == "val" else int(tr[0])
X[row, 6] = -X[row, 6]
one_sign = int(sum(bool(np.all(X[:, j] > 0) or np.all(X[:, j] < 0)) for j in range(7)))
one_sign_train = int(sum(bool(np.all(X[tr, j] > 0) or np.all(X[tr, j] < 0)) for j in range(7)))

calls = []
_orig = seeds._screen_columns


def spy(Xs, ys, cols):
    calls.append([list(np.shape(Xs)), list(cols)])
    return _orig(Xs, ys, cols)


seeds._screen_columns = spy
if mode == "no_v1":
    seeds._v1_first = lambda *a, **k: None

r = symbolic_regression(X, y, generations=3, seed=0, parallel=False, verbose=False)
print(json.dumps(dict(
    version=gp_elite.__version__, where=where, mode=mode, flipped_row=row,
    one_sign_columns_of_the_table=one_sign,
    one_sign_columns_of_the_training_rows=one_sign_train,
    screen_calls=len(calls), first_call=calls[0] if calls else None,
    binomial_seed=C.TRACE.value.get("binomial_seed"),
    expression=r.expression, formula_exact=r.formula_exact)))
