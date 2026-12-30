"""The radius of 511 giant planets (RESULTS5.md), from their mass M (in masses of
Jupiter), their equilibrium temperature T (in thousands of kelvins), the
metallicity Z of their star (10 to the power [Fe/H]) and its mass S (in masses of
the Sun).

    python benchmarks/results_shapes/planets.py [--columns M,T,Z,S] [--seed 0]
           [--time-limit 60] [--without] [--folds]

One fit on the 511 planets, or with --folds ten fits, each judged on the planets
it did not see. --without: without the option shape_seeds.

giant_planets.csv comes from the NASA Exoplanet Archive (28 December 2026):
planets of 115 to 4,132 masses of the Earth whose mass is measured within 25 %
and radius within 8 %; `fold`, 0 to 9, keeps the planets of a star together. The
138 rows of fold -1 are planets measured less well (mass within 50 %, radius
within 20 %): no fit sees them, and one check is made on them.
"""
import argparse
import csv
import os

import numpy as np

from gp_elite import symbolic_regression

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--columns", default="M,T,Z,S")
ap.add_argument("--seed", type=int, default=0)
ap.add_argument("--time-limit", type=float, default=60.0)
ap.add_argument("--without", action="store_true")
ap.add_argument("--folds", action="store_true")
a = ap.parse_args()

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "giant_planets.csv"), encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
num = lambda k: np.array([float(r[k]) for r in rows])
data = {"M": num("pl_bmasse") / 317.83, "T": num("pl_eqt") / 1000, "Z": 10 ** num("st_met"), "S": num("st_mass")}
names = a.columns.split(",")
X, R, fold = np.column_stack([data[k] for k in names]), num("pl_rade") / 11.209, num("fold").astype(int)


def fit(rows_):
    kw = {} if a.without else dict(shape_seeds=True)
    return symbolic_regression(X[rows_], R[rows_], feature_names=names, seed=a.seed, time_limit=a.time_limit,
                               parallel=False, verbose=False, **kw)


def error(p, y):
    return "median error %.1f %%, root mean square %.4f in log10" % (
        100 * np.median(np.abs(p / y - 1)), np.sqrt(np.mean(np.log10(np.maximum(p, 1e-3) / y) ** 2)))


if a.folds:
    p = np.empty(len(R))
    for k in range(10):
        r = fit((fold >= 0) & (fold != k))
        p[fold == k] = r.predict(X[fold == k])
        print("fold %d: R = %s" % (k, r.expression))
    print("511 planets, each predicted without its star:", error(p[fold >= 0], R[fold >= 0]))
else:
    r = fit(fold >= 0)
    print("R =", r.expression)
    print("on the 511 planets of the fit:", error(r.predict(X[fold >= 0]), R[fold >= 0]))
    print("on the 138 others:", error(r.predict(X[fold < 0]), R[fold < 0]))
