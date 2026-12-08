"""The counts of the cells of var_bench.py in a file of records: by cell
(and draw), the fits, the exact and near laws, the crashes, the formulas
that use an added variable, and under units the models that fail
check_dimensions. Deciding nothing by itself.

    python3 -I count_cells.py records.jsonl
"""
import collections
import json
import sys

recs = [json.loads(l) for l in open(sys.argv[1]) if l.strip()]
by = collections.defaultdict(list)
for r in recs:
    by[(r["cell"], r.get("draw", 0))].append(r)
print("%-8s %5s %5s %6s %5s %6s %10s %9s" % ("cell", "draw", "fits", "exact",
                                             "near", "crash", "uses added",
                                             "units ko"))
for (c, d), rs in sorted(by.items()):
    st = collections.Counter(r["status"] for r in rs)
    ua = sum(1 for r in rs if r.get("uses_added"))
    uk = sum(1 for r in rs if r.get("units_ok") is False)
    print("%-8s %5d %5d %6d %5d %6d %10d %9s" % (
        c, d, len(rs), st["EXACT"], st["NEAR"], st["CRASH"], ua,
        uk if any("units_ok" in r for r in rs) else "-"))
