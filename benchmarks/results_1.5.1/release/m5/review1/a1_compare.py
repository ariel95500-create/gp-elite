"""M5 review 1: recompute the comparisons of C2 (criteria) and M1-C2 from the
raw runs, independently of compare_a1.py and speed_equivalence.compare.

Read-only: reads JSON / JSONL / text files; imports nothing of gp_elite.
    PYTHONDONTWRITEBYTECODE=1 python3 a1_compare.py > a1_compare.txt

A  = benchmarks/results_1.5/split/a1/runs/a1_rel2   (1.5.0, wheel of candidate 2)
B  = benchmarks/results_1.5.1/a1_runs/a1_151        (criteria, committed)
B' = /home/user/a1_151r (M1 on the wheel; OUTSIDE the repository, not committed)
"""
import json
import os
import re
from collections import Counter

REPO = "/home/user/gp-elite"
A = os.path.join(REPO, "benchmarks/results_1.5/split/a1/runs/a1_rel2")
B = os.path.join(REPO, "benchmarks/results_1.5.1/a1_runs/a1_151")
B_M1 = "/home/user/a1_151r"
CONFIGS = ["A_feyn", "B_cpu", "C_big", "D_units", "E_minmax", "F_robust",
           "G_restarts", "H_parallel", "I_sklearn", "J_extrap", "K_thorough",
           "L_standard", "M_twice"]
EXCLUDE = {"time", "date", "engine_file", "engine_version"}
FUNCS = re.compile(r"\b(sqrt|exp|log|ln|sin|cos|tan|tanh|sinh|cosh|abs|max2|min2|"
                   r"max|min|asin|acos|atan|sign|cbrt|inv|neg|pow|sq|cube|"
                   r"gauss|sigmoid|relu|floor|ceil)\s*\(")
NUM = re.compile(r"(?<![A-Za-z_])[-+]?(\d+\.?\d*|\.\d+)([eE][-+]?\d+)?")


def is_constant_text(expr):
    s = FUNCS.sub("(", expr)
    s = NUM.sub("", s)
    s = s.replace("π", "").replace("pi", "")
    return re.search(r"[A-Za-z_À-ɏͰ-Ͽ]", s) is None


def jsonl(path, key):
    out, dup = {}, 0
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            if line.strip():
                r = json.loads(line)
                k = key(r)
                dup += k in out
                out[k] = r
    return out, dup


def cmp_records(name, pa, pb, key):
    ra, da = jsonl(pa, key)
    rb, db = jsonl(pb, key)
    only = set(ra) ^ set(rb)
    diff = []
    fields_seen = set()
    for k in set(ra) & set(rb):
        fa = {f: v for f, v in ra[k].items() if f not in EXCLUDE}
        fb = {f: v for f, v in rb[k].items() if f not in EXCLUDE}
        fields_seen |= set(fa) | set(fb)
        d = sorted(f for f in set(fa) | set(fb) if fa.get(f, "<absent>") != fb.get(f, "<absent>"))
        if d:
            diff.append((k, d))
    print("   %-7s A %d records (%d duplicate keys), B %d (%d dup), in one only %d, different %d"
          % (name, len(ra), da, len(rb), db, len(only), len(diff)))
    for k, d in diff[:10]:
        print("      DIFFERENT %s: %s" % (k, d))
    return ra, rb, fields_seen


def console(d):
    rx = re.compile(r"^\s*(force\s*=|.*[Cc]onstant|.*constante|.*kg)", re.M)
    p = os.path.join(d, "console", "console.txt")
    if not os.path.exists(p):
        return None
    text = open(p, encoding="utf-8", errors="replace").read()
    lines = [l.strip() for l in rx.findall(text)]
    best = os.path.join(d, "console", "gp_elite_best.txt")
    return lines, (open(best, encoding="utf-8").read() if os.path.exists(best) else None)


def compare(label, a, b):
    print("== %s" % label)
    print("   A engine: %s" % open(os.path.join(a, "engine.txt")).read().strip())
    print("   B engine: %s" % open(os.path.join(b, "engine.txt")).read().strip())
    print("   B started %s ended %s" % (open(os.path.join(b, "started.txt")).read().strip(),
                                       open(os.path.join(b, "ended.txt")).read().strip()))
    nd = 0
    consts = []
    for c in CONFIGS:
        ja = json.load(open(os.path.join(a, "equiv", c + ".json")))
        jb = json.load(open(os.path.join(b, "equiv", c + ".json")))
        ja.pop("time_s"); jb.pop("time_s")
        d = sorted(k for k in set(ja) | set(jb) if ja.get(k, "<absent>") != jb.get(k, "<absent>"))
        nd += bool(d)
        if d:
            print("   equiv %s DIFFERENT %s" % (c, d))
        if "X[" not in jb["node"]:
            consts.append(c)
    print("   equiv: 13 configurations, %d different; constant models in B: %s"
          % (nd, consts or "none"))
    ra, rb, f1 = cmp_records("phase1", os.path.join(a, "phase1_defaults.jsonl"),
                             os.path.join(b, "phase1_defaults.jsonl"),
                             lambda r: (r["kind"], r["problem"], r["split"], r["seed"]))
    kinds = Counter(r["kind"] for r in rb.values())
    print("   phase1 kinds in B: %s; mse_train among the fields: %s"
          % (dict(kinds), "mse_train" in f1))
    c1 = [k for k, r in rb.items() if is_constant_text(r["expr"])]
    print("   phase1 models in B that are a constant (no variable in expr): %d; min size %d"
          % (len(c1), min(r["size"] for r in rb.values())))
    for k in c1[:5]:
        print("      constant: %s %r" % (k, rb[k]["expr"]))
    trunc = sum(1 for r in rb.values() if len(r["expr"]) >= 160)
    print("   phase1 formulas kept at the limit of 160 characters: %d of %d" % (trunc, len(rb)))
    ta, tb, f2 = cmp_records("tp", os.path.join(a, "tp.jsonl"), os.path.join(b, "tp.jsonl"),
                             lambda r: (r["arm"], r["exp"], r["n"], r["noise"], r["draw"]))
    c2 = [k for k, r in tb.items() if is_constant_text(r["expr"])]
    print("   tp: mse_train among the fields: %s; models that are a constant: %d; min size %d"
          % ("mse_train" in f2, len(c2), min(r["size"] for r in tb.values())))
    for k in c2[:5]:
        print("      constant: %s %r" % (k, tb[k]["expr"]))
    ca, cb = console(a), console(b)
    print("   console: same result lines and best formula: %s (%d lines compared)"
          % (ca == cb, len(cb[0]) if cb else -1))
    if cb:
        for l in cb[0]:
            print("      | %s" % l)


def main():
    compare("criteria C2: a1_rel2 (A) against a1_151 (B, committed)", A, B)
    if os.path.isdir(B_M1):
        compare("M1 C2: a1_rel2 (A) against /home/user/a1_151r (B, OUTSIDE the "
                "repository, not committed)", A, B_M1)
        # B against B': the criteria run against the M1 run
        compare("criteria run a1_151 (as A) against the M1 run /home/user/a1_151r (as B)",
                B, B_M1)
    else:
        print("== M1 C2: /home/user/a1_151r not found")


if __name__ == "__main__":
    main()
