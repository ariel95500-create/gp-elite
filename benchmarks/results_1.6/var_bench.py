"""The bench of the variables of 1.6 (benchmarks/results_1.6/PLAN.md).

A copy of the size bench of 1.5 (../results_1.5/size/size_bench.py, left as
the record of that study) that keeps its cells of added variables and adds
what the plan asks of it:

  k5, k10, k20  the 41 equations of F41 without noise, 1,000 training rows,
                5, 10 and 20 added variables, seeds 0 to 4, 30 s: the data
                of the size bench, array for array, at draw 0
  k20u          the cell k20 under units: each added column takes the unit
                of the variable whose range it copies
  tfk10, tfk20  the 78 equations of the frozen test set TF78, 1,000
                training rows and 1,000 test rows drawn from their datasets,
                10 and 20 added variables drawn as for F41, seed 5 only
  k20_10T       the cell k20 at ten times the budget, time_limit 300 s and
                generations 10,000, as the size bench ran its cells at 10T
                (M3 of release/../PLAN_RELEASE_1.6.md); its data are those
                of k20
  draws         draw d >= 1 draws other added columns and another order of
                the columns, the law's own rows unchanged; draw 0, the
                default, is the size bench's

An added column j is drawn uniformly over the range of the equation's
variable j modulo its number of variables, and the columns are put in an
order drawn for the equation, the cell and the draw; they are named v0,
v1, ... Each fit runs as the size bench runs one: its own process,
PYTHONHASHSEED=0, one BLAS thread, parallel=False, one restart, the pool of
operators of its equation, time_limit 30 s and generations 1000; EXACT if
1 - R2 on the test rows is below 1e-9, NEAR below 1e-3, MISS otherwise.
Under units the record says whether the model passes check_dimensions.

Usage, from the root of a copy of the repository without the package:
  python benchmarks/results_1.6/var_bench.py run --python PY --out R.jsonl \\
         --cells k5,k10,k20,k20u [--seeds 0,1,2,3,4] [--draws 0] \\
         [--workers 4] [--max-seconds S]
  python benchmarks/results_1.6/var_bench.py run-paired --python A --out a.jsonl \\
         --python B --out b.jsonl --cells k5,k10,k20,k20u [--pairs 2]
  python benchmarks/results_1.6/var_bench.py data F41:0 k20 [--draw 1]
"""
import argparse
import io
import json
import os
import re
import subprocess
import sys
import time
from contextlib import redirect_stdout

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
BENCH = os.path.dirname(HERE)
sys.path.insert(0, BENCH)

TIME_LIMIT, GENERATIONS = 30.0, 1000
N_TEST = 1000
F41_SEEDS = [0, 1, 2, 3, 4]
TF_SEEDS = [5]
DRAW_STEP = 1000003                     # a draw d >= 1 moves the seeds by d steps

# name: (set, training rows, added variables, under units)
CELLS = {
    "k5": ("F41", 1000, 5, False),
    "k10": ("F41", 1000, 10, False),
    "k20": ("F41", 1000, 20, False),
    "k20u": ("F41", 1000, 20, True),
    "tfk10": ("TF78", 1000, 10, False),
    "tfk20": ("TF78", 1000, 20, False),
    "k20_10T": ("F41", 1000, 20, False),
}
# the budget factor of a cell, 1 unless given: time_limit and generations
# multiplied by it, as in the size bench (M3 of the release of 1.6)
BUDGET_FACTOR = {"k20_10T": 10}
# the codes of the data of the size bench, (training rows, added variables)
DATA_CODE = {(1000, 5): 4, (1000, 10): 5, (1000, 20): 6}


def problems(set_):
    if set_ == "F41":
        import feynman_bench as F
        return [p[0] for p in F.PROBS]
    import test_set as T
    return T.names("TF78")


def all_jobs(cells, seeds=None, draws=(0,)):
    """For each draw and set: a seed, then the problems, then the cells, as
    the size bench orders its jobs, so that the cells share the load. The
    seeds are those given, or 0 to 4 for F41 and 5 for TF78."""
    out = []
    for d in draws:
        for set_ in ("F41", "TF78"):
            cs = [c for c in cells if CELLS[c][0] == set_]
            if not cs:
                continue
            ss = seeds if seeds is not None else (
                F41_SEEDS if set_ == "F41" else TF_SEEDS)
            names = problems(set_)
            for s in ss:
                for i, name in enumerate(names):
                    for c in cs:
                        j = dict(set=set_, eq=i, problem=name, seed=s, cell=c)
                        if d:
                            j["draw"] = d
                        out.append(j)
    return out


