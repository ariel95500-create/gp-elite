"""The runs of the Tests workflow on the branch after ../ci_runs.txt, read
through the GitHub API (GET requests only, with `gh api`), with what the red
ones failed. Writes ci_runs.txt beside this file.

    python3 -I ci_runs.py

For each red run, the failing tests of each of its 8 jobs are read from the
job's log, compared between the jobs, and compared with the record of the
same commit made on this machine: ../m5/after/new_tests_before_their_corrections.txt
(the 26 tests that fail on the first candidate) for the commits of the tests
and of the script, before any correction, and
../m5/after/suite_after_each_m5_correction.txt for each correction, its last
block of a commit (the runs of d787b85 and 9e903ee made again alone, since
their first runs overlapped).
"""
import collections
import json
import os
import re
import subprocess
import sys
import time

REPO = "ariel95500-create/gp-elite"
BRANCH = "claude/peaceful-knuth-4q7m4p"
SINCE = "2026-11-30T11:44:00Z"      # after the runs listed in ../ci_runs.txt
HERE = os.path.dirname(os.path.abspath(__file__))
AFTER = os.path.join(HERE, "..", "m5", "after")
GIT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))


def api(path, raw=False):
    for attempt in range(5):
        p = subprocess.run(["gh", "api", path], capture_output=True, text=True)
        if p.returncode == 0:
            return p.stdout if raw else json.loads(p.stdout)
        time.sleep(2 ** attempt)
    raise RuntimeError("gh api %s: %s" % (path, p.stderr.strip()[-300:]))


def failing(text):
    out = set()
    for line in text.splitlines():
        m = re.search(r"FAILED (?:tests[/\\])?(test_\S+?\.py::\S+?)(?: - |\s*$)", line)
        if m:
            out.add(m.group(1))
    return out


def summary(text):
    lines = [l for l in text.splitlines() if re.search(r"\d+ (passed|failed)", l)]
    if not lines:
        return "no summary line"
    s = re.sub(r"^\S+Z ", "", lines[-1]).strip().strip("=").strip()
    return s


def local_records():
    rec = {}
    blocks, cur = [], None
    for line in open(os.path.join(AFTER, "suite_after_each_m5_correction.txt"), encoding="utf-8"):
        m = re.match(r"=== ([0-9a-f]{7}) ", line)
        if m:
            cur = [m.group(1), set()]
            blocks.append(cur)
            continue
        m = re.search(r"FAILED (?:tests/)?(test_\S+?\.py::\S+)", line)
        if m and cur is not None:
            cur[1].add(m.group(1))
    for sha, s in blocks:
        rec[sha] = s
    first, on = set(), False
    for line in open(os.path.join(AFTER, "new_tests_before_their_corrections.txt"), encoding="utf-8"):
        if line.startswith("=== "):
            on = line.startswith("=== the first candidate")
        m = re.search(r"FAILED (?:tests/)?(test_\S+?\.py::\S+?)(?: - |\s*$)", line)
        if on and m:
            first.add(m.group(1))
    return rec, first


