"""LH20: twenty laws drawn at random, never read before the engine they judge
was final (benchmarks/results_shapes/PLAN.md).

A law multiplies powers of its columns by one or two functions of a monomial
(1 + u, 1/(1 + u), exp(-u), 1 - exp(-u), log(1 + u), tanh(u), sqrt(1 + u)), or
adds two monomials; the exponents are half-integers from -2 to 2. Four
columns, one of which plays no part, 200 rows, 1 % of Gaussian noise (of the
standard deviation of the target).

  python benchmarks/results_shapes/hidden_laws.py run --python A/bin/python \\
         --python B/bin/python --out a.jsonl --out b.jsonl
  python benchmarks/results_shapes/hidden_laws.py summary a.jsonl b.jsonl

One process per fit, both engines started together, 30 s per fit, seed 0.
"The law": the returned model, its constants fitted again on the clean target,
reproduces the law on 1,000 other points (1 - R^2 < 1e-9), as "structure
retrieved" in the benches of the project.
"""
import argparse
import json
import os
import re
import subprocess
import sys

import numpy as np

SEED, N_LAWS, NOISE = 20261229, 20, 0.01
POWERS = [-2, -1.5, -1, -.5, .5, 1, 1.5, 2]
SHAPES = ["(1+{k}*{m})", "(1/(1+{k}*{m}))", "exp(-{k}*{m})", "(1-exp(-{k}*{m}))",
          "log(1+{k}*{m})", "tanh({k}*{m})", "sqrt(1+{k}*{m})"]
NS = dict(exp=np.exp, log=np.log, tanh=np.tanh, sqrt=np.sqrt, Abs=np.abs, pi=np.pi, E=np.e)
NAMES = ["x1", "x2", "x3", "x4"]


def value(expr, X):
    return eval(expr, {"__builtins__": {}}, dict(NS, **{n: X[:, i] for i, n in enumerate(NAMES)}))


def laws():
    rng, out = np.random.default_rng(SEED), []
    mono = lambda v: "*".join("x%d**(%s)" % (i + 1, float(rng.choice(POWERS))) for i in v)
    num = lambda v: float("%.3g" % v)
    while len(out) < N_LAWS:
        lo = rng.uniform(.5, 2, 4)
        hi = lo * rng.uniform(3, 8, 4)
        X = rng.uniform(lo, hi, (200, 4))
        a, b, c = [int(v) for v in rng.permutation(4)[:3]]

        def shape(v):
            m = mono(v)
            return str(rng.choice(SHAPES)).format(k=num(rng.uniform(.5, 2) / np.median(value(m, X))), m=m)
        u, C = rng.random(), num(10 ** rng.uniform(-1, 1.5))
        if u < .35:
            e = "%s*%s*%s" % (C, mono([a]), shape([b, c]))
        elif u < .60:
            e = "%s*%s*%s*%s" % (C, mono([a]), mono([b]), shape([c] if rng.random() < .5 else [c, a]))
        elif u < .80:
            e = "%s*%s*%s*%s" % (C, mono([a]), shape([b]), shape([c]))
        else:
            p, q = mono([a, b]), mono([c])
            r = num(rng.uniform(.5, 2) * np.median(value(p, X)) / np.median(value(q, X)))
            e = "%s*(%s+%s*%s)" % (C, p, r, q)
        y = value(e, X)
        if not np.all(np.isfinite(y)) or y.min() <= 0 or not 3 <= y.max() / y.min() <= 1e4:
            continue
        Xt = rng.uniform(lo, hi, (1000, 4))
        out.append(dict(law=e, X=X, clean=y, y=y + NOISE * y.std() * rng.standard_normal(200), Xt=Xt, yt=value(e, Xt)))
    return out


NUMBER = re.compile(r"(?<![A-Za-z_0-9.])(\d+\.\d*(?:[eE][+-]?\d+)?|\d+[eE][+-]?\d+)")


