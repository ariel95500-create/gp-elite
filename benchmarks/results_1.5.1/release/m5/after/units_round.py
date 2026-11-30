"""After M5, correction 4: the texts of ../../../checks/units_text.py read by the corrected code,
against the first candidate (../../../checks/units_1.5.1.json) and 1.5.0 (units_1.5.0.json).
units_text.py is run first with the engine to check, into units_after_m5.json:
    python units_text.py units_after_m5.json; python units_round.py units_after_m5.json
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CHECKS = os.path.join(HERE, "..", "..", "..", "checks")
a = json.load(open(os.path.join(CHECKS, "units_1.5.1.json")))
z = json.load(open(os.path.join(CHECKS, "units_1.5.0.json")))
b = json.load(open(sys.argv[1]))
print("texts: %d with the first candidate, %d now (only now: %s; only then: %s)"
      % (len(a), len(b), sorted(set(b) - set(a)), sorted(set(a) - set(b))))
common = set(a) & set(b)
cls = {"the same dimension": [], "another dimension": [], "a dimension then, refused now": [],
       "refused then, a dimension now": [], "refused both times": []}
for k in sorted(common):
    da, db = isinstance(a[k], dict), isinstance(b[k], dict)
    if da and db:
        cls["the same dimension" if a[k] == b[k] else "another dimension"].append(k)
    elif da:
        cls["a dimension then, refused now"].append(k)
    elif db:
        cls["refused then, a dimension now"].append(k)
    else:
        cls["refused both times"].append(k)
print("of the %d texts read by both, against the first candidate:" % len(common))
for c, ks in cls.items():
    print("  %-34s %5d %s" % (c, len(ks), ", ".join("%r -> %s" % (k, b[k]) for k in ks) if 0 < len(ks) < 6 else ""))
same150 = [k for k in z if isinstance(z[k], dict) and b.get(k) == z[k]]
print("against 1.5.0: %d texts parse with 1.5.0, %d of them the same now" % (sum(isinstance(v, dict) for v in z.values()), len(same150)))
other = [k for k in z if isinstance(z[k], dict) and isinstance(b.get(k), dict) and b[k] != z[k]]
print("  parsed by both with another dimension: %d %s" % (len(other), other[:5]))