def main():
    runs = []
    page = 1
    while True:
        r = api("repos/%s/actions/runs?branch=%s&per_page=100&page=%d" % (REPO, BRANCH, page))
        runs += [w for w in r["workflow_runs"] if w["created_at"] > SINCE]
        if len(r["workflow_runs"]) < 100:
            break
        page += 1
    runs.sort(key=lambda w: w["created_at"], reverse=True)
    pending = [w for w in runs if w["status"] != "completed"]
    out = []
    w = out.append
    w("The runs of the Tests workflow (.github/workflows/tests.yml) on the branch %s" % BRANCH)
    w("after those of ../ci_runs.txt (created after %s), read through the GitHub API on" % SINCE)
    w("%s by ci_runs.py, %s." % (time.strftime("%Y-%m-%d at %H:%M UTC", time.gmtime()),
                                 "after the last of them had ended" if not pending else
                                 "%d of them not ended yet" % len(pending)))
    w("")
    w("run id, head commit, event, conclusion, created, updated, title")
    for x in runs:
        w("%s %s %s %s %s %s %s" % (x["id"], x["head_sha"][:7], x["event"],
                                    x["conclusion"] or x["status"], x["created_at"],
                                    x["updated_at"], x["display_title"][:90]))
    # the commits without a run
    have = {x["head_sha"][:7] for x in runs}
    shas = subprocess.run(["git", "-C", GIT, "log", "--format=%h", "--abbrev=7",
                           "9f16d56..%s" % runs[0]["head_sha"]],
                          capture_output=True, text=True, check=True).stdout.split()
    w("")
    w("The commits from 9f16d56 to %s without a run of their own:" % runs[0]["head_sha"][:7])
    none = True
    for s in shas:
        if s in have:
            continue
        none = False
        files = subprocess.run(["git", "-C", GIT, "show", "--format=", "--name-only", s],
                               capture_output=True, text=True, check=True).stdout.split()
        docs = all(f.endswith(".md") or f.startswith("paper/") for f in files)
        w("  %s: %s" % (s, "changes only *.md files, which the workflow ignores (paths-ignore)"
                        if docs else "changes %d files, not only documents: %s" % (len(files), " ".join(files[:6]))))
    if none:
        w("  none")
    # the red runs
    rec, first = local_records()
    red = [x for x in runs if x["conclusion"] == "failure"]
    w("")
    w("The red runs, each with the summary line of each of its jobs:")
    for x in sorted(red, key=lambda x: x["created_at"]):
        sha = x["head_sha"][:7]
        jobs = api("repos/%s/actions/runs/%s/jobs?per_page=50" % (REPO, x["id"]))["jobs"]
        sets = {}
        w("- %s, run %s, %s:" % (sha, x["id"], x["display_title"][:80]))
        for j in sorted(jobs, key=lambda j: j["name"]):
            log = api("repos/%s/actions/jobs/%s/logs" % (REPO, j["id"]), raw=True)
            sets[j["name"]] = failing(log)
            w("    %-24s job %s  %s  %s" % (j["name"], j["id"], j["conclusion"], summary(log)))
        same = len({frozenset(s) for s in sets.values()}) == 1
        one = next(iter(sets.values()))
        ref = rec.get(sha, first if sha in ("5004732", "6ad0d75") else None)
        where = ("the first candidate in ../m5/after/new_tests_before_their_corrections.txt"
                 if sha in ("5004732", "6ad0d75") else
                 "the run of %s in ../m5/after/suite_after_each_m5_correction.txt" % sha)
        w("    the failing tests: %s in all %d jobs%s; %s" % (
            len(one), len(jobs), "" if same else " (NOT the same in every job)",
            ("the same as " + where) if ref == one else
            ("no record of this commit on this machine" if ref is None else "NOT those of " + where)))
    # the green runs after the red ones
    green = [x for x in runs if x["conclusion"] == "success"]
    if red:
        last_red = max(x["created_at"] for x in red)
        after = [x for x in green if x["created_at"] > last_red]
        w("")
        w("After the last red run, %d runs, %s; the summary line of the job py3.11 / ubuntu-latest:" % (
            len(after), "all green" if all(x["conclusion"] == "success" for x in runs
                                            if x["created_at"] > last_red and x["status"] == "completed")
            else "NOT all green"))
        for x in sorted(after, key=lambda x: x["created_at"]):
            jobs = api("repos/%s/actions/runs/%s/jobs?per_page=50" % (REPO, x["id"]))["jobs"]
            ok = sum(j["conclusion"] == "success" for j in jobs)
            j311 = [j for j in jobs if j["name"] == "py3.11 / ubuntu-latest"][0]
            log = api("repos/%s/actions/jobs/%s/logs" % (REPO, j311["id"]), raw=True)
            w("  %s run %s, %d of %d jobs green; py3.11 job %s: %s" % (
                x["head_sha"][:7], x["id"], ok, len(jobs), j311["id"], summary(log)))
    open(os.path.join(HERE, "ci_runs.txt"), "w", encoding="utf-8").write("\n".join(out) + "\n")
    print("\n".join(out[:3]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
