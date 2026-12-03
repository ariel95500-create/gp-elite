"""M5 review 1: what compare_a1.py compares of the console example, against
the full result lines. Its RESULT pattern has a capturing group, so
re.findall returns the group only ("force =", "Deduced constant"), not the
formula and the constant printed on those lines. Here: the captured
fragments, then the full lines that carry them, in the three runs (a1_rel2
and a1_151 in the repository; /home/user/a1_151r OUTSIDE it). Read-only.
    PYTHONDONTWRITEBYTECODE=1 python3 console_lines.py > console_lines.txt
"""
import re

RUNS = {
    "a1_rel2 (1.5.0, repository)": "/home/user/gp-elite/benchmarks/results_1.5/split/a1/runs/a1_rel2",
    "a1_151 (criteria, repository)": "/home/user/gp-elite/benchmarks/results_1.5.1/a1_runs/a1_151",
    "a1_151r (M1, outside the repository)": "/home/user/a1_151r",
}
RESULT = re.compile(r"^\s*(force\s*=|.*[Cc]onstant|.*constante|.*kg)", re.M)
FULL = re.compile(r"^(\s*(?:force\s*=|.*[Cc]onstant|.*constante|.*kg).*)$", re.M)
full = {}
for name, d in RUNS.items():
    text = open(d + "/console/console.txt", encoding="utf-8", errors="replace").read()
    print("== %s" % name)
    print("   captured by compare_a1.py: %s" % [s.strip() for s in RESULT.findall(text)])
    full[name] = [s.strip() for s in FULL.findall(text)]
    for s in full[name]:
        print("   full line: %s" % s)
names = list(full)
print("== the full lines equal in the three runs: %s"
      % (full[names[0]] == full[names[1]] == full[names[2]]))
