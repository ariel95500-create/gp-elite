"""Review 2 of 1.6.0: the figures of M2 and M3 recomputed from the raw
records, read-only, without the project's comparison scripts.

    cd /tmp/review2 && /venv16r/bin/python -I <this file> <repository> > recompute_m2_m3.txt

Definitions (from the docstrings of compare_m2_1.6.py and point9.py, which
the documents cite): exact = status EXACT; structure = the record's
"structure"; at the first generation = exact and generations <= 1; budget
reached = time_limit_reached; units audit = units_ok is True.
"""
import json
import os
import sys
from collections import Counter, defaultdict
from statistics import median

G = sys.argv[1]
R = os.path.join(G, "benchmarks", "results_1.6", "release")


def load(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


def keyed(recs, key):
    d = {}
    for r in recs:
        k = key(r)
        assert k not in d, k
        d[k] = r
    return d


ck = lambda r: (r["kind"], r["problem"], r["split"], r["seed"])
A = keyed(load(os.path.join(R, "m2", "campaignR_1.5.1.jsonl")), ck)
B = keyed(load(os.path.join(R, "m2", "campaignR_1.6.0.jsonl")), ck)
print("benches: %d and %d records, same keys %s, crashes %d and %d" % (
    len(A), len(B), set(A) == set(B),
    sum(r.get("status") == "CRASH" for r in A.values()),
    sum(r.get("status") == "CRASH" for r in B.values())))
print("engines:", sorted({r.get("engine_version") for r in A.values()}),
      sorted({r.get("engine_version") for r in B.values()}))

EX = lambda r: r.get("status") == "EXACT"
ST = lambda r: bool(r.get("structure"))


def n(D, kinds, f, split=None):
    kinds = (kinds,) if isinstance(kinds, str) else kinds
    return sum(1 for k, r in D.items() if k[0] in kinds and f(r)
               and (split is None or k[2] == split))


print("\n| figure | 1.5.1 | 1.6.0 |")
for kind, lab in (("feyn", "F41 exact"), ("ufeyn", "U41 exact"), ("tf", "TF78 exact"),
                  ("utf", "TF78 under units exact")):
    print("| %s | %d | %d |" % (lab, n(A, kind, EX), n(B, kind, EX)))
for kind in ("feyn_n1", "feyn_n10", "ufeyn_n1", "ufeyn_n10", "tf_n1", "tf_n10",
             "utf_n1", "utf_n10"):
    print("| %s structure | %d | %d |" % (kind, n(A, kind, ST), n(B, kind, ST)))
print("| TS14 exact on test rows (of %d) | %d | %d |" % (
    n(A, "ts", lambda r: True, "test"), n(A, "ts", EX, "test"), n(B, "ts", EX, "test")))
bonus = lambda p: p.startswith("feynman_test")
for lab, f in (("main", lambda p: not bonus(p)), ("bonus", bonus)):
    na = sum(1 for k, r in A.items() if k[0] == "tf" and f(k[1]) and EX(r))
    nb = sum(1 for k, r in B.items() if k[0] == "tf" and f(k[1]) and EX(r))
    tot = sum(1 for k in A if k[0] == "tf" and f(k[1]))
    print("| TF78 %s exact (of %d) | %d | %d |" % (lab, tot, na, nb))


def never(D, kind):
    per = Counter()
    for k, r in D.items():
        if k[0] == kind:
            per[k[1]] += EX(r)
    return sorted(p for p, c in per.items() if c == 0), len(per)


for kind in ("feyn", "ufeyn", "tf"):
    (na, ta), (nb, tb) = never(A, kind), never(B, kind)
    print("| %s equations never exact (of %d) | %d | %d | same set: %s" % (
        kind, ta, len(na), len(nb), na == nb))
    if kind == "feyn":
        print("    ", na)


def r2s(D, kind, ood):
    return [r["r2"] for k, r in D.items() if k[0] == kind and (k[2] == "ood") == ood]


for kind, lab in (("real", "R6"), ("realraw", "R7raw"), ("tr", "TR25"), ("trraw", "TR25raw")):
    for D, v in ((A, "1.5.1"), (B, "1.6.0")):
        f, o = r2s(D, kind, False), r2s(D, kind, True)
        print("  %s %s: folds %d median R2 %.4f; ood %d collapses %d worst %.4g" % (
            lab, v, len(f), median(f), len(o), sum(x < 0 for x in o), min(o)))
for kinds, lab in ((("real", "realraw"), "real data of the bench (130)"),
                   (("tr", "trraw"), "real data of the test set (500)")):
    print("| formula_exact False, %s | %d | %d | (fits %d)" % (
        lab, n(A, kinds, lambda r: r.get("formula_exact") is False),
        n(B, kinds, lambda r: r.get("formula_exact") is False), n(A, kinds, lambda r: True)))

UK = ("ufeyn", "ufeyn_n1", "ufeyn_n10", "utf", "utf_n1", "utf_n10")
print("| under units in the benches: fits, units_ok | %d, %d | %d, %d |" % (
    n(A, UK, lambda r: True), n(A, UK, lambda r: r.get("units_ok") is True),
    n(B, UK, lambda r: True), n(B, UK, lambda r: r.get("units_ok") is True)))

# status changes
print("\nfits whose status changes (benches):")
for k in sorted(A):
    if A[k].get("status") != B[k].get("status"):
        print("  ", k, A[k]["status"], "->", B[k]["status"], "budget",
              A[k].get("time_limit_reached"), B[k].get("time_limit_reached"))

# identity where 1.6 does not act
cols = keyed(load(os.path.join(R, "m2", "table_columns.jsonl")), ck)
small = [k for k in A if cols[k]["n_columns"] <= 6]
nob = [k for k in small if not A[k].get("time_limit_reached") and not B[k].get("time_limit_reached")]
diff = [k for k in nob if (A[k].get("expr"), A[k].get("err"), A[k].get("formula_exact"))
        != (B[k].get("expr"), B[k].get("err"), B[k].get("formula_exact"))]
print("\nidentity: %d fits on tables of at most six columns; %d reach no budget in either; %d differ"
      % (len(small), len(nob), len(diff)))
sixsign = [k for k in A if cols[k]["n_one_sign"] <= 6]
nob6 = [k for k in sixsign if not A[k].get("time_limit_reached") and not B[k].get("time_limit_reached")]
diff6 = [k for k in nob6 if (A[k].get("expr"), A[k].get("err"), A[k].get("formula_exact"))
         != (B[k].get("expr"), B[k].get("err"), B[k].get("formula_exact"))]
print("  (with at most six columns of one sign instead: %d fits, %d reach no budget, %d differ)"
      % (len(sixsign), len(nob6), len(diff6)))
more = sorted({(k[0], k[1], k[2]) for k in A if cols[k]["n_columns"] > 6})
act = sorted({(k[0], k[1], k[2]) for k in A if cols[k]["n_one_sign"] > 6})
print("  tables of more than six columns: %d; of more than six columns of one sign: %d"
      % (len(more), len(act)))

# TP and TPT10
tk = lambda r: (r["arm"], r["exp"], r["n"], r["noise"], r["draw"])
for name in ("tp", "tpt10"):
    a = keyed(load(os.path.join(R, "m2", "%s_1.5.1.jsonl" % name)), tk)
    b = keyed(load(os.path.join(R, "m2", "%s_1.6.0.jsonl" % name)), tk)
    same = sum(1 for k in a if all(a[k].get(f) == b[k].get(f) for f in
                                   ("expr", "front", "law", "useful", "err_law", "err_train",
                                    "err_grid", "size", "generations")))
    print("\n%s: %d and %d fits; the same expr/front/law/useful/errors/size/generations in %d"
          % (name, len(a), len(b), same))
    for arm in sorted({k[0] for k in a}):
        la = sum(r["law"] for k, r in a.items() if k[0] == arm)
        lb = sum(r["law"] for k, r in b.items() if k[0] == arm)
        ua = sum(bool(r["useful"]) for k, r in a.items() if k[0] == arm)
        ub = sum(bool(r["useful"]) for k, r in b.items() if k[0] == arm)
        ta = median(r["time"] for k, r in a.items() if k[0] == arm)
        tb = median(r["time"] for k, r in b.items() if k[0] == arm)
        nn = sum(1 for k in a if k[0] == arm)
        print("  arm %s (%d fits): law %d -> %d, useful %d -> %d, median time %.2f -> %.2f s"
              % (arm, nn, la, lb, ua, ub, ta, tb))

# added variables
vk = lambda r: (r["set"], r["eq"], r["seed"], r["cell"], r.get("draw", 0))
VA = keyed(load(os.path.join(R, "m2", "var_1.5.1.jsonl")), vk)
VB = keyed(load(os.path.join(R, "m2", "var_1.6.0.jsonl")), vk)
print("\nadded variables: %d and %d records, same keys %s, crashes %d %d" % (
    len(VA), len(VB), set(VA) == set(VB),
    sum(r.get("status") == "CRASH" for r in VA.values()),
    sum(r.get("status") == "CRASH" for r in VB.values())))
first = lambda r: EX(r) and r.get("generations", 99) <= 1
binom = lambda r: bool((r.get("trace") or {}).get("binomial_seed"))
for cell in ("k5", "k10", "k20", "k20u", "tfk10", "tfk20"):
    row = []
    for V in (VA, VB):
        rs = [r for k, r in V.items() if k[3] == cell]
        tfg = [r["to_first_gen"] for r in rs if r.get("to_first_gen") is not None]
        row.append("fits %d exact %d first %d near %d added %d binomial %d elem %d tol %d "
                   "units_ok %s med_first_gen %.3f" % (
                       len(rs), sum(map(EX, rs)), sum(map(first, rs)),
                       sum(r.get("status") == "NEAR" for r in rs),
                       sum(bool(r.get("uses_added")) for r in rs), sum(map(binom, rs)),
                       sum(bool(r.get("elementary_seed")) for r in rs),
                       sum(bool(r.get("tolerant_seed")) for r in rs),
                       ("%d/%d" % (sum(r.get("units_ok") is True for r in rs), len(rs)))
                       if cell == "k20u" else "-", median(tfg) if tfg else float("nan")))
    print("  %-6s 1.5.1: %s\n         1.6.0: %s" % (cell, row[0], row[1]))
for cell in ("k5", "k10", "k20"):
    ta = median(r["to_first_gen"] for k, r in VA.items() if k[3] == cell)
    tb = median(r["to_first_gen"] for k, r in VB.items() if k[3] == cell)
    print("  %s: median time to the first generation %.3f -> %.3f s, ratio %.3f" % (cell, ta, tb, tb / ta))


def per_eq(V, cell):
    c = Counter()
    for k, r in V.items():
        if k[0] == "F41" and k[3] == cell:
            c[r.get("problem", k[1])] += EX(r)
    return c


for cell in ("k5", "k10", "k20", "k20u"):
    pa, pb = per_eq(VA, cell), per_eq(VB, cell)
    fell = [p for p in pa if pa[p] >= 3 and pb[p] <= 1]
    print("  %s: equations exact at 3 seeds or more in 1.5.1 falling to 1 or none in 1.6.0: %s"
          % (cell, fell))

# M3 and point 9
T10 = load(os.path.join(R, "m3", "var_k20_10T_1.6.0.jsonl"))
T10 = {(r["problem"], r["seed"]): r for r in T10 if r["cell"] == "k20_10T"}
SZ = load(os.path.join(G, "benchmarks", "results_1.5", "size", "campaign.jsonl"))
r1000 = {(r["problem"], r["seed"]): r for r in SZ if r["cell"] == "r1000"}
ref_first = {k for k, r in r1000.items() if first(r)}
ref_exact = {k for k, r in r1000.items() if EX(r)}
print("\nM3 k20_10T: %d fits, crashes %d, exact %d, first %d, after %d, added %d, budget %s"
      % (len(T10), sum(r.get("status") == "CRASH" for r in T10.values()),
         sum(map(EX, T10.values())), sum(map(first, T10.values())),
         sum(EX(r) and not first(r) for r in T10.values()),
         sum(bool(r.get("uses_added")) for r in T10.values()),
         sorted({r.get("time_limit") for r in T10.values()})))
print("  r1000 of the size study (1.4.0): exact %d, first %d" % (len(ref_exact), len(ref_first)))
m2k20 = {(r["problem"], r["seed"]): r for k, r in VB.items() if k[0] == "F41" and k[3] == "k20"}
for lab, D in (("1.6.0 k20 (M2)", m2k20), ("1.6.0 k20_10T (M3)", T10)):
    fs = {k for k, r in D.items() if first(r)}
    print("  %s: first-generation set equal to r1000's: %s (%d, %d in common)"
          % (lab, fs == ref_first, len(fs), len(fs & ref_first)))
lost = ref_exact - {k for k, r in m2k20.items() if EX(r)}
print("  exact at r1000 and not in k20 of 1.6.0: %d, all found after the first generation at r1000: %s"
      % (len(lost), all(not first(r1000[k]) for k in lost)))
# F41 of M2 against r1000 of the size study (seeds at the first generation)
f41 = {(r["problem"], r["seed"]): r for k, r in B.items() if k[0] == "feyn"}
print("  F41 of M2 (1.6.0): exact at the first generation %d" % sum(map(first, f41.values())))
