"""Compare the outputs of units_text.py for 1.5.0 (A) and 1.5.1 (B).

    python units_compare.py A.json B.json
"""
import json
import re
import sys

a, b = json.load(open(sys.argv[1])), json.load(open(sys.argv[2]))
assert set(a) == set(b)
ok_a = [t for t in a if isinstance(a[t], dict)]
same = [t for t in ok_a if a[t] == b[t]]
changed = [t for t in ok_a if a[t] != b[t]]
print("%d texts; %d parse with 1.5.0, %d of them the same with 1.5.1" % (len(a), len(ok_a), len(same)))
print("parse with 1.5.0 and not the same with 1.5.1 (%d):" % len(changed))
malformed = [t for t in changed if re.search(r"\(\s*\)|[*/^]\s*\)", t)]
print("   of which malformed, an empty group or an operator before ')', which 1.5.0 read"
      " as a dimension ')': %d" % len(malformed))
for t in changed:
    print("   %-22r 1.5.0 %s | 1.5.1 %s" % (t, a[t], b[t]))
newly = [t for t in a if not isinstance(a[t], dict) and isinstance(b[t], dict)]
print("refused by 1.5.0, parsed by 1.5.1 (%d): %s" % (len(newly), ", ".join("%r -> %s" % (t, b[t]) for t in newly[:12])))
