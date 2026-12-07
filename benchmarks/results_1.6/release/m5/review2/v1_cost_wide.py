"""Review 2 of 1.6.0: what V1 costs past the tables of Dvar (at most 26
columns). Part 1 times seeds._screen_columns alone on tables of c columns of
one sign, 1,000 rows (y = x0 x1 / x2). Part 2 (argument "fit"): one fit of
the API with time_limit=10 on 1,000 rows and C columns of one sign, with V1
and with seeds._v1_first disabled (the finders of 1.5.1), wall time and
generations. One BLAS thread is not forced here: the threads are what the
installed NumPy uses by default.

    cd /tmp/review2 && /venv16r/bin/python -I v1_cost_wide.py screen
    cd /tmp/review2 && /venv16r/bin/python -I v1_cost_wide.py fit C {v1|no_v1}
"""
import json
import sys
import time

import numpy as np

import gp_elite.core as C
from gp_elite import seeds, symbolic_regression


def table(c, n=1000):
    X = np.random.RandomState(3).uniform(1.0, 5.0, (n, c))
    return X, X[:, 0] * X[:, 1] / X[:, 2]


if sys.argv[1] == "screen":
    for c in (25, 50, 100):
        X, y = table(c)
        t0 = time.time()
        r = seeds._screen_columns(X, y, list(range(c)))
        print(json.dumps(dict(columns=c, rows=1000, screen_s=round(time.time() - t0, 2),
                              first_three=r[:3])))
else:
    c, mode = int(sys.argv[2]), sys.argv[3]
    X, y = table(c)
    if mode == "no_v1":
        seeds._v1_first = lambda *a, **k: None
    gens = [0]
    first = [None]
    orig = C.evolve_island

    def counted(*a, **k):
        if first[0] is None:
            first[0] = time.time()
        gens[0] += 1
        return orig(*a, **k)

    C.evolve_island = counted
    t0 = time.time()
    r = symbolic_regression(X, y, time_limit=10, seed=0, parallel=False, verbose=False)
    print(json.dumps(dict(columns=c, mode=mode, wall_s=round(time.time() - t0, 1),
                          to_first_generation_s=None if first[0] is None else round(first[0] - t0, 1),
                          island_calls=gens[0],
                          binomial_s=C.TRACE.value.get("binomial_seed_s"),
                          elementary_s=C.TRACE.value.get("elementary_seed_s"),
                          tolerant_s=C.TRACE.value.get("tolerant_seed_s"),
                          time_limit_reached=bool(getattr(r, "time_limit_reached", False)),
                          expression=r.expression[:80])))
