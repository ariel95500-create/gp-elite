"""The checks of the bench options of 1.6 (PLAN.md, "Order", step 1), run
before any fit of the plan. Deciding nothing; writes check_var_bench.txt.

1. At draw 0, the cells k5, k10 and k20 of var_bench.py give the data of
   the size bench of 1.5 (../results_1.5/size/size_bench.py), array for
   array, for each of the 41 equations: the training and test rows, the
   targets, the names, the pool and the positions of the added columns;
   and its jobs of these cells are the size bench's (equation, seed, cell).
2. k20u has the data of k20; each column gets the unit of the variable it
   copies (the law's own unit for a column of the law).
3. A draw d >= 1 keeps the law's own columns (the same arrays, wherever the
   order puts them) and the targets, and changes the added columns.
4. TF78: for each of the 78 equations and the cells tfk10 and tfk20, 1,000
   training and 1,000 test rows, finite, with 10 and 20 added columns.
5. The numbers of jobs: the campaign (k5, k10, k20, k20u, seeds 0 to 4),
   the confirmation (k10, k20, draws 1 to 4, seed 0) and the baseline of
   TF78 (tfk10, tfk20, seed 5).

    python3 -I check_var_bench.py   (with numpy; imports no gp_elite)
"""
import importlib.util
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
BENCH = os.path.dirname(HERE)
sys.path.insert(0, BENCH)


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


V = load(os.path.join(HERE, "var_bench.py"), "var_bench")
S = load(os.path.join(BENCH, "results_1.5", "size", "size_bench.py"), "size_bench")
out = []
w = out.append


def same(a, b):
    a, b = np.asarray(a), np.asarray(b)
    return a.shape == b.shape and np.array_equal(a, b, equal_nan=True)


# 1
bad = []
for i in range(41):
    for c in ("k5", "k10", "k20"):
        a = V.data("F41", i, c, 0)
        b = S.data(i, c)
        if not (same(a[0], b[0]) and same(a[1], b[1]) and same(a[2], b[2])
                and same(a[3], b[3]) and a[4] == b[4] and a[5] == b[5]
                and a[6] == b[6]):
            bad.append((i, c))
w("1. draw 0 against the size bench: %d of the 123 tables of k5, k10 and k20 "
  "identical%s" % (123 - len(bad), "" if not bad else "; DIFFERENT: %s" % bad))
vj = {(j["eq"], j["seed"], j["cell"]) for j in V.all_jobs(["k5", "k10", "k20"])}
sj = {(j["eq"], j["seed"], j["cell"]) for j in S.all_jobs()
      if j["cell"] in ("k5", "k10", "k20")}
w("   jobs of these cells: %d in var_bench, %d in the size bench, the same: %s"
  % (len(vj), len(sj), vj == sj))

# 2
bad, nunits = [], 0
import feynman_bench as F
for i in range(41):
    a, u = V.data("F41", i, "k20", 0), V.data("F41", i, "k20u", 0)
    if not all(same(a[t], u[t]) for t in range(4)):
        bad.append((i, "data"))
    names, order, nv = u[4], u[7], u[8]
    units, target = V.units_for(F.PROBS[i][0], names, order, nv)
    import units_table as U
    b0, _ = U.units_of(F.PROBS[i][0], ["x%d" % j for j in range(nv)])
    for pos, src in enumerate(order):
        want = b0["x%d" % (src if src < nv else (src - nv) % nv)]
        if units[names[pos]] != want:
            bad.append((i, names[pos]))
        nunits += 1
w("2. k20u: the data of k20 in all 41 equations, and %d columns given a unit, "
  "each that of the variable it copies: %s" % (
      nunits, "yes" if not bad else "NO %s" % bad[:5]))

# 3
bad = []
for i in range(41):
    for c in ("k10", "k20"):
        a0 = V.data("F41", i, c, 0)
        for d in (1, 2, 3, 4):
            a = V.data("F41", i, c, d)
            o0, o = a0[7], a[7]
            nv = a[8]
            law0 = [a0[0][:, list(o0).index(j)] for j in range(nv)]
            law = [a[0][:, list(o).index(j)] for j in range(nv)]
            ok = (all(same(x, y) for x, y in zip(law0, law)) and same(a0[1], a[1])
                  and same(a0[3], a[3]))
            add0 = a0[0][:, a0[6]]
            add = a[0][:, a[6]]
            if not ok or same(np.sort(add0, axis=None), np.sort(add, axis=None)):
                bad.append((i, c, d))
w("3. draws 1 to 4 of k10 and k20: the law's columns and the targets kept, "
  "the added columns changed, in %d of 328 tables%s" % (
      328 - len(bad), "" if not bad else "; NOT: %s" % bad[:5]))

# 4
bad = []
for i in range(78):
    for c, k in (("tfk10", 10), ("tfk20", 20)):
        try:
            a = V.data("TF78", i, c, 0)
            if not (a[0].shape == (1000, a[8] + k) and a[2].shape == (1000, a[8] + k)
                    and np.isfinite(a[0]).all() and np.isfinite(a[1]).all()
                    and np.isfinite(a[2]).all() and np.isfinite(a[3]).all()
                    and len(a[6]) == k):
                bad.append((i, c))
        except Exception as e:
            bad.append((i, c, repr(e)[:80]))
w("4. TF78: %d of the 156 tables have 1,000 finite training and test rows "
  "and their added columns%s" % (156 - len(bad), "" if not bad else
                                 "; NOT: %s" % bad[:5]))

# 5
w("5. jobs: the campaign %d (k5, k10, k20, k20u, seeds 0 to 4), the "
  "confirmation %d (k10, k20, draws 1 to 4, seed 0), the baseline of TF78 %d "
  "(tfk10, tfk20, seed 5)" % (
      len(V.all_jobs(["k5", "k10", "k20", "k20u"])),
      len(V.all_jobs(["k10", "k20"], seeds=[0], draws=[1, 2, 3, 4])),
      len(V.all_jobs(["tfk10", "tfk20"]))))
open(os.path.join(HERE, "check_var_bench.txt"), "w").write("\n".join(out) + "\n")
print("\n".join(out))
