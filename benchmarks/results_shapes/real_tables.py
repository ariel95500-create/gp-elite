"""Measured tables: gp-elite 1.6.0 against the trial branch with
shape_seeds=True (PLAN4.md, PLAN5.md).

    python benchmarks/results_shapes/real_tables.py run --a PYTHON_A \
        --b PYTHON_B --out FILE [--sets R6,R7raw,new2] [--seeds 2,3]
    python benchmarks/results_shapes/real_tables.py summary FILE...

PYTHON_A has 1.6.0, PYTHON_B the wheel of the branch. One process per fit, the
two engines side by side, 30 s each; a run started again goes on where it
stopped. R6 and R7raw are the tables of decision_bench.py: the 5 folds, and the
far rows held out ("ood"). `new` (PLAN4.md) and `new2` (PLAN5.md): tables this
trial had not opened before the plan was written, from PMLB and Rdatasets, in
their own units, split the same way, 1,000 rows of them at most; the rows with
a missing value are left out.
"""
import argparse
import gzip
import hashlib
import io
import json
import os
import subprocess
import sys
import time
import urllib.request

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
NEW = ["1089_USCrime", "201_pol", "227_cpu_small", "527_analcatdata_election2000",
       "537_houses", "659_sleuth_ex1714", "auto_insurance_losses", "nikuradse_2"]
# the target, then the columns; None: all the others
NEW2 = {"auto_insurance_losses": None,
        "MASS/Boston": ("medv", None),
        "ISLR/Auto": ("mpg", "cylinders displacement horsepower weight acceleration year origin"),
        "ggplot2/diamonds": ("price", "carat depth table x y z"),
        "openintro/bdims": ("wgt", None),
        "palmerpenguins/penguins": ("body_mass_g", "bill_length_mm bill_depth_mm flipper_length_mm"),
        "MASS/GAGurine": ("GAG", "Age"),
        "datasets/quakes": ("mag", "lat long depth stations"),
        "robustbase/NOxEmissions": ("LNOx", "LNOxEm sqrtWS"),
        "AER/CASchools": ("read", "students teachers calworks lunch computer expenditure income english"),
        "quantreg/engel": ("foodexp", "income")}
RDATASETS = "https://raw.githubusercontent.com/vincentarelbundock/Rdatasets/master/csv/{n}.csv"
SPLITS = ["fold%d" % k for k in range(5)] + ["ood"]
# SHA-256 of the decompressed files, as they were when this was measured
SHA256 = {
    "1089_USCrime":
        "fb15da9e6a4e07cda1850341ce32423062de43122cbfc4a6719618c52908f217",
    "201_pol":
        "0b118a037decec073762ceca7610e61b39e9207717fa9612457ed17d4662dcf7",
    "227_cpu_small":
        "53489b3c96e19bdd83a32a55d4d1ac7df5beb6ff6818e88c711f57dcf32c710d",
    "527_analcatdata_election2000":
        "b87db77eb210bd5b9d8079e96ef36afe3eaf13b0c2e3371d5f2c1886ab7f36ca",
    "537_houses":
        "35b6c7cb9729b4e1c6624059e5bd7c28aaea27a741b98f9586efb04d37ca3333",
    "659_sleuth_ex1714":
        "575f1357b1b4d71dd96de220829acfc0d7105d782bfce8d6d89b99b642da4064",
    "auto_insurance_losses":
        "29e46315f3af9759cf2dec72a4a7831a787928063c779c9014294f4f3bcffc67",
    "nikuradse_2":
        "74079b27fa2ed038720d0d10d2bf97a3d3f2f460f5ccb2b1b5d71dcbea38af68",
    "MASS/Boston":
        "654ae93c04416defb2b3752951a7f4357d5951c84c02371b80b48a4492337f86",
    "ISLR/Auto":
        "0cb5b8651c0af5448a9808f703bfad5a44e6c64e0742347d522d8bc2b92136d2",
    "ggplot2/diamonds":
        "974c2ce1c1ce245508bd357ca11a7fba2b37813ecf0f1158808a9249ebff67a1",
    "openintro/bdims":
        "f8bdfb32096409c61dadcfbf0bc1fef7f57fa990713fb086eb37611fd422d071",
    "palmerpenguins/penguins":
        "3c4c14fd9d1b3466dff2e046627cc32814ab6226c0e228c55f24e896a93a89b1",
    "MASS/GAGurine":
        "c673d58396ad5ae3e41014bc451c325a0271dfda5ab237c3d755536a1e637edf",
    "datasets/quakes":
        "d674b6fb1a18dd004d44a987713f8d44b1ebe0a206f18a5f505e169c7f683926",
    "robustbase/NOxEmissions":
        "40a1fa82f0b032cc9b711e297f19112c63a2b3cb15c486a8e2e6bc8c73d349e1",
    "AER/CASchools":
        "895568b58b16b78e03b344502b6ff76b27f7d22dcbe3a699e766a54dd151fee8",
    "quantreg/engel":
        "9af578624f649277f7ff4f3b248c274714c435601a39f8be73cc208cfb4101ea",
}


