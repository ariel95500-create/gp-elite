"""The mechanics of V1, items 2 to 4 (../PLAN.md, "Mechanics of V1"), run
before any fit of its campaign, on the 123 tables of Dvar at draw 0 (the 41
equations of F41 with 5, 10 and 20 added variables, the training rows of
../var_bench.py).

  item 2  the screen: for each table, the ranks that the candidate's
          _screen_columns gives to the variables of the law among the
          columns of one sign (those the binomial finder works on), and
          whether they are all among the six and the eight ranked first
  items 3 and 4  the seeds: a fit of one generation, seed 0, of each table
          with each engine, in its own process (PYTHONHASHSEED=0, one BLAS
          thread), which records the seeds the binomial and the elementary
          finders place (TRACE binomial_seed, elementary_seed), the
          noise-tolerant ones and the power laws, and the times of these
          stages; then whether every exact seed of 1.5.1 is placed by the
          candidate, and the tables where the candidate places a seed of the
          law and 1.5.1 does not

    python3 -I mechanics.py screen --python B > screen.txt
    python3 -I mechanics.py seeds --a /venv151p/bin/python --b B --out seeds.jsonl
    python3 -I mechanics.py report seeds.jsonl > seeds.txt
"""
import argparse
import importlib.util
import io
import json
import os
import subprocess
import sys
import time
from contextlib import redirect_stdout

HERE = os.path.dirname(os.path.abspath(__file__))
R16 = os.path.dirname(HERE)
BENCH = os.path.dirname(R16)
CELLS = ("k5", "k10", "k20")


