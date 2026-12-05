"""Review 1 of M5 (release 1.6.0): what the records say about the machine of
M2 against the earlier one, for the claims "a fit that runs to its budget
makes fewer generations there" and "such fits find a little less with both
versions" (CHANGELOG 1.6.0, README, LIMITATIONS, measurements, paper).

Same version, same jobs, two machines:
- Dvar and k20u, draw 0: the campaign of V1 (3 December, the earlier
  machine: A = 1.5.1 from PyPI, B = the wheel of dec0ab5, the engine of
  1.6.0) against M2 (the machine of the restart: 1.5.1 and 1.6.0);
- F41 and the other benches of 1.4: the M2 of the release of 1.4
  (13-14 November, 1.4.0, whose models 1.5.1 returns at equal seed and
  equal work) against M2 of 1.6 (1.5.1).
Standard library only; nothing of gp_elite is imported.

    python3 -I machines.py > machines.txt      (from this folder)
"""
import json
import os
from statistics import median

HERE = os.path.dirname(os.path.abspath(__file__))
B16 = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
B14 = os.path.normpath(os.path.join(B16, "..", "results_1.4", "release", "m2"))


def load(path):
    return [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]


def kv(r):
    return (r["set"], r["eq"], r["seed"], r["cell"], r.get("draw", 0))


def kc(r):
    return (r["kind"], r["problem"], r["split"], r["seed"])


old = {"A 1.5.1": {kv(r): r for r in load(os.path.join(B16, "v1", "campaign", "dvar_A.jsonl"))},
       "B dec0ab5": {kv(r): r for r in load(os.path.join(B16, "v1", "campaign", "dvar_B.jsonl"))}}
new = {"A 1.5.1": {kv(r): r for r in load(os.path.join(B16, "release", "m2", "var_1.5.1.jsonl"))},
       "B dec0ab5": {kv(r): r for r in load(os.path.join(B16, "release", "m2", "var_1.6.0.jsonl"))}}

print("== Dvar and k20u: the campaign of V1 (earlier machine) against M2 (machine of the restart)")
for who in ("A 1.5.1", "B dec0ab5"):
    o, n = old[who], new[who]
    for cell in ("k5", "k10", "k20", "k20u"):
        ks = [k for k in o if k[3] == cell and k[4] == 0 and k in n]
        both_budget = [k for k in ks if o[k].get("time_limit_reached") and n[k].get("time_limit_reached")]
        go = [o[k]["generations"] for k in both_budget]
        gn = [n[k]["generations"] for k in both_budget]
        fewer = sum(b < a for a, b in zip(go, gn))
        exo = sum(o[k].get("status") == "EXACT" for k in ks)
        exn = sum(n[k].get("status") == "EXACT" for k in ks)
        same = sum(o[k].get("expr") == n[k].get("expr") for k in ks)
        tfo = median(o[k]["to_first_gen"] for k in ks)
        tfn = median(n[k]["to_first_gen"] for k in ks)
        first_o = {k for k in ks if o[k].get("status") == "EXACT" and o[k].get("generations", 99) <= 1}
        first_n = {k for k in ks if n[k].get("status") == "EXACT" and n[k].get("generations", 99) <= 1}
        print("%s %-5s jobs %d; exact %d -> %d; at the first generation %d -> %d (same set: %s); "
              "same expr %d; fits at budget in both %d, median generations %s -> %s, fewer in %d; "
              "median time to the first generation %.3f -> %.3f s"
              % (who, cell, len(ks), exo, exn, len(first_o), len(first_n), first_o == first_n, same,
                 len(both_budget), median(go) if go else "-", median(gn) if gn else "-", fewer, tfo, tfn))

print("\n== the benches of 1.4: M2 of 1.4 (1.4.0, earlier machine) against M2 of 1.6 (1.5.1)")
a14 = {kc(r): r for r in load(os.path.join(B14, "campaignR_1.4.0.jsonl"))}
a16 = {kc(r): r for r in load(os.path.join(B16, "release", "m2", "campaignR_1.5.1.jsonl"))}
print("records: 1.4.0 %d, 1.5.1 %d, common keys %d" % (len(a14), len(a16), len(set(a14) & set(a16))))
for kind in ("feyn", "ufeyn", "feyn_n1", "feyn_n10", "tf", "utf"):
    ks = [k for k in a14 if k[0] == kind and k in a16]
    bb = [k for k in ks if a14[k].get("time_limit_reached") and a16[k].get("time_limit_reached")]
    go = [a14[k]["generations"] for k in bb]
    gn = [a16[k]["generations"] for k in bb]
    nb = [k for k in ks if not a14[k].get("time_limit_reached") and not a16[k].get("time_limit_reached")]
    same_nb = sum(a14[k].get("expr") == a16[k].get("expr") for k in nb)
    st = lambda D, s: sum(D[k].get("status") == s for k in ks)
    sr = lambda D: sum(bool(D[k].get("structure")) for k in ks)
    print("%-9s jobs %d; exact %d -> %d; structure %d -> %d; at budget in both %d: median generations %s -> %s, "
          "fewer in %d; at budget in neither %d, same expr %d"
          % (kind, len(ks), st(a14, "EXACT"), st(a16, "EXACT"), sr(a14), sr(a16), len(bb),
             median(go) if go else "-", median(gn) if gn else "-", sum(b < a for a, b in zip(go, gn)),
             len(nb), same_nb))
ks = [k for k in a14 if k[0] == "feyn" and k in a16 and a14[k].get("status") != a16[k].get("status")]
print("F41, the fits whose status differs, 1.4.0 (earlier machine) -> 1.5.1 (machine of the restart):")
for k in ks:
    print("   %s: %s -> %s, budget %s/%s, generations %s/%s" % (
        k, a14[k].get("status"), a16[k].get("status"), a14[k].get("time_limit_reached"),
        a16[k].get("time_limit_reached"), a14[k].get("generations"), a16[k].get("generations")))