def _load(name):
    import csv
    import pmlb_frozen as P
    os.makedirs(P.CACHE, exist_ok=True)
    rd = "/" in name                                              # Rdatasets, else PMLB
    path = os.path.join(P.CACHE, name.replace("/", "_") + (".csv.gz" if rd else ".tsv.gz"))
    if not os.path.exists(path):
        with urllib.request.urlopen((RDATASETS if rd else P.URL).format(n=name), timeout=120) as r:
            blob = r.read()
        with open(path + ".part%d" % os.getpid(), "wb") as f:
            f.write(gzip.compress(blob) if rd else blob)
        os.replace(path + ".part%d" % os.getpid(), path)
    with gzip.open(path) as f:
        raw = f.read()
    seen = hashlib.sha256(raw).hexdigest()
    if SHA256.get(name, seen) != seen:
        raise RuntimeError("%s is not the file that was measured" % name)
    rows = list(csv.reader(io.StringIO(raw.decode()), delimiter="," if rd else "\t"))
    target, cols = NEW2.get(name) or ("target", None)
    cols = cols.split() if cols else [c for c in rows[0] if c not in (target, "rownames")]
    take = [rows[0].index(c) for c in cols + [target]]
    A = [[r[k] for k in take] for r in rows[1:]]
    A = np.array([[float(v) for v in r] for r in A if not {"", "NA", "nan"} & set(r)])
    X, y = A[:, :-1], A[:, -1]
    if len(y) > 1000:
        keep = np.sort(np.random.default_rng(0).choice(len(y), 1000, replace=False))
        X, y = X[keep], y[keep]
    return X, y


def _data(job):
    import decision_bench as D
    if job["set"] in ("R6", "R7raw"):
        return D.real_data(job["problem"], job["split"], raw=job["set"] == "R7raw")
    import pmlb_frozen as P
    real, P.load = P.load, _load                # the splits of decision_bench
    try:
        return D.real_data(job["problem"], job["split"], raw=True)
    finally:
        P.load = real


def one(job):
    """One fit, in this process."""
    import contextlib
    import warnings
    import gp_elite
    from gp_elite.config import TRACE
    Xtr, ytr, Xte, yte = _data(job)
    kw = dict(shape_seeds=True) if job["option"] else {}
    t0, said = time.time(), []
    with contextlib.redirect_stdout(io.StringIO()), warnings.catch_warnings(record=True) as said:
        warnings.simplefilter("always")
        r = gp_elite.symbolic_regression(
            Xtr, ytr, generations=1000, time_limit=30.0, seed=job["seed"],
            parallel=False, verbose=False, operators="physical", **kw)
    dt = time.time() - t0
    with np.errstate(all="ignore"):
        p = np.asarray(r.predict(Xte), dtype=float)
        e = float(np.mean((p - yte) ** 2) / np.var(yte))
    try:
        from gp_elite import state
        from gp_elite.final_choice import _scattered
        weighed = bool(state._VAL_CANDS and _scattered(min(t[0] for t in state._VAL_CANDS)))
    except ImportError:                         # 1.6.0
        weighed = None
    return dict(job, r2=1.0 - e if np.isfinite(e) else -1e30, r2_validation=r.r2_validation,
                size=int(r.size), time=round(dt, 1), rows=len(ytr), expr=r.expression[:400],
                weighed=weighed, seeds=TRACE.value.get("shape_seed"),
                stage_s=TRACE.value.get("shape_seed_s"), off=TRACE.value.get("shape_seed_off"),
                warned=[str(w.message)[:200] for w in said if "shape_seeds" in str(w.message)],
                engine=gp_elite.__file__, version=gp_elite.__version__)


def jobs(sets, seeds):
    import decision_bench as D
    tables = {"R6": D.REAL, "R7raw": D.REAL_RAW, "new": NEW, "new2": list(NEW2)}
    return [dict(set=s, problem=n, split=k, seed=seed)
            for seed in seeds for s in sets for n in tables[s] for k in SPLITS]


