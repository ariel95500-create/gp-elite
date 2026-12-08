"""The reading of the report of C10: for each run of run.sh, the numbers the
console prints for its final champion (its generalization report and its
final result), the features its formula takes in, the time of the run, and
how the run ended. Deciding nothing.

    python3 -I read.py runs/ run.log
"""
import os
import re
import sys
from statistics import median


def grab(text, pattern, cast=float):
    m = re.search(pattern, text)
    return cast(m.group(1)) if m else None


def one(path):
    t = open(path, encoding="utf-8", errors="replace").read()
    expr = grab(t, r"\nExpression\s*: (.*)", str)
    return dict(
        mse_train=grab(t, r"MSE train\s*: ([-0-9.e+]+)"),
        mse_val=grab(t, r"Validation MSE\s*: ([-0-9.e+]+)"),
        r2_val=grab(t, r"R² validation\s*: ([-0-9.e+]+)"),
        true_mse=grab(t, r"True MSE\s*: ([-0-9.e+]+)"),
        size=grab(t, r"\nSize\s*: (\d+)", int),
        depth=grab(t, r"\nDepth\s*: (\d+)", int),
        replaced="champion replaced" in t,
        features=sorted({int(i) for i in re.findall(r"X\[(\d+)\]", expr or "")}),
        expr=expr,
        parallel="[v20-PAR] Parallel mode active" in t,
        engine=grab(t, r"\[driver\] gp_elite (\S+)", str),
        end=("IndexError at the verification on famous values"
             if "IndexError: index 4 is out of bounds" in t and "Verification on a few famous values" in t
             else "traceback" if "Traceback" in t else "clean"),
    )


def main(runs, log):
    times = {}
    for line in open(log):
        m = re.match(r"^(\w+): exit (\d+), ([\d.]+) s", line)
        if m:
            times[m.group(1)] = (int(m.group(2)), float(m.group(3)))
    recs = {f[:-4]: one(os.path.join(runs, f)) for f in sorted(os.listdir(runs)) if f.endswith(".txt")}
    print("| run | R2 validation | MSE validation | MSE train | size | features of the formula | time (s) | exit | end |")
    for tag in sorted(recs, key=lambda k: (not k.startswith("before"), k)):
        r = recs[tag]
        ex, tm = times.get(tag, (None, None))
        print("| %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
            tag, r["r2_val"], r["mse_val"], r["mse_train"], r["size"],
            " ".join("X[%d]" % i for i in r["features"]), tm, ex, r["end"]))
    for v in ("before", "after"):
        rs = [recs["%s_%d" % (v, s)] for s in range(5) if "%s_%d" % (v, s) in recs]
        ok = [r for r in rs if r["r2_val"] is not None]
        if ok:
            print("%s: median R2 validation %.4f, median MSE validation %.4e, median size %s, "
                  "median count of features %s, parallel islands in %d of %d runs" % (
                      v, median(r["r2_val"] for r in ok), median(r["mse_val"] for r in ok),
                      median(r["size"] for r in ok), median(len(r["features"]) for r in ok),
                      sum(r["parallel"] for r in rs), len(rs)))
    a, b = recs.get("after_0"), recs.get("after_0_again")
    if a and b:
        same = all(a[k] == b[k] for k in ("expr", "mse_train", "mse_val", "r2_val", "true_mse", "size"))
        print("after_0 run twice: %s" % ("the same champion, number for number" if same else "DIFFERENT"))
    print("engines: %s" % sorted({(k.split("_")[0], r["engine"]) for k, r in recs.items()}))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
