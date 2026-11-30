"""M5 review 1: how many formulas of the records reach the length at which
the records cut them (160 characters in phase1_bench.py and time_a3.py,
200 for the model of tp_diagnostic.py, 160 for its front), so that only
their beginning is compared. Read-only; imports nothing of gp_elite.
    PYTHONDONTWRITEBYTECODE=1 python3 truncation.py > truncation.txt
"""
import json

R = "/home/user/gp-elite/benchmarks/results_1.5.1/"


def jl(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


for name, p in (("criteria C4", R + "c4_a3_timing.jsonl"),
                ("M1 C4", R + "release/M1_C4_timing.jsonl")):
    rs = jl(p)
    cut = [r for r in rs if len(r["A_expr"]) >= 160 or len(r["B_expr"]) >= 160]
    print("%s: %d jobs, %d whose formula reaches 160 characters (A or B); "
          "problems: %s" % (name, len(rs), len(cut), sorted({r["problem"] for r in cut})))

rs = jl(R + "a1_runs/a1_151/phase1_defaults.jsonl")
cut = [r for r in rs if len(r["expr"]) >= 160]
by = {}
for r in cut:
    by[r["kind"]] = by.get(r["kind"], 0) + 1
print("A1 phase1 (a1_151): %d records, %d with expr at 160 characters, by kind %s"
      % (len(rs), len(cut), by))
rs = jl(R + "a1_runs/a1_151/tp.jsonl")
cut = [r for r in rs if len(r["expr"]) >= 200]
fr = sum(1 for r in rs for f in r.get("front", []) if len(f["expr"]) >= 160)
print("A1 tp (a1_151): %d records, %d with expr at 200 characters; front entries at 160: %d"
      % (len(rs), len(cut), fr))