def _key(j):
    return j["set"], j["problem"], j["split"], j["seed"]


def run(a):
    done = set()
    if os.path.exists(a.out):
        with open(a.out) as f:
            done = {_key(r) + (r["option"],) for r in map(json.loads, f)}
    env = dict(os.environ, PYTHONHASHSEED="0", OPENBLAS_NUM_THREADS="1", PYTHONPATH="")
    end = None if a.max_seconds is None else time.time() + a.max_seconds
    for j in jobs(a.sets.split(","), [int(s) for s in a.seeds.split(",")]):
        if all(_key(j) + (o,) in done for o in (0, 1)):
            continue
        if end is not None and time.time() > end:
            print("not finished: run the same command again")
            return
        both = [subprocess.Popen([py, os.path.abspath(__file__), "one", json.dumps(dict(j, option=o))],
                                 env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
                for o, py in enumerate((a.a, a.b))]
        said = [p.communicate() for p in both]
        lines = [o.strip().splitlines()[-1:] for o, _e in said]
        if any(p.returncode for p in both) or not all(lines):
            print("FAILED", _key(j), [e[-300:] for _o, e in said])
            continue
        with open(a.out, "a") as f:
            f.writelines(l[0] + "\n" for l in lines)
    print("finished")


def summary(paths):
    R = {}
    for path in paths:
        with open(path) as f:
            for r in map(json.loads, f):
                R[_key(r) + (r["option"],)] = r
    keys = sorted({k[:-1] for k in R if k[:-1] + (0,) in R and k[:-1] + (1,) in R})
    out = {}
    for s in dict.fromkeys(k[0] for k in keys):
        print("\n%s%s" % (s, " (tables this trial had not opened)" if s.startswith("new") else ""))
        print("%-30s %27s %19s %17s %s" % ("", "mean test R2 of the folds", "worst fold", "median size", "far rows held out"))
        for n in dict.fromkeys(k[1] for k in keys if k[0] == s):
            row = {}
            for part, test in (("folds", lambda k: k != "ood"), ("ood", lambda k: k == "ood")):
                ks = [k for k in keys if k[:2] == (s, n) and test(k[2])]
                row[part] = [[R[k + (o,)] for k in ks] for o in (0, 1)]
            f = [np.array([r["r2"] for r in side]) for side in row["folds"]]
            z = [np.median([r["size"] for r in side]) for side in row["folds"]]
            o = [["%.2f" % max(r["r2"], -99) for r in side] for side in row["ood"]]
            print("%-30s %8.3f -> %6.3f (%+.3f) %8.3f -> %6.3f %6g -> %4g    %s -> %s" % (
                n, np.maximum(f[0], -1).mean(), np.maximum(f[1], -1).mean(),
                np.maximum(f[1], -1).mean() - np.maximum(f[0], -1).mean(), max(f[0].min(), -99), max(f[1].min(), -99),
                z[0], z[1], " ".join(o[0]), " ".join(o[1])))
        for part, ks in (("folds", [k for k in keys if k[0] == s and k[2] != "ood"]),
                         ("far rows", [k for k in keys if k[0] == s and k[2] == "ood"])):
            if ks:
                A, B = (np.array([R[k + (o,)]["r2"] for k in ks]) for o in (0, 1))
                d = np.maximum(B, -1) - np.maximum(A, -1)
                print("%-9s %3d pairs | median R2 %.3f -> %.3f | better %d, worse %d, within 0.005 %d | collapses (R2 < 0) %d -> %d" % (
                    part, len(ks), np.median(A), np.median(B), (d > .005).sum(), (d < -.005).sum(), (abs(d) <= .005).sum(), (A < 0).sum(), (B < 0).sum()))
                out[s, part] = A, B
    return out


if __name__ == "__main__":
    if sys.argv[1:2] == ["one"]:
        print(json.dumps(one(json.loads(sys.argv[2]))))
        sys.exit()
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="what", required=True)
    r = sub.add_parser("run")
    for flag in ("--a", "--b", "--out"):
        r.add_argument(flag, required=True)
    r.add_argument("--sets", default="R6,R7raw,new2")
    r.add_argument("--seeds", default="2,3")
    r.add_argument("--max-seconds", type=float, default=None)
    q = sub.add_parser("summary")
    q.add_argument("files", nargs="+")
    a = ap.parse_args()
    if a.what == "run":
        run(a)
    else:
        summary(a.files)
