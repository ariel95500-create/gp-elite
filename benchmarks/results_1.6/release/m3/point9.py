"""The figures of point 9 of LIMITATIONS.md ("Size and kind of data"), the
variables that play no part in the law, for the release of 1.6.0 (M3 of
../../PLAN_RELEASE_1.6.md), from:
- M2 (../m2/var_1.5.1.jsonl and var_1.6.0.jsonl): Dvar (5, 10 and 20 added
  variables to 1,000 rows of the 41 Feynman equations of the decision
  bench, five seeds, 30 s per fit) and k20u, 1.5.1 beside 1.6.0;
- M3 (var_k20_10T_1.6.0.jsonl): 20 added variables at ten times the time,
  1.6.0 alone;
- the size study of 1.5 (../../../results_1.5/size/campaign.jsonl, 1.4.0,
  on the machine of that study, faster than the one of the release of
  1.6): the same data, without added variables (r1000) and with 20 (k20,
  k20_10T).
Definitions as in the size study (fit_by_fit.py and its README): a fit is
exact when its status is EXACT; found at the first generation when, exact,
its search ran at most one generation (the seeds placed before it hold the
law), which gives the counts the README of the size study publishes; a
formula takes in an added variable when the record's uses_added is true.

    python point9.py      (from this folder)
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SIZE = os.path.join(HERE, "..", "..", "..", "results_1.5", "size", "campaign.jsonl")
M2 = os.path.join(HERE, "..", "m2")


def load(path):
    return [json.loads(line) for line in open(path) if line.strip()]


def cell(recs, name, set_="F41"):
    """(problem, seed) -> record, for one cell."""
    return {(r["problem"], r["seed"]): r for r in recs
            if r["cell"] == name and r.get("set", set_) == set_ and r.get("draw", 0) == 0}


def exact(c):
    return {k for k, r in c.items() if r.get("status") == "EXACT"}


def first(c):
    return {k for k, r in c.items() if r.get("status") == "EXACT" and r.get("generations", 99) <= 1}


def line(label, c):
    e, f = exact(c), first(c)
    added = sum(bool(r.get("uses_added")) for r in c.values())
    return "| %s | %d | %d | %d | %d | %d |" % (label, len(c), len(e), len(f), len(e) - len(f), added)


size = load(SIZE)
a, b = load(os.path.join(M2, "var_1.5.1.jsonl")), load(os.path.join(M2, "var_1.6.0.jsonl"))
t10 = load(os.path.join(HERE, "var_k20_10T_1.6.0.jsonl"))
S = {n: cell(size, n) for n in ("r1000", "k5", "k10", "k20", "k20_10T")}
A = {n: cell(a, n) for n in ("k5", "k10", "k20", "k20u")}
B = {n: cell(b, n) for n in ("k5", "k10", "k20", "k20u")}
B["k20_10T"] = cell(t10, "k20_10T")

print("| cell | fits | exact | at the first generation | after it | formulas taking in an added variable |")
print("|---|---|---|---|---|---|")
print(line("size study, 1.4.0: no added variable (r1000)", S["r1000"]))
for n in ("k5", "k10", "k20", "k20_10T"):
    print(line("size study, 1.4.0: %s" % n, S[n]))
for n in ("k5", "k10", "k20", "k20u"):
    print(line("M2, 1.5.1: %s" % n, A[n]))
for n in ("k5", "k10", "k20", "k20u"):
    print(line("M2, 1.6.0: %s" % n, B[n]))
print(line("M3, 1.6.0: k20_10T", B["k20_10T"]))
print()

# the seeds, which do not depend on the speed of the machine: the laws found
# at the first generation without added variables (r1000, the size study)
ref = first(S["r1000"])
print("The laws found at the first generation without added variables (r1000): %d" % len(ref))
for who, C in (("1.5.1", A), ("1.6.0", B)):
    for n in ("k5", "k10", "k20"):
        f = first(C[n])
        print("  %s, %s: %d at the first generation; %d of the %d of r1000, %d others"
              % (who, n, len(f), len(f & ref), len(ref), len(f - ref)))
print()

# fit by fit at 20 added variables, 1.6.0: T (M2) against 10T (M3), the
# reference being r1000 of the size study, as fit_by_fit.py of the size study
r0, t, x = exact(S["r1000"]), exact(B["k20"]), exact(B["k20_10T"])
lost, gained = sorted(r0 - t), sorted(t - r0)
back, new10, lost10 = sorted((r0 - t) & x), sorted(x - t - r0), sorted(t - x)
added = [k for k in back + new10 if B["k20_10T"][k].get("uses_added")]
print("20 added variables, 1.6.0, fit by fit: r1000 (size study) %d, k20 at T %d, at 10T %d"
      % (len(r0), len(t), len(x)))
print("  at T: %d exact at r1000 are not, %d the other way round" % (len(lost), len(gained)))
print("  at 10T: %d of the %d come back; %d exact neither at r1000 nor at T; %d exact at T are not"
      % (len(back), len(lost), len(new10), len(lost10)))
print("  come back: %s" % back)
print("  new at 10T: %s" % new10)
print("  lost at 10T: %s" % lost10)
print("  of these, through a formula taking in an added variable: %s" % added)
print("  still lost at 10T: %s" % sorted(r0 - x))
