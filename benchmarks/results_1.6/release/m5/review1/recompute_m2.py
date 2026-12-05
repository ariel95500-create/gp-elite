"""Review 1 of M5 (release 1.6.0): every figure of M2 the documents quote,
recomputed from the raw records with code written for this review (standard
library only; nothing of gp_elite is imported, no fit is run).

    python3 -I recompute_m2.py > recompute_m2.txt      (from this folder)

Definitions, as the scripts of the release state them (compare_m2_1.6.py,
compare_m2.py, limits_figures.py), but re-implemented here:
- exact: status == "EXACT"; structure: bool(structure);
- folds: split starts with "fold"; collapses: r2 < 0 on split "ood";
- the units audit: units_ok is True;
- the TP law: the record's "law"; the time to the first generation:
  "to_first_gen".
"""
import json
import os
from collections import Counter, defaultdict
from statistics import median

HERE = os.path.dirname(os.path.abspath(__file__))
REL = os.path.normpath(os.path.join(HERE, "..", ".."))
M2 = os.path.join(REL, "m2")
R16 = os.path.normpath(os.path.join(REL, ".."))


def load(path):
    return [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]


def key_c(r):
    return (r["kind"], r["problem"], r["split"], r["seed"])


def key_v(r):
    return (r["set"], r["eq"], r["seed"], r["cell"], r.get("draw", 0))


def key_t(r):
    return (r["arm"], r["exp"], r["n"], r["noise"], r["draw"])


A = {key_c(r): r for r in load(os.path.join(M2, "campaignR_1.5.1.jsonl"))}
B = {key_c(r): r for r in load(os.path.join(M2, "campaignR_1.6.0.jsonl"))}
VA = {key_v(r): r for r in load(os.path.join(M2, "var_1.5.1.jsonl"))}
VB = {key_v(r): r for r in load(os.path.join(M2, "var_1.6.0.jsonl"))}
TA = {key_t(r): r for r in load(os.path.join(M2, "tp_1.5.1.jsonl"))}
TB = {key_t(r): r for r in load(os.path.join(M2, "tp_1.6.0.jsonl"))}
QA = {key_t(r): r for r in load(os.path.join(M2, "tpt10_1.5.1.jsonl"))}
QB = {key_t(r): r for r in load(os.path.join(M2, "tpt10_1.6.0.jsonl"))}
COLS = {key_c(r): r for r in load(os.path.join(M2, "table_columns.jsonl"))}
BASE = {key_v(r): r for r in load(os.path.join(R16, "baseline_tf78.jsonl"))}

out = []


def say(*a):
    print(*a)


def ex(r):
    return r.get("status") == "EXACT"


def count(D, kind, pred=lambda r: True, split=None):
    return sum(1 for k, r in D.items() if k[0] == kind and (split is None or k[2] == split) and pred(r))


say("== record files")
for name, D in (("campaignR", (A, B)), ("var", (VA, VB)), ("tp", (TA, TB)), ("tpt10", (QA, QB))):
    a, b = D
    say("%-10s 1.5.1 %d, 1.6.0 %d, same keys %s, versions %s / %s" % (
        name, len(a), len(b), set(a) == set(b),
        sorted({r.get("engine_version") for r in a.values()}),
        sorted({r.get("engine_version") for r in b.values()})))
say("total fits per version: %d" % (len(A) + len(VA) + len(TA) + len(QA)))
say("crashes: %d %d" % (sum(r.get("status") == "CRASH" for r in list(A.values()) + list(VA.values())),
                        sum(r.get("status") == "CRASH" for r in list(B.values()) + list(VB.values()))))