def key(j):
    return (j["set"], j["eq"], j["seed"], j["cell"], j.get("draw", 0))


# ───────────────────────────────────────────────────────────── data ──

def _added(Xtr, Xte, n, k, bounds, nv, seed_add, seed_order):
    ra = np.random.RandomState(seed_add)
    add_tr = np.column_stack([ra.uniform(*bounds[j % nv], n) for j in range(k)])
    add_te = np.column_stack([ra.uniform(*bounds[j % nv], N_TEST)
                              for j in range(k)])
    order = np.random.RandomState(seed_order).permutation(nv + k)
    Xtr = np.column_stack([Xtr, add_tr])[:, order]
    Xte = np.column_stack([Xte, add_te])[:, order]
    added = [pos for pos, src in enumerate(order) if src >= nv]
    return Xtr, Xte, order, added


def data(set_, i, cell, draw=0):
    """(Xtr, ytr, Xte, yte, names, pool, added, order, nv). At draw 0 the
    data of F41 are those of size_bench.data, array for array."""
    _s, n, k, _u = CELLS[cell]
    code = DATA_CODE[(n, k)]
    shift = DRAW_STEP * draw
    if set_ == "F41":
        import feynman_bench as F
        import decision_bench as D
        _name, _formula, nv, sampler, f, pool = F.PROBS[i][:6]
        Xtr = sampler(np.random.RandomState(150000 + 10 * i + code), n)
        Xte = sampler(np.random.RandomState(160000 + 10 * i + code), N_TEST)
        with np.errstate(all="ignore"):
            ytr, yte = f(Xtr), f(Xte)
        bounds = D._feyn_bounds(i)
        Xtr, Xte, order, added = _added(
            Xtr, Xte, n, k, bounds, nv,
            170000 + 10 * i + code + shift, 180000 + 10 * i + code + shift)
    else:
        import test_set as T
        name = T.names("TF78")[i]
        X, y = T._xy(name)
        ok = np.flatnonzero(np.isfinite(y) & np.all(np.isfinite(X), axis=1))
        take = np.random.RandomState(250000 + 10 * i + code).choice(
            ok, n + N_TEST, replace=False)
        Xtr, ytr = X[take[:n]], y[take[:n]]
        Xte, yte = X[take[n:]], y[take[n:]]
        nv = X.shape[1]
        lo, hi = X[ok].min(axis=0), X[ok].max(axis=0)
        bounds = [(float(lo[j]), float(hi[j])) for j in range(nv)]
        pool = T.manifest()["datasets"][name]["pool"]
        Xtr, Xte, order, added = _added(
            Xtr, Xte, n, k, bounds, nv,
            270000 + 10 * i + code + shift, 280000 + 10 * i + code + shift)
    names = ["v%d" % c for c in range(Xtr.shape[1])]
    return Xtr, ytr, Xte, yte, names, pool, added, order, nv


def units_for(problem, names, order, nv):
    """units= and target_units= of a cell under units: a column of the law
    keeps its unit, an added column j takes that of the variable j modulo
    nv, whose range it copies."""
    import units_table as U
    base, target = U.units_of(problem, ["x%d" % j for j in range(nv)])
    own = [base["x%d" % j] for j in range(nv)]
    units = {}
    for pos, src in enumerate(order):
        units[names[pos]] = dict(own[src] if src < nv else own[(src - nv) % nv])
    return units, target


# ─────────────────────────────────────────────────────────── worker ──