def law_found(formula, L):
    """The formula, its decimal constants fitted again on the clean target."""
    from scipy.optimize import least_squares
    v0, k = np.array([float(m) for m in NUMBER.findall(formula)]), iter(range(10 ** 6))
    code = compile(NUMBER.sub(lambda m: "P[%d]" % next(k), formula), "formula", "eval")
    sd, rng, best = L["clean"].std(), np.random.default_rng(0), np.inf

    def run(P, X):
        with np.errstate(all="ignore"):
            z = eval(code, {"__builtins__": {}}, dict(NS, P=P, **{n: X[:, i] for i, n in enumerate(NAMES)}))
        return np.nan_to_num(np.broadcast_to(np.asarray(z, float), (len(X),)), nan=1e9, posinf=1e9, neginf=-1e9)
    for t in range(6):
        s = v0 * (1 if t == 0 else np.exp(rng.normal(0, .05, len(v0))))
        try:
            P = least_squares(lambda p: (run(p, L["X"]) - L["clean"]) / sd, s, max_nfev=2000, xtol=1e-15,
                              ftol=1e-15, gtol=1e-15, x_scale=np.maximum(np.abs(v0), 1e-6)).x
        except Exception:
            continue
        best = min(best, float(np.mean((run(P, L["Xt"]) - L["yt"]) ** 2) / L["yt"].var()))
    return best < 1e-9


ONE = """
import io, json, sys, warnings
from contextlib import redirect_stdout
warnings.filterwarnings("ignore")
sys.path.insert(0, %r)
import numpy as np, gp_elite, hidden_laws as H
from gp_elite.config import TRACE
L = H.laws()[int(sys.argv[1])]
with redirect_stdout(io.StringIO()):
    r = gp_elite.symbolic_regression(L["X"], L["y"], feature_names=H.NAMES, seed=0, time_limit=30.0,
                                     generations=1000, parallel=False, verbose=False)
p = np.asarray(r.predict(L["Xt"]), float)
print(json.dumps(dict(law=L["law"], i=int(sys.argv[1]), expr=r.expression, sympy=r.sympy(), r2val=r.r2_validation,
      err=float(np.mean((p - L["yt"]) ** 2) / L["yt"].var()), file=gp_elite.__file__,
      shape_seed=TRACE.value.get("shape_seed"), shape_seed_s=TRACE.value.get("shape_seed_s"))))
"""


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--python", action="append", required=True)
    r.add_argument("--out", action="append", required=True)
    s = sub.add_parser("summary")
    s.add_argument("paths", nargs="+")
    a = ap.parse_args()
    if a.cmd == "run":
        here = os.path.dirname(os.path.abspath(__file__))
        env = dict(os.environ, PYTHONHASHSEED="0", OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1")
        for i in range(N_LAWS):
            ps = [subprocess.Popen([py, "-c", ONE % here, str(i)], env=env, cwd="/", stdout=subprocess.PIPE,
                                   stderr=subprocess.PIPE, text=True) for py in a.python]
            for p, out in zip(ps, a.out):
                o, e = p.communicate()
                if p.returncode:
                    sys.exit("fit %d: %s" % (i, e[-800:]))
                with open(out, "a", encoding="utf-8") as fh:
                    fh.write(o)
        return
    LH = laws()
    for path in a.paths:
        recs = [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]
        ok = [law_found(q["sympy"], LH[q["i"]]) for q in recs]
        print("%s: the law in %d fits of %d; median error %.3g %% of the spread of the target" % (
            os.path.basename(path), sum(ok), len(recs), 100 * np.median([q["err"] for q in recs]) ** .5))
        for q, o in zip(recs, ok):
            print("  %2d %-3s %6.2f %%  %s" % (q["i"], "yes" if o else "no", 100 * q["err"] ** .5, q["law"]))


if __name__ == "__main__":
    main()
