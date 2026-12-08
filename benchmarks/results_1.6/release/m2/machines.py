"""The two machines of the release of 1.6.0, on the same jobs and the same
engines (M5 of ../../PLAN_RELEASE_1.6.md, review 1, finding 2): the
earlier machine, of the campaigns of 1.4 to 1.6 and of M1, and the slower
machine of the restart of the container, where M2 ran (../README.md).

- The benches of 1.4: 1.4.0 in the M2 of the release of 1.4
  (../../../results_1.4/release/m2/campaignR_1.4.0.jsonl, earlier machine)
  and 1.5.1 in this M2 (campaignR_1.5.1.jsonl); 1.5.1 returns the models of
  1.4.0 at equal seed and equal work (the split of 1.5 and the corrections
  of 1.5.1 change no model).
- Dvar and k20u: the campaign of V1 (../../v1/campaign/dvar_A.jsonl, 1.5.1;
  dvar_B.jsonl, the engine of V1 at dec0ab5, whose fits of the API are
  those of 1.6.0) and this M2 (var_1.5.1.jsonl, var_1.6.0.jsonl).

For each suite, on the jobs present in both: the median number of
generations of the fits that reach their time budget on both machines, how
many of those make fewer, as many or more generations on the slower one,
and the count of the suite (exact laws, or structures under noise) on each
machine. Reads records only.

    python machines.py      (from this folder)
"""
import json
import os
from statistics import median

HERE = os.path.dirname(os.path.abspath(__file__))
R14 = os.path.join(HERE, "..", "..", "..", "results_1.4", "release", "m2", "campaignR_1.4.0.jsonl")
V1 = os.path.join(HERE, "..", "..", "v1", "campaign")
NOISY = {"feyn_n1", "feyn_n10", "ufeyn_n1", "ufeyn_n10", "tf_n1", "tf_n10", "utf_n1", "utf_n10"}
SUITES = ["feyn", "feyn_n1", "feyn_n10", "ufeyn", "ufeyn_n1", "ufeyn_n10", "tf", "utf",
          "tf_n1", "tf_n10", "utf_n1", "utf_n10", "ts"]


def load(path, key):
    return {key(r): r for r in (json.loads(line) for line in open(path) if line.strip())}


def count(r, kind):
    return bool(r.get("structure")) if kind in NOISY else r.get("status") == "EXACT"


def compare(label, early, late, groups):
    print("| %s | jobs | median gens at budget, earlier | slower | fewer / same / more | count, earlier | slower |"
          % label)
    print("|---|---|---|---|---|---|---|")
    for g in groups:
        keys = sorted(k for k in early if k[0] == g and k in late)
        if not keys:
            continue
        both = [k for k in keys if early[k].get("time_limit_reached") and late[k].get("time_limit_reached")]
        ge = [early[k]["generations"] for k in both]
        gl = [late[k]["generations"] for k in both]
        fewer = sum(b < a for a, b in zip(ge, gl))
        same = sum(b == a for a, b in zip(ge, gl))
        more = sum(b > a for a, b in zip(ge, gl))
        ce = sum(count(early[k], g) for k in keys)
        cl = sum(count(late[k], g) for k in keys)
        print("| %s | %d | %s | %s | %d / %d / %d | %d | %d |"
              % (g, len(keys), median(ge) if ge else "-", median(gl) if gl else "-",
                 fewer, same, more, ce, cl))
    print()


kb = lambda r: (r["kind"], r["problem"], r["split"], r["seed"])            # noqa: E731
kv = lambda r: (r["cell"], r["set"], r["eq"], r["seed"], r.get("draw", 0))  # noqa: E731
print("The benches of 1.4: 1.4.0 on the earlier machine (release of 1.4) against 1.5.1 on the slower one (M2)")
compare("suite", load(R14, kb), load(os.path.join(HERE, "campaignR_1.5.1.jsonl"), kb), SUITES)
print("Dvar and k20u, 1.5.1: the campaign of V1 (earlier machine) against M2 (slower machine)")
compare("cell", load(os.path.join(V1, "dvar_A.jsonl"), kv), load(os.path.join(HERE, "var_1.5.1.jsonl"), kv),
        ["k5", "k10", "k20", "k20u"])
print("Dvar and k20u, the engine of V1: the campaign of V1 (dec0ab5, earlier machine) against 1.6.0 in M2")
compare("cell", load(os.path.join(V1, "dvar_B.jsonl"), kv), load(os.path.join(HERE, "var_1.6.0.jsonl"), kv),
        ["k5", "k10", "k20", "k20u"])
