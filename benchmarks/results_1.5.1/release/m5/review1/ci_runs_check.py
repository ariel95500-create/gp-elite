"""M5 review 1: the rows of release/ci_runs.txt (1.5.1) and the rows this
branch added to results_1.5/release/ci_runs.txt, against the runs read from
the GitHub REST API (GET, OUTSIDE the repository) into gh_runs_all.tsv and
gh_runs_branch.tsv. Read-only; imports nothing of gp_elite.
    PYTHONDONTWRITEBYTECODE=1 python3 ci_runs_check.py > ci_runs_check.txt
"""
import os
import re
import subprocess

REPO = "/home/user/gp-elite"
HERE = os.path.dirname(os.path.abspath(__file__))

api = {}
for name in ("gh_runs_all.tsv", "gh_runs_branch.tsv"):
    for line in open(os.path.join(HERE, name), encoding="utf-8"):
        f = line.rstrip("\n").split("\t")
        if name == "gh_runs_all.tsv":       # id name branch sha event concl created updated
            rid, wf, br, sha, ev, concl, cr, up = f[:8]
        else:                               # id name sha event status concl created updated ...
            rid, wf, sha, ev, _st, concl, cr, up = f[:8]
            br = None
        api.setdefault(rid, dict(wf=wf, sha=sha, ev=ev, concl=concl, cr=cr, up=up, br=br))
        if br:
            api[rid]["br"] = br

row = re.compile(r"^(\d{11}) (\S+)(?: \((\w+)\))? (push|pull_request) (success|failure) "
                 r"(\S+Z)(?: (\S+Z))? (.*)$")


def check(label, text):
    print("== %s" % label)
    n = bad = 0
    for line in text.splitlines():
        m = row.match(line)
        if not m:
            continue
        n += 1
        rid, head, sha_in_par, ev, concl, cr, up, title = m.groups()
        a = api.get(rid)
        if a is None:
            print("   %s not in the API listing" % rid)
            bad += 1
            continue
        sha = sha_in_par or head
        probs = []
        if not a["sha"].startswith(sha[:7]):
            probs.append("sha %s vs API %s" % (sha, a["sha"]))
        if sha_in_par and a.get("br") and a["br"] != head:
            probs.append("ref %s vs API %s" % (head, a["br"]))
        for k, v in (("ev", ev), ("concl", concl), ("cr", cr)):
            if a[k] != v:
                probs.append("%s %s vs API %s" % (k, v, a[k]))
        if up is None:
            probs.append("no 'updated' column (API: %s)" % a["up"])
        elif a["up"] != up:
            probs.append("updated %s vs API %s" % (up, a["up"]))
        if probs:
            bad += 1
        print("   %s %-8s %s %s" % (rid, a["wf"], "ok" if not probs else "; ".join(probs), ""))
    print("   %d rows, %d with a remark" % (n, bad))


check("release/ci_runs.txt (1.5.1)",
      open(os.path.join(REPO, "benchmarks/results_1.5.1/release/ci_runs.txt"),
           encoding="utf-8").read())
added = subprocess.run(["git", "-C", REPO, "diff", "1771664", "00f6209", "--",
                        "benchmarks/results_1.5/release/ci_runs.txt"],
                       capture_output=True, text=True).stdout
check("lines added by the branch to results_1.5/release/ci_runs.txt",
      "\n".join(l[1:] for l in added.splitlines() if l.startswith("+") and not l.startswith("+++")))

# the runs of the branch since its restart that the API lists up to 9f16d56
since = [r for r, a in api.items() if a.get("br") in (None, "claude/peaceful-knuth-4q7m4p")
         and a["cr"] >= "2026-11-30T08:57" and a["cr"] <= "2026-11-30T11:44"]
print("== the API: runs of the branch created from 08:57 to 11:44 UTC on 30 November: %d, "
      "success %d, failure %d" % (len(since), sum(api[r]["concl"] == "success" for r in since),
                                  sum(api[r]["concl"] == "failure" for r in since)))
