"""M2 of benchmarks/results_1.6/PLAN_RELEASE_1.6.md: campaign R of 1.6.0
paired with 1.5.1 on the benches of 1.4 (benchmarks/phase1_bench.py
run-paired), the two sets of TP paired the same way
(benchmarks/tp_diagnostic.py run-paired), and what 1.6 adds
(benchmarks/results_1.6/var_bench.py run-paired: Dvar, k20u, and TF78 with
added variables); and the criteria the plan wrote before they ran. Written
and committed before the records are read.

  python benchmarks/release_claims/compare_m2_1.6.py BENCH_1.5.1 BENCH_1.6.0 \\
         TP_1.5.1 TP_1.6.0 TPT10_1.5.1 TPT10_1.6.0 VAR_1.5.1 VAR_1.6.0 \\
         TABLE_COLUMNS BASELINE_TF78

Definitions, as in the release of 1.4 (compare_m2_1.4.py) and the campaign
of V1 (results_1.6/v1/read_campaign.py):
- an exact law: status EXACT (1 - R² below 1e-9 on the test rows);
- a structure: the record's "structure";
- a fit at its time budget: the record's "time_limit_reached";
- the columns of a table, and whether V1 can act on it: TABLE_COLUMNS
  (results_1.6/release/table_columns.py);
- the law on TP: the record's "law";
- the time to the first generation: the record's "to_first_gen";
- the units guarantee: "units_ok".
"""
import importlib.util
import json
import os
import sys
from collections import Counter
from statistics import median

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from compare_m2 import load, indicators  # noqa: E402

_spec = importlib.util.spec_from_file_location(
    "compare_m2_1_2", os.path.join(HERE, "compare_m2_1.2.py"))
_m12 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_m12)
units, SUITE = _m12.units, dict(_m12.SUITE)
SUITE.update({"tf_n1": "TF78N1", "tf_n10": "TF78N10", "utf_n1": "TF78N1 under units",
              "utf_n10": "TF78N10 under units"})
UNIT_KINDS = ("ufeyn", "ufeyn_n1", "ufeyn_n10", "utf", "utf_n1", "utf_n10")
A_NAME, B_NAME = "1.5.1", "1.6.0"


def tload(path):
    out = {}
    for line in open(path, encoding="utf-8"):
        if line.strip():
            r = json.loads(line)
            out[(r["arm"], r["exp"], r["n"], r["noise"], r["draw"])] = r
    return out


def vload(path):
    out = {}
    for line in open(path, encoding="utf-8"):
        if line.strip():
            r = json.loads(line)
            out[(r["set"], r["eq"], r["seed"], r["cell"], r.get("draw", 0))] = r
    return out


def cload(path):
    out = {}
    for line in open(path, encoding="utf-8"):
        if line.strip():
            r = json.loads(line)
            out[(r["kind"], r["problem"], r["split"], r["seed"])] = r
    return out


def crashed(r):
    return r.get("status") == "CRASH" or bool(r.get("crash"))


def per_eq_exact(D, kind):
    c = Counter()
    for k, r in D.items():
        if k[0] == kind:
            c[k[1]] += r.get("status") == "EXACT"
    return c


def fell(DA, DB, kind):
    pa, pb = per_eq_exact(DA, kind), per_eq_exact(DB, kind)
    return sorted(p for p in pa if pa[p] >= 3 and pb[p] <= 1)


def n_struct(D, kind):
    return sum(bool(r.get("structure")) for k, r in D.items() if k[0] == kind)


def tp_arm(D, arm):
    return [r for k, r in D.items() if k[0] == arm and not crashed(r)]


def tp_law(D, arm, exp=None):
    return sum(r["law"] for r in tp_arm(D, arm) if exp is None or r["exp"] == exp)


def vexact(D, cell, draw=0):
    return sum(1 for k, r in D.items() if k[3] == cell and k[4] == draw
               and r.get("status") == "EXACT")


