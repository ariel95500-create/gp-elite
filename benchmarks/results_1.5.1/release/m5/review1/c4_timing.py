"""M5 review 1: recompute C4 (criteria) and M1-C4 from their timing records.

Read-only: reads the JSONL records only; imports nothing of gp_elite.
    PYTHONDONTWRITEBYTECODE=1 python3 c4_timing.py > c4_timing.txt
"""
import json
import os
import statistics

R = "/home/user/gp-elite/benchmarks/results_1.5.1"
FILES = {
    "criteria C4 (c4_a3_timing.jsonl)": os.path.join(R, "c4_a3_timing.jsonl"),
    "M1 C4 (release/M1_C4_timing.jsonl)": os.path.join(R, "release", "M1_C4_timing.jsonl"),
    "1.5 A3 (results_1.5/split/a3_timing.jsonl), for reference":
        "/home/user/gp-elite/benchmarks/results_1.5/split/a3_timing.jsonl",
}


def load(p):
    out = []
    with open(p, encoding="utf-8") as fh:
        for line in fh:
            if line.strip():
                out.append(json.loads(line, object_pairs_hook=lambda kv: kv))
    return out


def main():
    data = {}
    for name, p in FILES.items():
        raw = load(p)
        recs = [dict(kv) for kv in raw]
        orders = [[k for k, _ in kv if k in ("A", "B")] for kv in raw]
        data[name] = recs
        print("== %s" % name)
        print("   records: %d, distinct i: %d, i = 0..%d contiguous: %s"
              % (len(recs), len({r["i"] for r in recs}), len(recs) - 1,
                 sorted(r["i"] for r in recs) == list(range(len(recs)))))
        probs = sorted({r["problem"] for r in recs})
        seeds = sorted({r["seed"] for r in recs})
        print("   problems: %d, seeds: %s" % (len(probs), seeds))
        ta = sum(r["A"] for r in recs)
        tb = sum(r["B"] for r in recs)
        print("   total A %.4f s (%.1f), total B %.4f s (%.1f), ratio B/A %.6f (%.4f)"
              % (ta, ta, tb, tb, tb / ta, tb / ta))
        print("   ratio of the rounded totals %.1f/%.1f = %.6f"
              % (round(tb, 1), round(ta, 1), round(tb, 1) / round(ta, 1)))
        print("   median per fit A %.3f s, B %.3f s; max A %.2f, max B %.2f"
              % (statistics.median(r["A"] for r in recs),
                 statistics.median(r["B"] for r in recs),
                 max(r["A"] for r in recs), max(r["B"] for r in recs)))
        same = sum(1 for r in recs if r["A_expr"] == r["B_expr"])
        print("   same A_expr == B_expr: %d of %d" % (same, len(recs)))
        lens = [len(r["A_expr"]) for r in recs] + [len(r["B_expr"]) for r in recs]
        print("   longest formula kept: %d characters; formulas of exactly 160: %d"
              % (max(lens), sum(1 for x in lens if x == 160)))
        # interleaving: A first on even i, B first on odd i (time_a3.py)
        bad = [r["i"] for r, o in zip(recs, orders)
               if o != (["A", "B"] if r["i"] % 2 == 0 else ["B", "A"])]
        print("   order A,B on even i and B,A on odd i: %s (exceptions: %s)"
              % (not bad, bad[:10]))
        # which engine is faster fit by fit
        fa = sum(1 for r in recs if r["A"] < r["B"])
        fb = sum(1 for r in recs if r["B"] < r["A"])
        print("   fits where A faster: %d, B faster: %d, equal: %d"
              % (fa, fb, len(recs) - fa - fb))
    # the formulas of the three runs against each other
    names = list(data)
    c, m, ref = (data[n] for n in names)
    key = lambda r: (r["problem"], r["seed"])
    dc = {key(r): r for r in c}
    dm = {key(r): r for r in m}
    dref = {key(r): r for r in ref}
    print("== the formulas across runs")
    print("   criteria A (1.5.0 PyPI) == M1 A (1.5.0 PyPI): %d of %d"
          % (sum(1 for k in dc if k in dm and dc[k]["A_expr"] == dm[k]["A_expr"]), len(dc)))
    print("   criteria B (tree) == M1 B (wheel): %d of %d"
          % (sum(1 for k in dc if k in dm and dc[k]["B_expr"] == dm[k]["B_expr"]), len(dc)))
    print("   criteria A == 1.5 A3 B (1.5 split engine): %d of %d"
          % (sum(1 for k in dc if k in dref and dc[k]["A_expr"] == dref[k]["B_expr"]), len(dc)))
    print("   same jobs (problem, seed) in the three runs: %s"
          % (set(dc) == set(dm) == set(dref)))


if __name__ == "__main__":
    main()
