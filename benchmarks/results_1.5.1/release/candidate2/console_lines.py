"""The lines of the result of the console in runs of A1, compared whole: the
lines that ../../../results_1.5/split/compare_a1.py finds by its pattern
RESULT (it keeps only the part its group captures, the label), and the file
gp_elite_best.txt. The first run is the reference.

    python console_lines.py RUN_A RUN_B [RUN_C ...]
"""
import os
import re
import sys

RESULT = re.compile(r"^\s*(force\s*=|.*[Cc]onstant|.*constante|.*kg)")


def lines(run):
    text = open(os.path.join(run, "console", "console.txt"), encoding="utf-8", errors="replace").read()
    keep = [l.strip() for l in text.splitlines() if RESULT.match(l)]
    best = os.path.join(run, "console", "gp_elite_best.txt")
    return keep, (open(best, encoding="utf-8").read() if os.path.exists(best) else None)


runs = sys.argv[1:]
ref_lines, ref_best = lines(runs[0])
print("reference: %s, %d lines of the result:" % (runs[0], len(ref_lines)))
for l in ref_lines:
    print("   " + l)
same_all = True
for r in runs[1:]:
    ls, best = lines(r)
    same = ls == ref_lines and best == ref_best
    same_all &= same
    print("%s: lines %s, gp_elite_best.txt %s" % (r, "identical" if ls == ref_lines else "DIFFERENT",
                                               "identical" if best == ref_best else "DIFFERENT"))
    if ls != ref_lines:
        for a, b in zip(ref_lines, ls):
            if a != b:
                print("   %r -> %r" % (a, b))
print("all identical" if same_all else "NOT all identical")
