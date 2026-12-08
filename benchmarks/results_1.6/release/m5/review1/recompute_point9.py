"""Review 1 of M5 (release 1.6.0): the figures of point 9 of the limits, the
README, the CHANGELOG and the release README, recomputed from the raw
records with code written for this review (standard library only; nothing
of gp_elite is imported, no fit is run).

Definitions as point9.py states them (those of the size study): exact is
status EXACT; at the first generation is exact with generations <= 1; a
formula takes in an added variable when uses_added is true.

    python3 -I recompute_point9.py > recompute_point9.txt   (from this folder)
"""
import json
import os
from statistics import median

HERE = os.path.dirname(os.path.abspath(__file__))
REL = os.path.normpath(os.path.join(HERE, "..", ".."))
SIZE = os.path.normpath(os.path.join(REL, "..", "..", "results_1.5", "size", "campaign.jsonl"))


def load(path):
    return [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]


def cell(recs, name):
    out = {}
    for r in recs:
        if r.get("cell") == name and r.get("set", "F41") == "F41" and r.get("draw", 0) == 0:
            k = (r["problem"], r["seed"])
            assert k not in out, (name, k)
            out[k] = r
    return out


def exact(c):
    return {k for k, r in c.items() if r.get("status") == "EXACT"}


def first(c):
    return {k for k, r in c.items() if r.get("status") == "EXACT" and r.get("generations", 99) <= 1}


size = load(SIZE)
a = load(os.path.join(REL, "m2", "var_1.5.1.jsonl"))
b = load(os.path.join(REL, "m2", "var_1.6.0.jsonl"))
t10 = load(os.path.join(REL, "m3", "var_k20_10T_1.6.0.jsonl"))
print("size study records: %d; versions %s" % (len(size), sorted({r.get("engine_version") for r in size})))
S = {n: cell(size, n) for n in ("r1000", "k5", "k10", "k20", "k20_10T")}
A = {n: cell(a, n) for n in ("k5", "k10", "k20", "k20u")}
B = {n: cell(b, n) for n in ("k5", "k10", "k20", "k20u")}
B["k20_10T"] = cell(t10, "k20_10T")
ref = first(S["r1000"])
print("r1000 (size study, 1.4.0): fits %d, exact %d, at the first generation %d" % (
    len(S["r1000"]), len(exact(S["r1000"])), len(ref)))
for who, C in (("size 1.4.0", S), ("M2 1.5.1", A), ("M2/M3 1.6.0", B)):
    for n, c in C.items():
        if n == "r1000":
            continue
        e, f = exact(c), first(c)
        print("%-12s %-8s fits %d exact %d first %d after %d uses_added %d; first == r1000's: %s (%d of them in r1000's)"
              % (who, n, len(c), len(e), len(f), len(e) - len(f),
                 sum(bool(r.get("uses_added")) for r in c.values()), f == ref, len(f & ref)))

r0, t, x = exact(S["r1000"]), exact(B["k20"]), exact(B["k20_10T"])
print("\n20 added, 1.6.0: exact at r1000 not at T: %d; at T not at r1000: %d; of r1000's lost at T, how many "
      "were found after the first generation at r1000: %d" % (
          len(r0 - t), len(t - r0), len((r0 - t) - first(S["r1000"]))))
print("at 10T: exact %d; first %d (== r1000's first: %s); after %d" % (
    len(x), len(first(B["k20_10T"])), first(B["k20_10T"]) == ref, len(x) - len(first(B["k20_10T"]))))
print("k20_10T fits at the budget: %d, median generations of those %s; k20 (T) fits at the budget %d, median "
      "generations %s" % (
          sum(bool(r.get("time_limit_reached")) for r in B["k20_10T"].values()),
          median(r["generations"] for r in B["k20_10T"].values() if r.get("time_limit_reached")),
          sum(bool(r.get("time_limit_reached")) for r in B["k20"].values()),
          median(r["generations"] for r in B["k20"].values() if r.get("time_limit_reached"))))
s10 = S["k20_10T"]
print("size study k20_10T (1.4.0): fits at the budget %d, median generations %s; k20: %d, %s" % (
    sum(bool(r.get("time_limit_reached")) for r in s10.values()),
    median(r["generations"] for r in s10.values() if r.get("time_limit_reached")),
    sum(bool(r.get("time_limit_reached")) for r in S["k20"].values()),
    median(r["generations"] for r in S["k20"].values() if r.get("time_limit_reached"))))
# the claim of the README: the seeds place, with 20 added, "all 150" against 100 for 1.5.1
print("\nseeds at the first generation with 20 added: 1.5.1 %d, 1.6.0 %d" % (len(first(A["k20"])), len(first(B["k20"]))))
# formulas taking in an added variable among the EXACT ones, and among the others
for who, C in (("1.5.1", A), ("1.6.0", B)):
    for n in ("k20",):
        c = C[n]
        print("%s %s: uses_added among exact %d, among others %d" % (
            who, n, sum(bool(r.get("uses_added")) for k, r in c.items() if k in exact(c)),
            sum(bool(r.get("uses_added")) for k, r in c.items() if k not in exact(c))))
c = B["k20_10T"]
print("1.6.0 k20_10T: uses_added among exact %d, among others %d" % (
    sum(bool(r.get("uses_added")) for k, r in c.items() if k in exact(c)),
    sum(bool(r.get("uses_added")) for k, r in c.items() if k not in exact(c))))