say("\n== the table of the READMEs, the CHANGELOG, the limits, the paper")
for tag, D in (("1.5.1", A), ("1.6.0", B)):
    say("%s: F41 exact %d of %d; F41N1 structure %d; F41N10 structure %d; U41 exact %d; "
        "U41N1 structure %d; U41N10 structure %d" % (
            tag, count(D, "feyn", ex), count(D, "feyn"),
            count(D, "feyn_n1", lambda r: bool(r.get("structure"))),
            count(D, "feyn_n10", lambda r: bool(r.get("structure"))),
            count(D, "ufeyn", ex),
            count(D, "ufeyn_n1", lambda r: bool(r.get("structure"))),
            count(D, "ufeyn_n10", lambda r: bool(r.get("structure")))))
for tag, D, V in (("1.5.1", A, VA), ("1.6.0", B, VB)):
    under = [r for k, r in D.items() if k[0] in ("ufeyn", "ufeyn_n1", "ufeyn_n10", "utf", "utf_n1", "utf_n10")]
    k20u = [r for k, r in V.items() if k[3] == "k20u"]
    by = Counter(k[0] for k in D if k[0].startswith("u"))
    say("%s: models under units %d (benches %d: %s; k20u %d), passing units_ok %d" % (
        tag, len(under) + len(k20u), len(under), dict(sorted(by.items())), len(k20u),
        sum(r.get("units_ok") is True for r in under + k20u)))

say("\n== the frozen sets")
for tag, D in (("1.5.1", A), ("1.6.0", B)):
    tf = [r for k, r in D.items() if k[0] == "tf"]
    say("%s: TF78 exact %d of %d (main %d of %d, bonus %d of %d); TS14 test exact %d of %d; "
        "TF78 units %d of %d; TF78N1 %d, TF78N10 %d of 78; under units %d, %d" % (
            tag, sum(map(ex, tf)), len(tf),
            sum(ex(r) for r in tf if r.get("family") == "main"), sum(r.get("family") == "main" for r in tf),
            sum(ex(r) for r in tf if r.get("family") == "bonus"), sum(r.get("family") == "bonus" for r in tf),
            count(D, "ts", ex, "test"), count(D, "ts", split="test"),
            count(D, "utf", ex), count(D, "utf"),
            count(D, "tf_n1", lambda r: bool(r.get("structure"))),
            count(D, "tf_n10", lambda r: bool(r.get("structure"))),
            count(D, "utf_n1", lambda r: bool(r.get("structure"))),
            count(D, "utf_n10", lambda r: bool(r.get("structure")))))
    per = defaultdict(int)
    for r in tf:
        per[r["problem"]] += ex(r)
    say("   TF78 equations never exact: %d of %d" % (sum(v == 0 for v in per.values()), len(per)))

say("\n== real data")
for tag, D in (("1.5.1", A), ("1.6.0", B)):
    def folds(kind):
        return [r["r2"] for k, r in D.items() if k[0] == kind and k[2].startswith("fold")]

    def ood(kind):
        return [r["r2"] for k, r in D.items() if k[0] == kind and k[2] == "ood"]
    r6, r7 = ood("real"), ood("realraw")
    tr, trr = ood("tr"), ood("trraw")
    fe_bench = sum(r.get("formula_exact") is False for k, r in D.items() if k[0] in ("real", "realraw"))
    n_bench = sum(1 for k in D if k[0] in ("real", "realraw"))
    fe_test = sum(r.get("formula_exact") is False for k, r in D.items() if k[0] in ("tr", "trraw"))
    n_test = sum(1 for k in D if k[0] in ("tr", "trraw"))
    say("%s: R6 folds median R2 %.6f (%d folds); collapses R6 %d + R7raw %d = %d of %d; worst %.4f; "
        "TR25 folds median %.6f; collapses tr %d + trraw %d = %d of %d; formula_exact False bench %d of %d, test %d of %d"
        % (tag, median(folds("real")), len(folds("real")), sum(x < 0 for x in r6), sum(x < 0 for x in r7),
           sum(x < 0 for x in r6 + r7), len(r6 + r7), min(r6 + r7), median(folds("tr")),
           sum(x < 0 for x in tr), sum(x < 0 for x in trr), sum(x < 0 for x in tr + trr), len(tr + trr),
           fe_bench, n_bench, fe_test, n_test))

