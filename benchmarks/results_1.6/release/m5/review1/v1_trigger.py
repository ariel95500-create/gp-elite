"""Review 1 of M5 (release 1.6.0): where V1 acts, read from the code of HEAD
(gp_elite/seeds.py and gp_elite/state.py are read as text, never imported),
against what the documents say: "on a table of more than six columns of one
sign or more than eight columns" (LIMITATIONS), "past eight columns for the
elementary one" (CHANGELOG, features).

For each call of _v1_first it prints the line, the list of columns it ranks
and how that list is built; then whether the one call that ranks every
column (the exponential of E2) runs under the defaults.

    python3 -I v1_trigger.py > v1_trigger.txt     (from this folder)
"""
import os
import re
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", "..", "..", "..", ".."))


def show(path):
    return subprocess.run(["git", "show", "HEAD:" + path], capture_output=True, text=True,
                          cwd=ROOT).stdout.splitlines()


S = show("gp_elite/seeds.py")
print("== the calls of _v1_first in gp_elite/seeds.py (HEAD)")
for i, l in enumerate(S, 1):
    if "_v1_first(" in l and "def _v1_first" not in l:
        print("%5d: %s" % (i, l.strip()))
print("\n== how the columns passed are built (cols = ...; every = ...)")
for i, l in enumerate(S, 1):
    if re.search(r"^\s*(cols|every) = ", l):
        nxt = S[i] if i < len(S) else ""
        print("%5d: %s %s" % (i, l.strip(), nxt.strip()))
print("\n== the callers of the elementary forms and the columns they pass")
for i, l in enumerate(S, 1):
    if re.search(r"out \+= _elem_(inverse_forms|inverse_forms_w|log_scan|trig_forms|aexp_forms)\(", l):
        print("%5d: %s" % (i, l.strip()))
print("\n== the exponential of E2, the one finder that ranks every column")
for i, l in enumerate(S, 1):
    if "_E2_SEEDS" in l or 'kinds.append("aexp")' in l:
        print("%5d: %s" % (i, l.strip()))
for i, l in enumerate(show("gp_elite/state.py"), 1):
    if l.startswith("_E2_SEEDS"):
        print("gp_elite/state.py %d: %s" % (i, l.strip()))
print("\nReading: the binomial finder ranks the columns of one sign past six; the elementary finder "
      "(inverse, logarithm and sine forms, exact and noise-tolerant passes) ranks the columns of one "
      "sign past eight; only the exponential of E2 ranks every column past eight, and E2 is off by "
      "default. Under the defaults V1 acts only on a table with more than six columns of one sign.")
