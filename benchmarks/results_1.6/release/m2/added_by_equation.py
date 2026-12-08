"""What M2 reports beside its criteria on the added variables
(../../PLAN_RELEASE_1.6.md, M2, "Reported beside") that compare.txt leaves
out (M5, review 1, finding 3): the binomial seeds placed, by cell and
version; the exact laws by equation in Dvar and k20u, every equation; and
the returned formulas that take in an added variable, each one. The
binomial seed is read from the trace of each record ("binomial_seed"), which
the records of the benches of 1.4 (campaignR_*.jsonl) do not hold: there it
cannot be reported.

    python added_by_equation.py      (from this folder)
"""
import json
from collections import defaultdict

CELLS = ["k5", "k10", "k20", "k20u", "tfk10", "tfk20"]


def load(path):
    return [json.loads(line) for line in open(path) if line.strip()]


A, B = load("var_1.5.1.jsonl"), load("var_1.6.0.jsonl")

print("The seeds placed, by cell: binomial, elementary and noise-tolerant (1.5.1 -> 1.6.0)")
for c in CELLS:
    def n(recs, field):
        if field == "binomial_seed":
            return sum(1 for r in recs if r["cell"] == c and (r.get("trace") or {}).get("binomial_seed"))
        return sum(1 for r in recs if r["cell"] == c and r.get(field))
    print("  %-6s binomial %d -> %d, elementary %d -> %d, noise-tolerant %d -> %d"
          % (c, n(A, "binomial_seed"), n(B, "binomial_seed"), n(A, "elementary_seed"),
             n(B, "elementary_seed"), n(A, "tolerant_seed"), n(B, "tolerant_seed")))
print()

print("The exact laws by equation, of five seeds (1.5.1 -> 1.6.0), every equation of Dvar and k20u")
per = defaultdict(lambda: defaultdict(lambda: [0, 0]))
for i, recs in ((0, A), (1, B)):
    for r in recs:
        if r["cell"] in ("k5", "k10", "k20", "k20u"):
            per[r["problem"]][r["cell"]][i] += r.get("status") == "EXACT"
print("| equation | k5 | k10 | k20 | k20u |")
print("|---|---|---|---|---|")
for p in sorted(per):
    print("| %s | %s |" % (p, " | ".join("%d -> %d" % tuple(per[p][c]) for c in ("k5", "k10", "k20", "k20u"))))
print()

print("The returned formulas that take in an added variable (cell, equation, seed: formula)")
for name, recs in (("1.5.1", A), ("1.6.0", B)):
    rows = sorted((r["cell"], r["problem"], r["seed"], r["expr"]) for r in recs
                  if r["cell"] in ("k5", "k10", "k20", "k20u") and r.get("uses_added"))
    print("  %s: %d" % (name, len(rows)))
    for c, p, s, e in rows:
        print("    %-5s %-10s %d: %s" % (c, p, s, e[:160]))
