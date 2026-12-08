"""Review 1 of M5 (release 1.6.0): the figures the documents take from records
other than M2 and M3, recomputed (standard library only; nothing of gp_elite
is imported, no fit is run):
- the campaign of V1 and its confirmation (CHANGELOG 1.6.0: 108 -> 156,
  283 -> 320, 199 -> 255), benchmarks/results_1.6/v1/campaign/;
- the baseline of TF78 with added variables (42 and 30),
  benchmarks/results_1.6/baseline_tf78.jsonl;
- 1.4.0 on F41 in the release of 1.4 (the 171 of the READMEs and the
  CHANGELOG), benchmarks/results_1.4/release/m2/campaignR_1.4.0.jsonl;
- the lines of the modules and the names of the shared state
  (docs/architecture.md), read from the files of HEAD with git show and ast
  (the package is parsed, never imported);
- the SHA-256 of the 29 files of gp_elite/ at 22cfebd against
  environments.txt, and whether gp_elite/, tests/ and pyproject.toml are the
  same at 22cfebd and HEAD.

    python3 -I recompute_other.py > recompute_other.txt     (from this folder)
"""
import ast
import hashlib
import json
import os
import re
import subprocess
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
B16 = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
ROOT = os.path.normpath(os.path.join(B16, "..", ".."))


def load(path):
    return [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]


def git(*args, text=True):
    return subprocess.run(["git", *args], capture_output=True, text=text, cwd=ROOT).stdout


print("== the campaign of V1 (A = 1.5.1, B = the wheel of dec0ab5), exact laws by cell and draw")
for name in ("dvar_A", "dvar_B", "conf_A", "conf_B"):
    rs = load(os.path.join(B16, "v1", "campaign", name + ".jsonl"))
    c = Counter((r["cell"], r.get("draw", 0)) for r in rs if r.get("status") == "EXACT")
    print("%s: %d records; %s" % (name, len(rs), dict(sorted(c.items()))))
    if name.startswith("dvar"):
        print("   k5 + k10 = %d; k20 = %d" % (c[("k5", 0)] + c[("k10", 0)], c[("k20", 0)]))
    else:
        print("   draws 1 to 4, k10 and k20: %d of %d" % (sum(c.values()), len(rs)))

print("\n== the baseline of TF78 with added variables (1.5.1, step 1)")
base = load(os.path.join(B16, "baseline_tf78.jsonl"))
for cell in ("tfk10", "tfk20"):
    rs = [r for r in base if r["cell"] == cell]
    print("%s: %d fits, exact %d, near %d" % (cell, len(rs), sum(r.get("status") == "EXACT" for r in rs),
                                              sum(r.get("status") == "NEAR" for r in rs)))

print("\n== 1.4.0 in the release of 1.4 (earlier machine)")
a14 = load(os.path.join(ROOT, "benchmarks", "results_1.4", "release", "m2", "campaignR_1.4.0.jsonl"))
print("F41 exact %d of %d" % (sum(r.get("status") == "EXACT" for r in a14 if r["kind"] == "feyn"),
                              sum(r["kind"] == "feyn" for r in a14)))

print("\n== docs/architecture.md: the lines of the modules at HEAD")
for m in ("state", "numeric", "config", "tree", "simplification", "evaluation", "datasets", "scoring",
          "fitting", "genetic", "memory", "final_choice", "seeds", "islands", "parallel", "search", "data",
          "console", "core"):
    print("  %-15s %d" % (m, git("show", "HEAD:gp_elite/%s.py" % m).count("\n")))
tree = ast.parse(git("show", "HEAD:gp_elite/state.py"))
names = []
for node in tree.body:
    if isinstance(node, ast.Assign):
        names += [t.id for t in node.targets if isinstance(t, ast.Name)]
    elif isinstance(node, ast.AnnAssign):
        names.append(node.target.id)
print("names assigned in state.py at HEAD: %d (+ 3 set by a fit + 3 memories made by memory.py = %d)"
      % (len(names), len(names) + 6))
print("modules around the engine changed since v1.5.1: %s" % [
    l for l in git("diff", "--stat", "v1.5.1..HEAD", "--", "gp_elite/api.py", "gp_elite/sklearn_api.py",
                   "gp_elite/formula.py", "gp_elite/dimensions.py", "gp_elite/dim_search.py",
                   "gp_elite/stability.py", "gp_elite/cli.py").splitlines() if "|" in l])

print("\n== environments.txt against 22cfebd")
txt = open(os.path.join(B16, "release", "environments.txt"), encoding="utf-8").read()
rows = re.findall(r"^([0-9a-f]{64}) (gp_elite/\S+) same$", txt, re.M)
same = sum(hashlib.sha256(subprocess.run(["git", "show", "22cfebd:" + p], capture_output=True,
                                         cwd=ROOT).stdout).hexdigest() == h for h, p in rows)
print("%d files listed, %d equal to 22cfebd" % (len(rows), same))
print("gp_elite/, tests/, pyproject.toml between 22cfebd and HEAD: %r"
      % git("diff", "--stat", "22cfebd", "HEAD", "--", "gp_elite", "tests", "pyproject.toml"))
