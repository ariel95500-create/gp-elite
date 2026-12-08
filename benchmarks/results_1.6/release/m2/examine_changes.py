"""The fits of M2 whose status changes between 1.5.1 and 1.6.0, examined
after compare.txt was committed and read (../../PLAN_RELEASE_1.6.md, M2:
"A difference beyond these is examined before gate 18"): on the benches of
1.4, each with whether the time budget was reached and the generations
made; on TF78 with added variables, the same, and for the one exact law
lost (tfk10), the seeds each version placed and the formula it returned.

    python examine_changes.py      (from this folder)
"""
import json


def load(path, key):
    return {key(r): r for r in (json.loads(line) for line in open(path) if line.strip())}


kb = lambda r: (r["kind"], r["problem"], r["split"], r["seed"])           # noqa: E731
kv = lambda r: (r["set"], r["eq"], r["seed"], r["cell"], r.get("draw", 0))  # noqa: E731
A, B = load("campaignR_1.5.1.jsonl", kb), load("campaignR_1.6.0.jsonl", kb)
print("The benches of 1.4: the fits whose status changes, 1.5.1 -> 1.6.0")
for k in sorted(A):
    a, b = A[k], B[k]
    if a.get("status") != b.get("status"):
        print("  %-10s %-18s seed %d: %s -> %s; budget reached %s and %s; generations %d and %d"
              % (k[0], k[1], k[3], a["status"], b["status"], a["time_limit_reached"],
                 b["time_limit_reached"], a["generations"], b["generations"]))
VA, VB = load("var_1.5.1.jsonl", kv), load("var_1.6.0.jsonl", kv)
print("TF78 with added variables (seed 5): the fits whose status changes, 1.5.1 -> 1.6.0")
for k in sorted(VA, key=lambda k: (k[3], k[1])):
    if k[3] in ("tfk10", "tfk20") and VA[k]["status"] != VB[k]["status"]:
        a, b = VA[k], VB[k]
        print("  %-6s %-28s %s -> %s; budget reached %s and %s"
              % (k[3], a["problem"], a["status"], b["status"], a["time_limit_reached"],
                 b["time_limit_reached"]))
print("The exact law lost in tfk10, each version:")
for k in sorted(VA):
    if k[3] == "tfk10" and VA[k]["status"] == "EXACT" and VB[k]["status"] != "EXACT":
        for name, r in (("1.5.1", VA[k]), ("1.6.0", VB[k])):
            t = r.get("trace") or {}
            print("  %s %s: %s at %.1f s, %d generations, the start %.2f s; tolerant seeds: %s"
                  % (name, r["problem"], r["status"], r["time"], r["generations"],
                     r["to_first_gen"], t.get("tolerant_cands")))
            print("    the best tolerant seed: %s" % str(r["tolerant_seed"]).split(" | ")[0])
            print("    returned: %s" % r["expr"])
