"""Laws drawn at random, never read before the engine they judge was final
(benchmarks/results_shapes/PLAN.md, PLAN2.md and PLAN3.md).

  LH20, LH20b  twenty laws each. Powers of the columns times one or two
               functions of a monomial (1 + u, 1/(1 + u), exp(-u),
               1 - exp(-u), log(1 + u), tanh(u), sqrt(1 + u)), or the sum of
               two monomials; half-integer exponents from -2 to 2.
  LH20c        twenty more, fitted with the pool "full": laws without any
               oscillation, where a sine and a cosine are allowed.
  LT12, LT12b  twelve laws each with a sine or a cosine over 0.8 to 3 turns,
               alone, as 1 - cos, damped, or beside a monomial (pool "trig").
  LU12         twelve laws with a function the shape seeds do not know: an
               arctangent, u/(1 + u^2), (1 + u)^-1.5, a bump, a logistic step,
               |x - c|, a power whose exponent is a column, log(x + r*z).

Four columns, at least one of which plays no part, 200 rows, 1 % of Gaussian
noise (of the standard deviation of the target).

  python benchmarks/results_shapes/hidden_laws.py run --set LH20b \\
         --python A/bin/python --python B/bin/python --out a.jsonl --out b.jsonl
  python benchmarks/results_shapes/hidden_laws.py summary --set LH20b a.jsonl b.jsonl

One process per fit, both engines started together, 30 s per fit, seed 0. An
engine that has the option shape_seeds runs with it on.
"The law": the returned model, its constants fitted again on the clean target,
reproduces the law on 1,000 other points (1 - R^2 < 1e-9), as "structure
retrieved" in the benches of the project. Errors: on these points, and on
1,000 others up to 50 % beyond the range of each column, in per cent of the
spread of the target there.
"""
import argparse
import json
import os
import re
import subprocess
import sys

import numpy as np

SETS = {"LH20": (20261229, 20, "physical"), "LH20b": (20261230, 20, "physical"),
        "LT12": (20261231, 12, "trig"), "LU12": (20270101, 12, "physical"),
        "LT12b": (20270102, 12, "trig"), "LH20c": (20270103, 20, "full")}
NOISE = 0.01
POWERS = [-2, -1.5, -1, -.5, .5, 1, 1.5, 2]
SHAPES = ["(1+{k}*{m})", "(1/(1+{k}*{m}))", "exp(-{k}*{m})", "(1-exp(-{k}*{m}))",
          "log(1+{k}*{m})", "tanh({k}*{m})", "sqrt(1+{k}*{m})"]
UNKNOWN = ["arctan({k}*{m})", "{k}*{m}/(1+({k}*{m})**2)", "(1+{k}*{m})**(-1.5)", "exp(-((x{i}-{c})/{w})**2)",
           "1/(1+exp(-(x{i}-{c})/{w}))", "Abs(x{i}-{c})", "x{i}**(x{j}/{r})", "log(x{i}+{q}*x{j})"]
NS = dict(exp=np.exp, log=np.log, tanh=np.tanh, sqrt=np.sqrt, sin=np.sin, cos=np.cos, arctan=np.arctan,
          Abs=np.abs, pi=np.pi, E=np.e)
NAMES = ["x1", "x2", "x3", "x4"]


def value(expr, X):
    return eval(expr, {"__builtins__": {}}, dict(NS, **{n: X[:, i] for i, n in enumerate(NAMES)}))


