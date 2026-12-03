"""Correction 4 of 1.5.1: every well-formed unit text that parses with 1.5.0
parses the same with 1.5.1. Run with one engine, it writes what each text
gives; compare.py then compares the two outputs.

The texts: every unit text found in the repository (benchmarks, tests,
docs), every unit and derived unit the parser knows, and their products,
quotients and powers, with and without parentheses.

    python units_text.py OUT.json
"""
import glob
import itertools
import json
import os
import re
import sys

from gp_elite.dim_search import parse_unit_string, _DERIVED
from gp_elite.dimensions import _BASE_ALIASES

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
texts = set()
for path in glob.glob(os.path.join(ROOT, "benchmarks", "*.py")) + glob.glob(os.path.join(ROOT, "tests", "*.py")) \
        + glob.glob(os.path.join(ROOT, "docs", "**", "*.md"), recursive=True):
    src = open(path, encoding="utf-8").read()
    for m in re.finditer(r"""(?:units|target_units|unit)\s*[=:(]\s*\[?([^\])\n]*)""", src):
        for q in re.findall(r"""["']([^"'\n]{1,40})["']""", m.group(1)):
            texts.add(q)
names = sorted(set(_BASE_ALIASES) | set(_DERIVED))
for a in names:
    texts.update({a, a + "^2", a + "^-1", a + "^0.5", "1/" + a, "(" + a + ")", "(" + a + ")^2"})
for a, b in itertools.product(names[:40], repeat=2):
    texts.update({a + "*" + b, a + "/" + b, a + "/" + b + "^2", "(" + a + "*" + b + ")", a + "*" + b + "^-1"})
out = {}
for t in sorted(texts):
    try:
        out[t] = {k: float(v) for k, v in sorted(parse_unit_string(t).items())}
    except Exception as e:
        out[t] = "%s: %s" % (type(e).__name__, e)
json.dump(out, open(sys.argv[1], "w"), indent=0, sort_keys=True)
print("%d texts" % len(out))
