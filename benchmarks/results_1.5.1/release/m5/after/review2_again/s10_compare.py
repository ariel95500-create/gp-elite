"""Compare the outputs of s10_same_process.py for 1.5.0 (A) and 1.5.1 (B):
every field must be equal, but mse_train of a model that is a constant.

    python s10_compare.py A.json B.json
"""
import json
import math
import sys


def same(x, y):
    """Equal, NaN equal to NaN (r2_validation of a constant target is NaN)."""
    if isinstance(x, float) and isinstance(y, float) and math.isnan(x) and math.isnan(y):
        return True
    return x == y


a, b = json.load(open(sys.argv[1])), json.load(open(sys.argv[2]))
print("%s against %s, %d fits in one process each, then stability_analysis" % (a["engine"], b["engine"], len(a["fits"])))
for fa, fb in zip(a["fits"], b["fits"]):
    diff = [k for k in fa if not same(fa[k], fb[k])]
    note = ""
    if diff == ["mse_train"] and fa["size"] == 1:
        note = "(a constant model: mse_train %r -> %r, correction 1)" % (fa["mse_train"], fb["mse_train"])
    print("  %-38s fields that differ: %-12s %s" % (fa["name"], diff or "none", note))
print("  %-38s equal: %s" % ("12 stability_analysis", a["stability"] == b["stability"]))
