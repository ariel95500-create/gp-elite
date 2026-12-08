"""The cell k20_10T added to var_bench.py for M3 (../../PLAN_RELEASE_1.6.md:
"a cell added to var_bench.py and first checked to leave its other jobs
unchanged"), checked before any fit of it.

    python check_cell_10T.py <commit of var_bench.py before the cell> <benchmarks folder>

For every job of the cells var_bench.py had (k5, k10, k20, k20u, tfk10,
tfk20), at draws 0 and 1, the jobs and their order, the data (every array,
to the bit, the names, the pool, the added columns, their order) and the
arguments the fit receives are compared between var_bench.py before the
cell and after it. The arguments are caught by a stand-in for
symbolic_regression that stops before any fit. Then the 205 jobs of k20_10T:
their data must be those of k20, and their arguments those of k20 but
time_limit and generations, ten times larger.
"""
import os
import subprocess
import sys
import types

import numpy as np

COMMIT, BENCH = sys.argv[1], os.path.abspath(sys.argv[2])
sys.path.insert(0, BENCH)
PATH = os.path.join(BENCH, "results_1.6", "var_bench.py")


def load(name, source):
    m = types.ModuleType(name)
    m.__file__ = PATH
    exec(compile(source, "%s (%s)" % (PATH, name), "exec"), m.__dict__)
    return m


old = load("var_bench_before", subprocess.run(
    ["git", "-C", "/home/user/gp-elite", "show", "%s:benchmarks/results_1.6/var_bench.py" % COMMIT],
    capture_output=True, text=True, check=True).stdout)
new = load("var_bench_after", open(PATH, encoding="utf-8").read())

import gp_elite  # noqa: E402
import gp_elite.core as C  # noqa: E402


class _Stop(Exception):
    pass


def arguments(mod, job):
    caught = {}

    def stand_in(X, y, **kw):
        caught.update(X=np.asarray(X), y=np.asarray(y), kw=kw)
        raise _Stop

    real, island = gp_elite.symbolic_regression, C.evolve_island
    gp_elite.symbolic_regression = stand_in
    try:
        mod.run_one(job)
    except _Stop:
        pass
    finally:
        gp_elite.symbolic_regression, C.evolve_island = real, island
    return caught


def same_data(a, b):
    if len(a) != len(b):
        return False
    for x, z in zip(a, b):
        if isinstance(x, np.ndarray) or isinstance(z, np.ndarray):
            if not (isinstance(x, np.ndarray) and isinstance(z, np.ndarray)
                    and x.dtype == z.dtype and x.shape == z.shape
                    and x.tobytes() == z.tobytes()):
                return False
        elif x != z:
            return False
    return True


def same_arguments(a, b, scale=None):
    if not (a["X"].tobytes() == b["X"].tobytes() and a["y"].tobytes() == b["y"].tobytes()):
        return False
    ka, kb = dict(a["kw"]), dict(b["kw"])
    if scale:
        for k in ("time_limit", "generations"):
            if kb[k] != ka[k] * scale:
                return False
            ka.pop(k), kb.pop(k)
    return ka == kb


cells = ["k5", "k10", "k20", "k20u", "tfk10", "tfk20"]
bad = 0
for draws in ((0,), (1,)):
    jo, jn = old.all_jobs(cells, draws=draws), new.all_jobs(cells, draws=draws)
    if jo != jn:
        bad += 1
        print("draws %s: the jobs differ" % (draws,))
    n_data = n_args = 0
    for j in jo:
        d = j.get("draw", 0)
        if not same_data(old.data(j["set"], j["eq"], j["cell"], d),
                         new.data(j["set"], j["eq"], j["cell"], d)):
            bad += 1
            print("data differ:", j)
        else:
            n_data += 1
        if not same_arguments(arguments(old, j), arguments(new, j)):
            bad += 1
            print("arguments differ:", j)
        else:
            n_args += 1
    print("draw %d: %d jobs of %s, the same jobs in the same order: %s; data the same "
          "for %d, arguments the same for %d" % (draws[0], len(jo), ",".join(cells), jo == jn,
                                                 n_data, n_args))

jt = new.all_jobs(["k20_10T"])
n = 0
for j in jt:
    k = dict(j, cell="k20")
    if (same_data(new.data(j["set"], j["eq"], "k20_10T"), new.data(k["set"], k["eq"], "k20"))
            and same_arguments(arguments(new, k), arguments(new, j), scale=10)):
        n += 1
    else:
        bad += 1
        print("k20_10T differs from k20 beyond its budget:", j)
a = arguments(new, jt[0])["kw"]
print("k20_10T: %d jobs; data those of k20 and arguments those of k20 but the budget "
      "for %d (time_limit %s s, generations %s)" % (len(jt), n, a["time_limit"], a["generations"]))
print("ALL UNCHANGED" if bad == 0 else "%d DIFFERENCES" % bad)