def run_one(job):
    import warnings
    import gp_elite
    import gp_elite.core as C
    import decision_bench as D
    from gp_elite import symbolic_regression

    _s, _n, _k, under_units = CELLS[job["cell"]]
    Xtr, ytr, Xte, yte, names, pool, added, order, nv = data(
        job["set"], job["eq"], job["cell"], job.get("draw", 0))

    gens, first = [0], [None]
    orig = C.evolve_island

    def counted(*args, **kwargs):
        if first[0] is None:
            first[0] = time.time()
        g = args[3] if len(args) > 3 else kwargs.get("generation", 0)
        gens[0] = max(gens[0], int(g) + 1)
        return orig(*args, **kwargs)
    C.evolve_island = counted

    factor = BUDGET_FACTOR.get(job["cell"], 1)
    kw = dict(generations=GENERATIONS * factor, time_limit=TIME_LIMIT * factor,
              seed=job["seed"], parallel=False, verbose=False, operators=pool,
              feature_names=names)
    units = tunits = None
    if under_units:
        units, tunits = units_for(job["problem"], names, order, nv)
        kw.update(units=units, target_units=tunits)
    t0 = time.time()
    with redirect_stdout(io.StringIO()), warnings.catch_warnings():
        warnings.simplefilter("ignore")
        r = symbolic_regression(Xtr, ytr, **kw)
    dt = time.time() - t0
    C.evolve_island = orig

    e = D.one_minus_r2(yte, r.predict(Xte))
    uses_added = any(re.search(r"\b%s\b" % names[c], r.expression)
                     for c in added)
    trace = {k: v for k, v in C.TRACE.value.items()
             if isinstance(v, (int, float, str, bool)) or v is None}
    rec = dict(job)
    rec.update(n_train=int(len(ytr)), n_features=len(names), n_law=int(nv),
               time_limit=TIME_LIMIT * factor, time=round(dt, 2), generations=gens[0],
               to_first_gen=None if first[0] is None else round(first[0] - t0, 3),
               size=int(r.size), err=e, r2=1.0 - e,
               status="EXACT" if e < 1e-9 else "NEAR" if e < 1e-3 else "MISS",
               formula_exact=r.formula_exact,
               time_limit_reached=bool(getattr(r, "time_limit_reached", False)),
               uses_added=bool(uses_added), expr=r.expression[:160],
               elementary_seed=C.TRACE.value.get("elementary_seed"),
               tolerant_seed=C.TRACE.value.get("tolerant_seed"),
               trace=trace, engine_file=gp_elite.__file__,
               engine_version=getattr(gp_elite, "__version__", "?"),
               date=time.strftime("%Y-%m-%dT%H:%M:%S"),
               pythonhashseed=os.environ.get("PYTHONHASHSEED"),
               python=sys.version.split()[0], numpy=np.__version__)
    if factor != 1:
        rec["budget_factor"] = factor
    if under_units:                         # the guarantee of units=
        from gp_elite.dimensions import check_dimensions
        ok, msg = check_dimensions(r.node, {c: units[nm] for c, nm in
                                            enumerate(names)}, tunits)
        rec["units_ok"], rec["units_msg"] = bool(ok), msg[:120]
    return rec


# ─────────────────────────────────────────────────────────── driver ──

def _record(j, p, out):
    so, se = p.communicate()
    lines = [l for l in so.splitlines() if l.startswith("{")]
    if p.returncode == 0 and lines:
        rec = json.loads(lines[-1])
    else:                               # a crash is recorded, never hidden
        rec = dict(j, status="CRASH", err=1e30, r2=-1e30, error=(se or so)[-400:])
    with open(out, "a") as fh:
        fh.write(json.dumps(rec) + "\n")


def _done(out):
    d = set()
    if os.path.exists(out):
        with open(out) as fh:
            for line in fh:
                if line.strip():
                    d.add(key(json.loads(line)))
    return d


