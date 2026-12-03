"""The reading of the campaign of V1 and of its confirmation (../PLAN.md,
"Campaign V1 (decides)"), written before the campaign runs. A is 1.5.1 from
PyPI, B the candidate; the records are those of ../var_bench.py run-paired
(Dvar and k20u) and of ../../phase1_bench.py run-paired (Dreal: the kinds real
and realraw).

    python3 -I read_campaign.py campaign dvar_A.jsonl dvar_B.jsonl dreal_A.jsonl dreal_B.jsonl
    python3 -I read_campaign.py confirmation conf_A.jsonl conf_B.jsonl

Definitions, as in the campaigns of 1.4: an exact law is a fit with status
EXACT (1 - R² below 1e-9 on the test rows); the folds of R6 are the fits of
the kind real on the splits fold0 to fold4, and their test R²; a collapse out
of domain is a fit of R6 or R7raw on the split ood whose test R² is
negative; the units guarantee is units_ok in the records of k20u; the time is
the record's to_first_gen, from the start of the fit to its first
generation. A crash counts as a fit that is not exact.
"""
import json
import sys
from collections import Counter
from statistics import median

sys.path.insert(0, "/home/user/gp-elite/benchmarks")


def load(path, key):
    out = {}
    for line in open(path):
        if line.strip():
            r = json.loads(line)
            out[key(r)] = r
    return out


def vkey(r):
    return (r["set"], r["eq"], r["seed"], r["cell"], r.get("draw", 0))


def pkey(r):
    return (r["kind"], r["problem"], r["split"], r["seed"])


def exact(D, cell, draw=None):
    return sum(1 for k, r in D.items() if k[3] == cell and (draw is None or k[4] == draw)
               and r.get("status") == "EXACT")


def campaign(pa, pb, ra, rb):
    import feynman_bench as F
    A, B = load(pa, vkey), load(pb, vkey)
    RA, RB = load(ra, pkey), load(rb, pkey)
    checks = []
    print("Dvar and k20u: %d records in A, %d in B; Dreal: %d and %d" % (
        len(A), len(B), len(RA), len(RB)))
    print("crashes: A %d, B %d; Dreal A %d, B %d" % (
        sum(r.get("status") == "CRASH" for r in A.values()),
        sum(r.get("status") == "CRASH" for r in B.values()),
        sum(r.get("status") == "CRASH" for r in RA.values()),
        sum(r.get("status") == "CRASH" for r in RB.values())))
    print("engines: A %s, B %s" % (sorted({r.get("engine_file") for r in A.values()}),
                                   sorted({r.get("engine_file") for r in B.values()})))
    # 1. 20 added variables
    ea, eb = exact(A, "k20"), exact(B, "k20")
    checks.append(("1. k20: B has at least 20 more exact laws than A (%d, %d of 205)"
                   % (ea, eb), eb >= ea + 20))
    # 2. 5 and 10 added variables
    a5, b5, a10, b10 = exact(A, "k5"), exact(B, "k5"), exact(A, "k10"), exact(B, "k10")
    checks.append(("2. k5 and k10 together: at least 10 more in B (%d, %d of 410), and "
                   "neither fewer than A minus 3 (k5 %d, %d; k10 %d, %d)"
                   % (a5 + a10, b5 + b10, a5, b5, a10, b10),
                   b5 + b10 >= a5 + a10 + 10 and b5 >= a5 - 3 and b10 >= a10 - 3))
    # 3. no equation lost
    fell = []
    for c in ("k5", "k10", "k20"):
        for i in range(41):
            na = sum(1 for s in range(5) if A.get(("F41", i, s, c, 0), {}).get("status") == "EXACT")
            nb = sum(1 for s in range(5) if B.get(("F41", i, s, c, 0), {}).get("status") == "EXACT")
            if na >= 3 and nb <= 1:
                fell.append("%s %s (%d -> %d)" % (F.PROBS[i][0], c, na, nb))
    checks.append(("3. no equation exact at three seeds or more in A, in k5, k10 or k20, "
                   "falls to one seed or none in B (%s)" % (", ".join(fell) or "none"),
                   not fell))
    # 4. under units
    ua, ub = exact(A, "k20u"), exact(B, "k20u")
    uko = [k for k, r in B.items() if k[3] == "k20u" and r.get("units_ok") is not True]
    checks.append(("4. k20u: B no fewer exact laws than A minus 3 (%d, %d of 205), and "
                   "every model of B passes check_dimensions (%d fail)" % (ua, ub, len(uko)),
                   ub >= ua - 3 and not uko))
    # 5. real data
    folds = lambda D: [r["r2"] for k, r in D.items()
                       if k[0] == "real" and k[2].startswith("fold")]
    ma, mb = median(folds(RA)), median(folds(RB))
    coll = lambda D: [r for k, r in D.items() if k[0] in ("real", "realraw") and k[2] == "ood"]
    ca = sum(r["r2"] < 0 for r in coll(RA))
    cb = sum(r["r2"] < 0 for r in coll(RB))
    checks.append(("5. R6 folds, median test R²: B not more than 0.005 below A (%.4f, %.4f; "
                   "%d fits); R6 + R7raw, collapses out of domain: B not more than A + 2 "
                   "(%d, %d of %d)" % (ma, mb, len(folds(RB)), ca, cb, len(coll(RB))),
                   mb >= ma - 0.005 and cb <= ca + 2))
    # 6. time
    ok6, parts = True, []
    for c in ("k5", "k10", "k20"):
        ta = median(r["to_first_gen"] for k, r in A.items() if k[3] == c and r.get("to_first_gen") is not None)
        tb = median(r["to_first_gen"] for k, r in B.items() if k[3] == c and r.get("to_first_gen") is not None)
        parts.append("%s %.3f s, %.3f s" % (c, ta, tb))
        ok6 = ok6 and tb <= 2 * ta
    checks.append(("6. median time to the first generation of B at most twice A's in each "
                   "cell of Dvar (%s)" % "; ".join(parts), ok6))
    print()
    for text, ok in checks:
        print("%s  %s" % ("HOLDS " if ok else "FAILS ", text))
    print("\nV1 is %s." % ("ADOPTED: all six hold" if all(ok for _t, ok in checks)
                           else "NOT ADOPTED: %s fail" % ", ".join(
                               t.split(".")[0] for t, ok in checks if not ok)))
    beside(A, B, RA, RB)