say("\n== F41 and U41: equations never exact, exact once, and equations exact at 3+ seeds that fall to 1 or none")
for kind in ("feyn", "ufeyn"):
    pa, pb = defaultdict(int), defaultdict(int)
    for k, r in A.items():
        if k[0] == kind:
            pa[k[1]] += ex(r)
    for k, r in B.items():
        if k[0] == kind:
            pb[k[1]] += ex(r)
    say("%s: never 1.5.1 %s; never 1.6.0 %s; once 1.5.1 %s; once 1.6.0 %s; fall %s" % (
        kind, sorted(p for p, n in pa.items() if n == 0), sorted(p for p, n in pb.items() if n == 0),
        sorted(p for p, n in pa.items() if n == 1), sorted(p for p, n in pb.items() if n == 1),
        sorted(p for p in pa if pa[p] >= 3 and pb[p] <= 1)))

say("\n== the fits of the benches of 1.4 whose status changes")
ch = [k for k in sorted(A) if A[k].get("status") != B[k].get("status")]
for k in ch:
    say("  %s: %s -> %s; budget %s/%s; generations %s/%s; columns %s" % (
        k, A[k].get("status"), B[k].get("status"), A[k].get("time_limit_reached"),
        B[k].get("time_limit_reached"), A[k].get("generations"), B[k].get("generations"),
        (COLS[k]["n_columns"], COLS[k]["n_one_sign"], COLS[k]["v1_can_act"])))

say("\n== where 1.6 does not act (tables of at most six columns, no budget reached in either)")
small = [k for k in A if COLS[k]["at_most_six"]]
det = [k for k in small if not A[k].get("time_limit_reached") and not B[k].get("time_limit_reached")]
diff = [k for k in det if (A[k].get("expr"), A[k].get("err"), A[k].get("formula_exact"))
        != (B[k].get("expr"), B[k].get("err"), B[k].get("formula_exact"))]
lens = [len(A[k].get("expr") or "") for k in A]
say("small %d, det %d, differ %d; longest recorded expr %d characters, %d records at 160 or more"
    % (len(small), len(det), len(diff), max(lens), sum(x >= 160 for x in lens)))
say("det by kind: %s" % dict(sorted(Counter(k[0] for k in det).items())))
say("tables with more than six columns: %d fits; V1 can act (as table_columns.py says) on %d fits; "
    "of them, with at most six columns of one sign: %d fits"
    % (sum(1 for k in A if not COLS[k]["at_most_six"]), sum(1 for k in A if COLS[k]["v1_can_act"]),
       sum(1 for k in A if COLS[k]["v1_can_act"] and COLS[k]["n_one_sign"] <= 6)))
big = sorted({(k[0], k[1], k[2][:4], COLS[k]["n_columns"], COLS[k]["n_one_sign"], COLS[k]["v1_can_act"])
              for k in A if COLS[k]["v1_can_act"] and COLS[k]["n_one_sign"] <= 6})
say("  'V1 can act' with at most six columns of one sign: %s" % big)

say("\n== TP and TPT10")
for name, X, Y in (("TP", TA, TB), ("TPT10", QA, QB)):
    same = sum(X[k].get("expr") == Y[k].get("expr") for k in X)
    for arm in ("plain", "units"):
        xa = [r for k, r in X.items() if k[0] == arm]
        xb = [r for k, r in Y.items() if k[0] == arm]
        say("%s %s: fits %d/%d, law %d/%d, median time %.3f / %.3f s (ratio %.3f)" % (
            name, arm, len(xa), len(xb), sum(r["law"] for r in xa), sum(r["law"] for r in xb),
            median(r["time"] for r in xa), median(r["time"] for r in xb),
            median(r["time"] for r in xb) / median(r["time"] for r in xa)))
    say("%s: same expr in %d of %d" % (name, same, len(X)))