def laws(name="LH20"):
    seed, count, _pool = SETS[name]
    rng, out = np.random.default_rng(seed), []
    mono = lambda v: "*".join("x%d**(%s)" % (i + 1, float(rng.choice(POWERS))) for i in v)
    num = lambda v: float("%.3g" % v)
    while len(out) < count:
        lo = rng.uniform(.5, 2, 4)
        hi = lo * rng.uniform(3, 8, 4)
        X = rng.uniform(lo, hi, (200, 4))
        a, b, c = [int(v) for v in rng.permutation(4)[:3]]

        def shape(v):
            m = mono(v)
            return str(rng.choice(SHAPES)).format(k=num(rng.uniform(.5, 2) / np.median(value(m, X))), m=m)

        def beside(e, share):                                  # e + r * a monomial of the column c
            q = mono([c])
            return "%s+%s*%s" % (e, num(share * np.std(value(e, X)) / np.std(value(q, X))), q)
        if name.startswith("LT12"):
            m = mono([b])
            k = num(2 * np.pi * rng.uniform(.8, 3) / np.ptp(value(m, X)))
            u, C = rng.random(), num(10 ** rng.uniform(-1, 1.5))
            if u < .3:
                e = "%s*%s*sin(%s*%s)" % (C, mono([a]), k, m)
            elif u < .5:
                e = "%s*%s*(1-cos(%s*%s))" % (C, mono([a]), k, m)
            elif u < .75:
                e = "%s*%s*cos(%s*%s)*exp(-%s*x%d)" % (C, mono([a]), k, m, num(rng.uniform(.5, 2) / np.median(X[:, c])), c + 1)
            else:
                e = beside("%s*%s*sin(%s*%s)" % (C, mono([a]), k, m), rng.uniform(.3, 1))
        elif name == "LU12":
            m, x = mono([b]), X[:, b]
            f = UNKNOWN[len(out) % len(UNKNOWN)].format(
                k=num(rng.uniform(.5, 2) / np.median(value(m, X))), m=m, i=b + 1, j=c + 1, c=num(rng.uniform(.3, .7) * np.ptp(x) + x.min()),
                w=num(rng.uniform(.15, .35) * np.ptp(x)), r=num(rng.uniform(1, 2) * np.median(X[:, c])), q=num(rng.uniform(.5, 2)))
            e = "%s*%s*%s" % (num(10 ** rng.uniform(-1, 1.5)), mono([a]), f)
            if rng.random() < .4 and "x%d" % (c + 1) not in f:
                e = beside(e, rng.uniform(.3, 1))
        else:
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
        if not np.all(np.isfinite(y)) or not np.std(y) > 0:
            continue
        if name.startswith("LH") and (y.min() <= 0 or not 3 <= y.max() / y.min() <= 1e4):
            continue
        Xt = rng.uniform(lo, hi, (1000, 4))
        noisy = y + NOISE * y.std() * rng.standard_normal(200)
        Xo = np.random.default_rng([seed, len(out)]).uniform(lo, hi + 0.5 * (hi - lo), (4000, 4))
        Xo = Xo[np.any(Xo > hi, axis=1)][:1000]
        out.append(dict(law=e, X=X, clean=y, y=noisy, Xt=Xt, yt=value(e, Xt), Xo=Xo, yo=value(e, Xo)))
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
import inspect, io, json, sys, warnings
from contextlib import redirect_stdout
warnings.filterwarnings("ignore")
sys.path.insert(0, %r)
import numpy as np, gp_elite, hidden_laws as H
from gp_elite.config import TRACE
L, POOL = H.laws(sys.argv[2])[int(sys.argv[1])], H.SETS[sys.argv[2]][2]
on = dict(shape_seeds=True) if "shape_seeds" in inspect.signature(gp_elite.symbolic_regression).parameters else {}
with redirect_stdout(io.StringIO()):
    r = gp_elite.symbolic_regression(L["X"], L["y"], feature_names=H.NAMES, seed=0, time_limit=30.0,
                                     operators=POOL, generations=1000, parallel=False, verbose=False, **on)
p, q = np.asarray(r.predict(L["Xt"]), float), np.asarray(r.predict(L["Xo"]), float)
print(json.dumps(dict(law=L["law"], i=int(sys.argv[1]), expr=r.expression, sympy=r.sympy(), r2val=r.r2_validation,
      err=float(np.mean((p - L["yt"]) ** 2) / L["yt"].var()),
      err_beyond=float(np.mean((q - L["yo"]) ** 2) / L["yo"].var()), file=gp_elite.__file__,
      shape_seed=TRACE.value.get("shape_seed"), shape_seed_s=TRACE.value.get("shape_seed_s"))))
"""


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--python", action="append", required=True)
    r.add_argument("--out", action="append", required=True)
    r.add_argument("--set", default="LH20", choices=sorted(SETS))
    r.add_argument("--only", default=None, help="numbers of the laws to run, 0,3,5")
    s = sub.add_parser("summary")
    s.add_argument("--set", default="LH20", choices=sorted(SETS))
    s.add_argument("paths", nargs="+")
    a = ap.parse_args()
    if a.cmd == "run":
        here = os.path.dirname(os.path.abspath(__file__))
        env = dict(os.environ, PYTHONHASHSEED="0", OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1")
        done = [{json.loads(l)["i"] for l in open(o, encoding="utf-8") if l.strip()} if os.path.exists(o) else set()
                for o in a.out]                                # a run that was stopped goes on
        for i in [int(v) for v in a.only.split(",")] if a.only else range(SETS[a.set][1]):
            ps = [(subprocess.Popen([py, "-c", ONE % here, str(i), a.set], env=env, cwd="/", stdout=subprocess.PIPE,
                                    stderr=subprocess.PIPE, text=True), out)
                  for py, out, d in zip(a.python, a.out, done) if i not in d]
            for p, out in ps:
                o, e = p.communicate()
                if p.returncode:
                    sys.exit("fit %d: %s" % (i, e[-800:]))
                with open(out, "a", encoding="utf-8") as fh:
                    fh.write(o)
        return
    LH = laws(a.set)
    for path in a.paths:
        recs = [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]
        ok = [law_found(q["sympy"], LH[q["i"]]) for q in recs]
        med = lambda k: 100 * np.median([q[k] for q in recs if k in q] or [np.nan]) ** .5
        print("%s: the law in %d fits of %d; median error %.3g %%, beyond the range %.3g %%" % (
            os.path.basename(path), sum(ok), len(recs), med("err"), med("err_beyond")))
        for q, o in zip(recs, ok):
            print("  %2d %-3s %7.2f %% %9.2f %%  %s" % (q["i"], "yes" if o else "no", 100 * q["err"] ** .5,
                                                       100 * q.get("err_beyond", np.nan) ** .5, q["law"]))


if __name__ == "__main__":
    main()