def beside(A, B, RA, RB):
    import feynman_bench as F
    print("\nBeside, deciding nothing:")
    print("| cell | exact A | exact B | near A | near B | elementary seed A | B | "
          "tolerant seed A | B | uses an added variable A | B | median generations "
          "(budget reached) A | B |")
    for c in ("k5", "k10", "k20", "k20u"):
        a = [r for k, r in A.items() if k[3] == c]
        b = [r for k, r in B.items() if k[3] == c]
        st = lambda rs, s: sum(r.get("status") == s for r in rs)
        sd = lambda rs, f: sum(bool(r.get(f)) for r in rs)
        g = lambda rs: median([r["generations"] for r in rs if r.get("time_limit_reached")] or [0])
        print("| %s | %d | %d | %d | %d | %d | %d | %d | %d | %d | %d | %s | %s |" % (
            c, st(a, "EXACT"), st(b, "EXACT"), st(a, "NEAR"), st(b, "NEAR"),
            sd(a, "elementary_seed"), sd(b, "elementary_seed"),
            sd(a, "tolerant_seed"), sd(b, "tolerant_seed"),
            sd(a, "uses_added"), sd(b, "uses_added"), g(a), g(b)))
    print("\nExact laws by equation (seeds of 5), A -> B, where they differ:")
    for i in range(41):
        row = []
        for c in ("k5", "k10", "k20", "k20u"):
            na = sum(1 for s in range(5) if A.get(("F41", i, s, c, 0), {}).get("status") == "EXACT")
            nb = sum(1 for s in range(5) if B.get(("F41", i, s, c, 0), {}).get("status") == "EXACT")
            if na != nb:
                row.append("%s %d -> %d" % (c, na, nb))
        if row:
            print("   %-10s %s" % (F.PROBS[i][0], "; ".join(row)))


def confirmation(pa, pb):
    A, B = load(pa, vkey), load(pb, vkey)
    ea = {c: exact(A, c) for c in ("k10", "k20")}
    eb = {c: exact(B, c) for c in ("k10", "k20")}
    n = len(B)
    print("confirmation: %d records in A, %d in B; draws %s" % (
        len(A), n, sorted({k[4] for k in B})))
    ok = (sum(eb.values()) >= sum(ea.values()) + 15
          and all(eb[c] >= ea[c] - 3 for c in ea))
    print("%s  B has at least 15 more exact laws than A over the %d fits (%d, %d), and no "
          "fewer than A minus 3 in each cell (k10 %d, %d; k20 %d, %d)" % (
              "HOLDS " if ok else "FAILS ", n, sum(ea.values()), sum(eb.values()),
              ea["k10"], eb["k10"], ea["k20"], eb["k20"]))
    print("\nV1 is %s." % ("KEPT" if ok else "NOT KEPT"))
    for d in sorted({k[4] for k in B}):
        print("   draw %d: k10 %d, %d; k20 %d, %d" % (
            d, exact(A, "k10", d), exact(B, "k10", d), exact(A, "k20", d), exact(B, "k20", d)))


if __name__ == "__main__":
    if sys.argv[1] == "campaign":
        campaign(*sys.argv[2:6])
    elif sys.argv[1] == "confirmation":
        confirmation(*sys.argv[2:4])