def _vb():
    spec = importlib.util.spec_from_file_location("var_bench", os.path.join(R16, "var_bench.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def tables():
    return [(i, c) for i in range(41) for c in CELLS]


# ───────────────────────────────────────────────────────────── item 2 ──

def screen_one(i, cell):
    import numpy as np
    from gp_elite import seeds
    V = _vb()
    Xtr, ytr, _Xte, _yte, names, _pool, added, order, nv = V.data("F41", i, cell, 0)
    cols = [j for j in range(Xtr.shape[1])
            if np.all(Xtr[:, j] > 0) or np.all(Xtr[:, j] < 0)]
    law = [pos for pos, src in enumerate(order) if src < nv]
    ranked = seeds._screen_columns(Xtr, ytr, cols)
    rank = {c: k for k, c in enumerate(ranked)}
    law_ranks = {pos: rank.get(pos) for pos in law}      # None: not of one sign
    signed = [r for r in law_ranks.values() if r is not None]
    return dict(eq=i, cell=cell, n_columns=int(Xtr.shape[1]), n_signed=len(cols),
                n_law=int(nv), law_ranks=[law_ranks[p] for p in law],
                in6=all(r < 6 for r in signed), in8=all(r < 8 for r in signed),
                law_not_signed=sum(1 for r in law_ranks.values() if r is None))


def screen(python):
    """Each table in its own process of the candidate's Python."""
    out = []
    for i, c in tables():
        p = subprocess.run([python, os.path.abspath(__file__), "screen-one", str(i), c],
                           capture_output=True, text=True, cwd="/tmp",
                           env=dict(os.environ, PYTHONHASHSEED="0", OMP_NUM_THREADS="1",
                                    OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1"))
        lines = [l for l in p.stdout.splitlines() if l.startswith("{")]
        out.append(json.loads(lines[-1]) if lines else dict(eq=i, cell=c, error=p.stderr[-300:]))
    import feynman_bench as F
    print("item 2, the screen: the ranks of the variables of the law among the columns of one sign")
    print("%-10s %-6s %7s %6s %4s  %s" % ("equation", "cell", "columns", "signed", "law", "ranks of the law's variables"))
    for r in out:
        if "error" in r:
            print("%-10s %-6s ERROR %s" % (F.PROBS[r["eq"]][0], r["cell"], r["error"]))
            continue
        flag = "" if r["in6"] else ("   not all in the six" if r["in8"] else "   not all in the eight")
        print("%-10s %-6s %7d %6d %4d  %s%s%s" % (
            F.PROBS[r["eq"]][0], r["cell"], r["n_columns"], r["n_signed"], r["n_law"],
            r["law_ranks"], "  (%d of one sign only)" % (r["n_law"] - r["law_not_signed"])
            if r["law_not_signed"] else "", flag))
    ok = [r for r in out if "error" not in r]
    for c in CELLS:
        rc = [r for r in ok if r["cell"] == c]
        print("%s: the law's variables all among the six ranked first in %d of %d tables, "
              "among the eight in %d" % (c, sum(r["in6"] for r in rc), len(rc),
                                         sum(r["in8"] for r in rc)))
    n6 = sum(1 for r in ok if not r["in6"])
    print("in all: %d of the %d tables have a variable of the law out of the six "
          "(the plan: more than 12 sends the cause to the author before the campaign); "
          "%d out of the eight" % (n6, len(ok), sum(1 for r in ok if not r["in8"])))


# ─────────────────────────────────────────────────────── items 3 and 4 ──

def seeds_one(i, cell):
    import warnings
    import gp_elite
    import gp_elite.core as C
    from gp_elite import symbolic_regression
    V = _vb()
    Xtr, ytr, _Xte, _yte, names, pool, _added, _order, _nv = V.data("F41", i, cell, 0)
    t0 = time.time()
    with redirect_stdout(io.StringIO()), warnings.catch_warnings():
        warnings.simplefilter("ignore")
        symbolic_regression(Xtr, ytr, generations=1, seed=0, parallel=False,
                            verbose=False, operators=pool, feature_names=names)
    dt = time.time() - t0
    tr = C.TRACE.value
    keep = ("power_law_seed", "binomial_seed", "binomial_seed_s", "elementary_seed",
            "elementary_seed_s", "tolerant_seed", "tolerant_seed_s", "tolerant_cands")
    return dict(eq=i, cell=cell, time=round(dt, 3),
                engine=gp_elite.__file__, version=getattr(gp_elite, "__version__", "?"),
                **{k: tr.get(k) for k in keep})


def seeds(a, b, out, workers=4):
    done = set()
    if os.path.exists(out):
        for line in open(out):
            if line.strip():
                r = json.loads(line)
                done.add((r["engine_label"], r["eq"], r["cell"]))
    jobs = [(lab, py, i, c) for i, c in tables() for lab, py in (("A", a), ("B", b))
            if (lab, i, c) not in done]
    env = dict(os.environ, PYTHONHASHSEED="0", OMP_NUM_THREADS="1",
               OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
    env.pop("PYTHONPATH", None)
    running = []
    while jobs or running:
        while jobs and len(running) < workers:
            lab, py, i, c = jobs.pop(0)
            p = subprocess.Popen([py, os.path.abspath(__file__), "seeds-one", str(i), c],
                                 stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                                 cwd="/tmp", env=env)
            running.append((lab, i, c, p))
        time.sleep(0.2)
        still = []
        for lab, i, c, p in running:
            if p.poll() is None:
                still.append((lab, i, c, p))
                continue
            so, se = p.communicate()
            lines = [l for l in so.splitlines() if l.startswith("{")]
            rec = json.loads(lines[-1]) if p.returncode == 0 and lines else \
                dict(eq=i, cell=c, error=(se or so)[-400:])
            rec["engine_label"] = lab
            with open(out, "a") as fh:
                fh.write(json.dumps(rec) + "\n")
        running = still


def report(path):
    import numpy as np
    import feynman_bench as F
    recs = [json.loads(l) for l in open(path) if l.strip()]
    by = {(r["engine_label"], r["eq"], r["cell"]): r for r in recs}
    errors = [r for r in recs if "error" in r]
    print("items 3 and 4, the seeds: a fit of one generation, seed 0, of each table, "
          "1.5.1 from PyPI (A) and the candidate (B)")
    print("engines: A %s, B %s" % (
        sorted({r.get("engine") for r in recs if r["engine_label"] == "A"}),
        sorted({r.get("engine") for r in recs if r["engine_label"] == "B"})))
    print("records: %d, errors: %d" % (len(recs), len(errors)))

    def split(s):
        return [] if not s else [x.strip() for x in s.split("|") if x.strip()]
    lost, found = [], []
    for i, c in tables():
        ra, rb = by.get(("A", i, c)), by.get(("B", i, c))
        if not ra or not rb or "error" in ra or "error" in rb:
            continue
        for kind in ("binomial_seed", "elementary_seed"):
            sa, sb = split(ra.get(kind)), split(rb.get(kind))
            miss = [s for s in sa if s not in sb]
            if miss:
                lost.append((F.PROBS[i][0], c, kind, miss))
        pa = bool(split(ra.get("binomial_seed")) or split(ra.get("elementary_seed")))
        pb = bool(split(rb.get("binomial_seed")) or split(rb.get("elementary_seed")))
        if pb and not pa:
            found.append((F.PROBS[i][0], c, rb.get("binomial_seed") or rb.get("elementary_seed")))
    print("item 3, no seed lost: %d exact seeds of A not placed by B%s" % (
        sum(len(m) for *_x, m in lost), "" if not lost else ":"))
    for name, c, kind, miss in lost:
        print("   %s %s %s: %s" % (name, c, kind, " | ".join(m[:80] for m in miss)))
    print("   tables where B places an exact seed (binomial or elementary) and A none: %d" % len(found))
    for name, c, s in found:
        print("      %s %s: %s" % (name, c, (s or "")[:100]))
    print("item 4, the time of the seed stages (binomial + elementary + noise-tolerant), "
          "median by cell, s:")
    for c in CELLS:
        for lab in ("A", "B"):
            ts = [sum((by[(lab, i, c)].get(k) or 0.0) for k in
                      ("binomial_seed_s", "elementary_seed_s", "tolerant_seed_s"))
                  for i in range(41) if (lab, i, c) in by and "error" not in by[(lab, i, c)]]
            tf = [by[(lab, i, c)]["time"] for i in range(41)
                  if (lab, i, c) in by and "error" not in by[(lab, i, c)]]
            print("   %s %s: seed stages %.3f, whole fit of one generation %.3f (%d tables)" % (
                c, lab, float(np.median(ts)) if ts else float("nan"),
                float(np.median(tf)) if tf else float("nan"), len(ts)))


def main():
    sys.path.insert(0, BENCH)
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("screen")
    s.add_argument("--python", required=True)
    so = sub.add_parser("screen-one")
    so.add_argument("eq", type=int)
    so.add_argument("cell")
    d = sub.add_parser("seeds")
    d.add_argument("--a", required=True)
    d.add_argument("--b", required=True)
    d.add_argument("--out", required=True)
    d1 = sub.add_parser("seeds-one")
    d1.add_argument("eq", type=int)
    d1.add_argument("cell")
    r = sub.add_parser("report")
    r.add_argument("path")
    a = ap.parse_args()
    if a.cmd == "screen":
        screen(a.python)
    elif a.cmd == "screen-one":
        print(json.dumps(screen_one(a.eq, a.cell)))
    elif a.cmd == "seeds":
        seeds(a.a, a.b, a.out)
    elif a.cmd == "seeds-one":
        print(json.dumps(seeds_one(a.eq, a.cell)))
    elif a.cmd == "report":
        report(a.path)


if __name__ == "__main__":
    main()