def drive_paired(pythons, outs, pairs, cells, seeds, draws, max_seconds=None):
    """Runs every job with each engine (one interpreter and one output file
    each), the engines of one job started at the same time, so that they run
    under the same load; `pairs` jobs at a time, as phase1_bench.py run-paired
    does. Resumes like drive()."""
    done = [_done(out) for out in outs]
    todo = [j for j in all_jobs(cells, seeds, draws)
            if any(key(j) not in d for d in done)]
    print("%d jobs to run with %d engines" % (len(todo), len(pythons)), flush=True)
    env = dict(os.environ, PYTHONHASHSEED="0", OMP_NUM_THREADS="1",
               OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
    env.pop("PYTHONPATH", None)
    running, t_start, n_done = [], time.time(), 0
    while todo or running:
        if max_seconds is not None and time.time() - t_start > max_seconds and todo:
            print("time slice over: %d jobs left for the next call" % len(todo),
                  flush=True)
            todo = []
        while todo and len(running) < pairs:
            j = todo.pop(0)
            procs = []
            for i, python in enumerate(pythons):
                if key(j) in done[i]:
                    continue
                procs.append((i, subprocess.Popen(
                    [python, os.path.abspath(__file__), "one", json.dumps(j)],
                    stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                    env=env, cwd=os.path.dirname(BENCH))))
            running.append((j, procs))
        time.sleep(0.2)
        still = []
        for j, procs in running:
            left = []
            for i, p in procs:
                if p.poll() is None:
                    left.append((i, p))
                else:
                    _record(j, p, outs[i])
            if left:
                still.append((j, left))
            else:
                n_done += 1
                if n_done % 25 == 0:
                    print("%d jobs done, %.0f s elapsed, %d left" % (
                        n_done, time.time() - t_start, len(todo) + len(still)),
                        flush=True)
        running = still


def drive(python, out, workers, cells, seeds, draws, max_seconds=None):
    """Runs the jobs not yet in `out`, in the order of all_jobs. With
    max_seconds, stops launching fits after that time and returns once the
    running ones are recorded (the next call resumes)."""
    done = set()
    if os.path.exists(out):
        with open(out) as fh:
            for line in fh:
                if line.strip():
                    done.add(key(json.loads(line)))
    todo = [j for j in all_jobs(cells, seeds, draws) if key(j) not in done]
    print("%d jobs to run, %d already done" % (len(todo), len(done)), flush=True)
    env = dict(os.environ, PYTHONHASHSEED="0", OMP_NUM_THREADS="1",
               OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
    env.pop("PYTHONPATH", None)
    running, t_start, n_done = [], time.time(), 0
    while todo or running:
        if max_seconds is not None and time.time() - t_start > max_seconds and todo:
            print("time slice over: %d jobs left for the next call" % len(todo),
                  flush=True)
            todo = []
        while todo and len(running) < workers:
            j = todo.pop(0)
            p = subprocess.Popen(
                [python, os.path.abspath(__file__), "one", json.dumps(j)],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                env=env, cwd=os.path.dirname(BENCH))
            running.append((j, p))
        time.sleep(0.2)
        still = []
        for j, p in running:
            if p.poll() is None:
                still.append((j, p))
                continue
            _record(j, p, out)
            n_done += 1
            if n_done % 25 == 0:
                print("%d done, %.0f s elapsed, %d left" % (
                    n_done, time.time() - t_start, len(todo) + len(still)),
                    flush=True)
        running = still


def show_data(spec, cells, draw):
    set_, i = spec.split(":")
    for c in cells:
        Xtr, ytr, Xte, yte, names, pool, added, order, nv = data(
            set_, int(i), c, draw)
        print("%s %s %s draw %d: train %s test %s, finite y %s/%s, pool %s, "
              "law %d columns, added %s" % (
                  set_, i, c, draw, Xtr.shape, Xte.shape,
                  bool(np.isfinite(ytr).all()), bool(np.isfinite(yte).all()),
                  pool, nv, added))


def _ints(s):
    return [int(v) for v in s.split(",")] if s else None


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--python", required=True)
    r.add_argument("--out", required=True)
    r.add_argument("--cells", required=True)
    r.add_argument("--seeds", default=None)
    r.add_argument("--draws", default="0")
    r.add_argument("--workers", type=int, default=4)
    r.add_argument("--max-seconds", type=float, default=None)
    rp = sub.add_parser("run-paired")
    rp.add_argument("--python", action="append", required=True)
    rp.add_argument("--out", action="append", required=True)
    rp.add_argument("--cells", required=True)
    rp.add_argument("--seeds", default=None)
    rp.add_argument("--draws", default="0")
    rp.add_argument("--pairs", type=int, default=2)
    rp.add_argument("--max-seconds", type=float, default=None)
    o = sub.add_parser("one")
    o.add_argument("job")
    d = sub.add_parser("data")
    d.add_argument("spec")
    d.add_argument("cells", nargs="+")
    d.add_argument("--draw", type=int, default=0)
    a = ap.parse_args()
    if a.cmd == "run":
        cells = a.cells.split(",")
        for c in cells:
            if c not in CELLS:
                raise SystemExit("unknown cell %r" % c)
        drive(a.python, a.out, a.workers, cells, _ints(a.seeds),
              _ints(a.draws), a.max_seconds)
    elif a.cmd == "run-paired":
        cells = a.cells.split(",")
        for c in cells:
            if c not in CELLS:
                raise SystemExit("unknown cell %r" % c)
        if len(a.python) != len(a.out):
            raise SystemExit("one --out per --python")
        drive_paired(a.python, a.out, a.pairs, cells, _ints(a.seeds),
                     _ints(a.draws), a.max_seconds)
    elif a.cmd == "one":
        print(json.dumps(run_one(json.loads(a.job))))
    elif a.cmd == "data":
        show_data(a.spec, a.cells, a.draw)


if __name__ == "__main__":
    main()