def vfell(VA, VB, names):
    out = []
    for c in ("k5", "k10", "k20"):
        for i in sorted({k[1] for k in VA if k[0] == "F41"}):
            na = sum(1 for s in range(5) if VA.get(("F41", i, s, c, 0), {}).get("status") == "EXACT")
            nb = sum(1 for s in range(5) if VB.get(("F41", i, s, c, 0), {}).get("status") == "EXACT")
            if na >= 3 and nb <= 1:
                out.append("%s %s (%d -> %d)" % (names.get(i, i), c, na, nb))
    return out


def main(argv):
    a, b = load(argv[0]), load(argv[1])
    ta, tb = tload(argv[2]), tload(argv[3])
    qa, qb = tload(argv[4]), tload(argv[5])
    va, vb = vload(argv[6]), vload(argv[7])
    cols = cload(argv[8])
    base = vload(argv[9])
    names = {r["eq"]: r.get("problem", r["eq"])
             for r in list(va.values()) + list(vb.values()) if r.get("set") == "F41"}

    for name, x, y in (("Benches", a, b), ("TP", ta, tb), ("TPT10", qa, qb),
                       ("Added variables", va, vb)):
        print("%s: %d jobs in %s, %d in %s, the same jobs: %s; crashes %d and %d"
              % (name, len(x), A_NAME, len(y), B_NAME, set(x) == set(y),
                 sum(crashed(r) for r in x.values()), sum(crashed(r) for r in y.values())))
        print("  engines: %s; %s" % (
            sorted({(r.get("engine_version"), r.get("engine_file")) for r in x.values()}),
            sorted({(r.get("engine_version"), r.get("engine_file")) for r in y.values()})))
    print("Columns: %d jobs of the benches described, all of them: %s"
          % (len(cols), set(a) <= set(cols)))

    ia, ib = indicators(a), indicators(b)
    ua, ub = units(a), units(b)
    print("\n| indicator | %s | %s |\n|---|---|---|" % (A_NAME, B_NAME))
    for d1, d2 in ((ia, ib), (ua, ub)):
        for k in d1:
            print("| %s | %s | %s |" % (k, d1[k], d2[k]))
    for kind in ("tf_n1", "tf_n10", "utf_n1", "utf_n10"):
        print("| %s structure retrieved | %d | %d |" % (SUITE[kind], n_struct(a, kind),
                                                      n_struct(b, kind)))
    for cell in ("k5", "k10", "k20", "k20u", "tfk10", "tfk20"):
        print("| %s exact | %d | %d |" % (cell, vexact(va, cell), vexact(vb, cell)))
    u_a = [r for k, r in a.items() if k[0] in UNIT_KINDS] + [r for k, r in va.items() if k[3] == "k20u"]
    u_b = [r for k, r in b.items() if k[0] in UNIT_KINDS] + [r for k, r in vb.items() if k[3] == "k20u"]
    print("| every fit under units (the benches and k20u): passing the audit | %d of %d "
          "| %d of %d |" % (sum(r.get("units_ok") is True for r in u_a), len(u_a),
                            sum(r.get("units_ok") is True for r in u_b), len(u_b)))

    # where 1.6 does not act: the tables of at most six columns, no budget reached
    common = sorted(set(a) & set(b))
    small = [k for k in common if cols.get(k, {}).get("at_most_six")
             and not crashed(a[k]) and not crashed(b[k])]
    det = [k for k in small if not a[k].get("time_limit_reached")
           and not b[k].get("time_limit_reached")]
    differs = [k for k in det if a[k].get("expr") != b[k].get("expr")
               or a[k].get("err") != b[k].get("err")
               or a[k].get("formula_exact") != b[k].get("formula_exact")]
    print("\nWhere 1.6 does not act: %d fits of %d are on tables of at most six columns; %d "
          "of them reach no time budget in either version, of which %d differ in formula, "
          "test error or formula_exact. The same recorded formula in %d fits of %d."
          % (len(small), len(common), len(det), len(differs),
             sum(a[k].get("expr") == b[k].get("expr") for k in common), len(common)))
    for k in differs[:20]:
        print("    %s: %s | %s" % (k, (a[k].get("expr") or "")[:60], (b[k].get("expr") or "")[:60]))
    big = sorted({(k[0], k[1], cols[k]["n_columns"], cols[k]["n_one_sign"], cols[k]["v1_can_act"])
                  for k in common if k in cols and not cols[k]["at_most_six"]})
    print("  tables of more than six columns: %d (V1 can act on %d); their fits, and how "
          "many return another formula:" % (len(big), sum(t[4] for t in big)))
    for kind, prob, n, s, can in big:
        ks = [k for k in common if k[0] == kind and k[1] == prob]
        print("    %-8s %-28s %2d columns, %2d of one sign%s: %d fits, %d other formulas"
              % (kind, prob, n, s, ", V1 can act" if can else "", len(ks),
                 sum(a[k].get("expr") != b[k].get("expr") for k in ks)))

    # TP
    print("\nTP: | arm | law %s | law %s | useful | useful | median time | median time |"
          % (A_NAME, B_NAME))
    tchecks = []
    for arm in ("plain", "units"):
        xa, xb = tp_arm(ta, arm), tp_arm(tb, arm)
        la, lb = tp_law(ta, arm), tp_law(tb, arm)
        ma, mb = median(r["time"] for r in xa), median(r["time"] for r in xb)
        print("  | %s | %d | %d | %d | %d | %.1f s | %.1f s |" % (
            arm, la, lb, sum(r["useful"] for r in xa), sum(r["useful"] for r in xb), ma, mb))
        tchecks.append(("TP, %s arm: median time at most 1.5 times %s's (%.1f s, %.1f s, "
                        "ratio %.2f)" % (arm, A_NAME, ma, mb, mb / ma), mb <= 1.5 * ma))
    same_tp = [k for k in tb if k in ta and tb[k].get("expr") == ta[k].get("expr")]
    tchecks.insert(0, ("TP: the 400 models are those of %s (%d of %d the same)"
                       % (A_NAME, len(same_tp), len(tb)),
                       len(same_tp) == len(tb) == len(ta) == 400))
    for k in sorted(tb):
        if k in ta and tb[k].get("expr") != ta[k].get("expr"):
            print("    differs: %s" % (k,))

    # added variables
    tfg = lambda D, c: median(r["to_first_gen"] for k, r in D.items() if k[3] == c and k[4] == 0
                              and r.get("to_first_gen") is not None)
    a5, b5, a10, b10 = vexact(va, "k5"), vexact(vb, "k5"), vexact(va, "k10"), vexact(vb, "k10")
    a20, b20, au, bu = vexact(va, "k20"), vexact(vb, "k20"), vexact(va, "k20u"), vexact(vb, "k20u")
    uko = [k for k, r in vb.items() if k[3] == "k20u" and r.get("units_ok") is not True]
    vf = vfell(va, vb, names)
    times = [(c, tfg(va, c), tfg(vb, c)) for c in ("k5", "k10", "k20")]

    print("\nCriteria written before the run (PLAN_RELEASE_1.6.md, M2):")
    ab = lambda kk: (n_struct(a, kk), n_struct(b, kk))
    s1, s10 = ab("feyn_n1"), ab("feyn_n10")
    u1, u10 = ab("ufeyn_n1"), ab("ufeyn_n10")
    checks = [
        ("where 1.6 does not act (tables of at most six columns, no time budget reached), "
         "the formula, the test error and formula_exact are those of %s (%d fits, %d differ)"
         % (A_NAME, len(det), len(differs)), not differs),
    ] + tchecks + [
        ("F41: not more than 3 fewer exact laws than %s (%d -> %d)"
         % (A_NAME, ia["F41 exact"], ib["F41 exact"]), ib["F41 exact"] >= ia["F41 exact"] - 3),
        ("F41: no equation exact at three seeds or more falls to one or none (%s)"
         % (", ".join(fell(a, b, "feyn")) or "none"), not fell(a, b, "feyn")),
        ("F41N1: not more than 3 fewer structures than %s (%d -> %d)" % ((A_NAME,) + s1),
         s1[1] >= s1[0] - 3),
        ("F41N10: not more than 3 fewer structures than %s (%d -> %d)" % ((A_NAME,) + s10),
         s10[1] >= s10[0] - 3),
        ("R6 folds median R² not more than 0.005 below %s (%s -> %s)"
         % (A_NAME, ia["R6 folds median R²"], ib["R6 folds median R²"]),
         ib["R6 folds median R²"] >= ia["R6 folds median R²"] - 0.005),
        ("R6 + R7raw collapses out of domain not more than %s plus 2 (%d -> %d)"
         % (A_NAME, ia["R6 + R7raw out-of-domain collapses"],
            ib["R6 + R7raw out-of-domain collapses"]),
         ib["R6 + R7raw out-of-domain collapses"]
         <= ia["R6 + R7raw out-of-domain collapses"] + 2),
        ("U41: not more than 3 fewer exact laws than %s (%d -> %d)"
         % (A_NAME, ua["U41 exact"], ub["U41 exact"]), ub["U41 exact"] >= ua["U41 exact"] - 3),
        ("U41: no equation exact at three seeds or more falls to one or none (%s)"
         % (", ".join(fell(a, b, "ufeyn")) or "none"), not fell(a, b, "ufeyn")),
        ("U41N1: not more than 3 fewer structures than %s (%d -> %d)" % ((A_NAME,) + u1),
         u1[1] >= u1[0] - 3),
        ("U41N10: not more than 3 fewer structures than %s (%d -> %d)" % ((A_NAME,) + u10),
         u10[1] >= u10[0] - 3),
        ("every model returned under units passes check_dimensions, k20u included "
         "(%d of %d)" % (sum(r.get("units_ok") is True for r in u_b), len(u_b)),
         all(r.get("units_ok") is True for r in u_b)),
        ("k20: at least 20 more exact laws than %s (%d -> %d of 205)" % (A_NAME, a20, b20),
         b20 >= a20 + 20),
        ("k5 + k10: at least 10 more exact laws than %s (%d -> %d of 410), neither cell "
         "below %s minus 3 (k5 %d -> %d, k10 %d -> %d)"
         % (A_NAME, a5 + a10, b5 + b10, A_NAME, a5, b5, a10, b10),
         b5 + b10 >= a5 + a10 + 10 and b5 >= a5 - 3 and b10 >= a10 - 3),
        ("no equation exact at three seeds or more in %s, in k5, k10 or k20, falls to one "
         "or none (%s)" % (A_NAME, ", ".join(vf) or "none"), not vf),
        ("k20u: not fewer exact laws than %s minus 3 (%d -> %d of 205), and every model "
         "passes check_dimensions (%d fail)" % (A_NAME, au, bu, len(uko)),
         bu >= au - 3 and not uko),
        ("Dvar: the median time to the first generation at most twice %s's in each cell (%s)"
         % (A_NAME, "; ".join("%s %.3f s -> %.3f s" % t for t in times)),
         all(tb_ <= 2 * ta_ for _c, ta_, tb_ in times)),
    ]
    for name, ok in checks:
        print("  [%s] %s" % ("met" if ok else "NOT MET", name))
    print("ALL MET" if all(ok for _, ok in checks) else "A CRITERION IS NOT MET")

    print("\nReported, deciding nothing:")
    print("  by suite (%s -> %s): fits, status changed, exact, structure, seeds placed, "
          "formula_exact False, budget reached:" % (A_NAME, B_NAME))
    by = {}
    for k in common:
        s = SUITE.get(k[0], k[0])
        d = by.setdefault(s, Counter())
        d["fits"] += 1
        d["status changed"] += a[k].get("status") != b[k].get("status")
        for tag, r in ((A_NAME, a[k]), (B_NAME, b[k])):
            d["exact " + tag] += r.get("status") == "EXACT"
            d["structure " + tag] += bool(r.get("structure"))
            d["elementary seeds " + tag] += bool(r.get("elementary_seed"))
            d["tolerant seeds " + tag] += bool(r.get("tolerant_seed"))
            d["formula_exact False " + tag] += r.get("formula_exact") is False
            d["budget reached " + tag] += bool(r.get("time_limit_reached"))
    for s, d in sorted(by.items()):
        print("    %s: %s" % (s, dict(d)))
    print("  added variables, by cell: exact, near, elementary and tolerant seeds placed, "
          "formulas taking in an added variable (%s -> %s):" % (A_NAME, B_NAME))
    for c in ("k5", "k10", "k20", "k20u", "tfk10", "tfk20"):
        xa = [r for k, r in va.items() if k[3] == c]
        xb = [r for k, r in vb.items() if k[3] == c]
        st = lambda rs, s: sum(r.get("status") == s for r in rs)
        sd = lambda rs, f: sum(bool(r.get(f)) for r in rs)
        print("    %-6s exact %d -> %d, near %d -> %d, elementary %d -> %d, tolerant %d -> %d, "
              "added variable %d -> %d" % (c, st(xa, "EXACT"), st(xb, "EXACT"), st(xa, "NEAR"),
                                           st(xb, "NEAR"), sd(xa, "elementary_seed"),
                                           sd(xb, "elementary_seed"), sd(xa, "tolerant_seed"),
                                           sd(xb, "tolerant_seed"), sd(xa, "uses_added"),
                                           sd(xb, "uses_added")))
    print("  exact laws by equation where they differ (seeds of 5; k5, k10, k20, k20u):")
    for i in sorted({k[1] for k in va if k[0] == "F41"}):
        row = []
        for c in ("k5", "k10", "k20", "k20u"):
            na = sum(1 for s in range(5) if va.get(("F41", i, s, c, 0), {}).get("status") == "EXACT")
            nb = sum(1 for s in range(5) if vb.get(("F41", i, s, c, 0), {}).get("status") == "EXACT")
            if na != nb:
                row.append("%s %d -> %d" % (c, na, nb))
        if row:
            print("    %-10s %s" % (names.get(i, i), "; ".join(row)))
    print("  TP, the law by experiment and arm, %s -> %s:" % (A_NAME, B_NAME))
    for e in sorted({k[1] for k in ta}):
        print("    %-16s plain %d -> %d   units %d -> %d" % (
            e, tp_law(ta, "plain", e), tp_law(tb, "plain", e),
            tp_law(ta, "units", e), tp_law(tb, "units", e)))

    print("\nThe frozen test sets, published as measured, deciding nothing:")
    print("  TF78 exact %d -> %d; TS14 test exact %d -> %d; TR25 folds median R² %s -> %s; "
          "TF78 under units exact %d -> %d" % (
              ia["TF78 exact"], ib["TF78 exact"], ia["TS14 test exact"],
              ib["TS14 test exact"], ia["TR25 folds median R²"], ib["TR25 folds median R²"],
              ua["TF78 under units exact"], ub["TF78 under units exact"]))
    print("  TF78N, the structure: " + "; ".join(
        "%s %d -> %d of %d" % (SUITE[kind], n_struct(a, kind), n_struct(b, kind),
                               sum(1 for k in a if k[0] == kind))
        for kind in ("tf_n1", "tf_n10", "utf_n1", "utf_n10")))
    print("  TF78 with added variables, exact of 78: " + "; ".join(
        "%s %d -> %d (the baseline of 1.5.1 in step 1: %d)" % (
            c, vexact(va, c), vexact(vb, c), vexact(base, c)) for c in ("tfk10", "tfk20")))
    same_q = sum(qb[k].get("expr") == qa[k].get("expr") for k in qb if k in qa)
    print("  TPT10: the models of %s in %d fits of %d" % (A_NAME, same_q, len(qb)))
    print("  TPT10: | arm | law %s | law %s | useful | useful |" % (A_NAME, B_NAME))
    for arm in ("plain", "units"):
        xa, xb = tp_arm(qa, arm), tp_arm(qb, arm)
        print("    | %s | %d | %d | %d | %d |" % (arm, tp_law(qa, arm), tp_law(qb, arm),
                                                 sum(r["useful"] for r in xa),
                                                 sum(r["useful"] for r in xb)))


if __name__ == "__main__":
    main(sys.argv[1:])