tsum = lambda D: sum(r["time"] for r in D.values())
say("TP, summed fit times: 1.5.1 %.0f s, 1.6.0 %.0f s" % (tsum(TA), tsum(TB)))

say("\n== added variables (Dvar, k20u, TF78 with added variables)")
for cell in ("k5", "k10", "k20", "k20u", "tfk10", "tfk20"):
    xa = [r for k, r in VA.items() if k[3] == cell]
    xb = [r for k, r in VB.items() if k[3] == cell]
    xs = [r for k, r in BASE.items() if k[3] == cell]
    st = lambda rs, s: sum(r.get("status") == s for r in rs)
    say("%-6s fits %d/%d exact %d -> %d, near %d -> %d, uses_added %d -> %d, baseline exact %s" % (
        cell, len(xa), len(xb), st(xa, "EXACT"), st(xb, "EXACT"), st(xa, "NEAR"), st(xb, "NEAR"),
        sum(bool(r.get("uses_added")) for r in xa), sum(bool(r.get("uses_added")) for r in xb),
        st(xs, "EXACT") if xs else "-"))
for cell in ("k5", "k10", "k20", "k20u", "tfk10", "tfk20"):
    ta_ = median(r["to_first_gen"] for k, r in VA.items() if k[3] == cell)
    tb_ = median(r["to_first_gen"] for k, r in VB.items() if k[3] == cell)
    say("%-5s median time to the first generation %.4f -> %.4f s, ratio %.4f" % (cell, ta_, tb_, tb_ / ta_))
names = {r["eq"]: r["problem"] for r in VA.values() if r["set"] == "F41"}
fall = []
for c in ("k5", "k10", "k20"):
    for i in sorted(names):
        na = sum(ex(VA[("F41", i, s, c, 0)]) for s in range(5))
        nb = sum(ex(VB[("F41", i, s, c, 0)]) for s in range(5))
        if na >= 3 and nb <= 1:
            fall.append((names[i], c, na, nb))
say("equations exact at 3+ seeds in 1.5.1 falling to 1 or none in 1.6.0 (k5, k10, k20): %s" % fall)
say("k5 + k10: %d -> %d" % (sum(ex(r) for k, r in VA.items() if k[3] in ("k5", "k10")),
                            sum(ex(r) for k, r in VB.items() if k[3] in ("k5", "k10"))))
say("\n== the binomial seeds, which compare.txt does not report (plan, M2, 'Reported beside')")
say("benches of 1.4: a field naming the binomial seed in campaignR_*.jsonl: %s" % any(
    "binomial" in key for r in list(A.values()) + list(B.values()) for key in r))
for cell in ("k5", "k10", "k20", "k20u", "tfk10", "tfk20"):
    say("%-6s binomial seed placed (trace.binomial_seed): 1.5.1 %d, 1.6.0 %d" % (
        cell, sum(bool((r.get("trace") or {}).get("binomial_seed")) for k, r in VA.items() if k[3] == cell),
        sum(bool((r.get("trace") or {}).get("binomial_seed")) for k, r in VB.items() if k[3] == cell)))
say("seeds placed in TR25 and TR25raw (elementary, noise-tolerant), 1.5.1 / 1.6.0: %s" % [
    (kind, sum(bool(r.get("elementary_seed")) for k, r in D.items() if k[0] == kind),
     sum(bool(r.get("tolerant_seed")) for k, r in D.items() if k[0] == kind))
    for kind in ("tr", "trraw") for D in (A, B)])
gen_budget = lambda V, c: median(r["generations"] for k, r in V.items() if k[3] == c and r.get("time_limit_reached"))
for c in ("k5", "k10", "k20", "k20u"):
    say("%-5s median generations of the fits at their budget: 1.5.1 %s, 1.6.0 %s" % (c, gen_budget(VA, c), gen_budget(VB, c)))
