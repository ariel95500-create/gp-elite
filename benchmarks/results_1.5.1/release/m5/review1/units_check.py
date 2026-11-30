"""M5 review 1: recompute the units comparison of correction 4 from its two
JSON records (checks/units_1.5.0.json, checks/units_1.5.1.json).

Read-only; imports nothing of gp_elite.
    PYTHONDONTWRITEBYTECODE=1 python3 units_check.py > units_check.txt
"""
import json
import re

C = "/home/user/gp-elite/benchmarks/results_1.5.1/checks/"
a = json.load(open(C + "units_1.5.0.json", encoding="utf-8"))
b = json.load(open(C + "units_1.5.1.json", encoding="utf-8"))

print("texts: 1.5.0 %d, 1.5.1 %d, same set: %s" % (len(a), len(b), set(a) == set(b)))
ok_a = [t for t in a if isinstance(a[t], dict)]
ok_b = [t for t in b if isinstance(b[t], dict)]
same = [t for t in ok_a if a[t] == b[t]]
changed = [t for t in ok_a if a[t] != b[t]]
print("parsed by 1.5.0: %d; by 1.5.1: %d" % (len(ok_a), len(ok_b)))
print("parsed by 1.5.0 and the same with 1.5.1: %d; not the same: %d" % (len(same), len(changed)))
print("of the changed, refused by 1.5.1: %d; parsed differently: %d"
      % (sum(1 for t in changed if not isinstance(b[t], dict)),
         sum(1 for t in changed if isinstance(b[t], dict))))
emp = [t for t in changed if re.search(r"\(\s*\)", t)]
opb = [t for t in changed if re.search(r"[*/^]\s*\)", t)]
print("of the changed: an empty group %d, an operator before ')' %d, other %d"
      % (len(emp), len(opb), len(changed) - len(emp) - len(opb)))
print("of the changed, 1.5.0 gave a key ')': %d" % sum(1 for t in changed if ")" in a[t]))
newly = [t for t in a if not isinstance(a[t], dict) and isinstance(b[t], dict)]
print("refused by 1.5.0, parsed by 1.5.1: %d" % len(newly))

# keys that are not a unit name: what a malformed text can still become
good_key = re.compile(r"^[A-Za-z_]+$")
odd_a = {t: a[t] for t in ok_a if any(not good_key.match(k) for k in a[t])}
odd_b = {t: b[t] for t in ok_b if any(not good_key.match(k) for k in b[t])}
print("\n1.5.0: texts parsed into a dimension that is not a name (')', '*', a number...): %d"
      % len(odd_a))
print("1.5.1: texts parsed into a dimension that is not a name: %d" % len(odd_b))
for t, v in sorted(odd_b.items()):
    print("   1.5.1 %-12r -> %s   (1.5.0: %s)" % (t, v, a[t]))

# texts with a number where a unit is expected (not an exponent, not the 1),
# tokenized as parse_unit_string tokenizes
def num_in_unit_place(t):
    toks = re.findall(r"[A-Za-z_]+|-?\d+(?:\.\d+)?|[*/^()]", t)
    for i, k in enumerate(toks):
        if re.fullmatch(r"-?\d+(?:\.\d+)?", k) and k != "1" and not (i and toks[i - 1] == "^"):
            return True
    return False


num_unit = [t for t in a if num_in_unit_place(t)]
print("\ntexts with a number in the place of a unit (not after '^', not the 1): %d"
      % len(num_unit))
print("   of which parsed by 1.5.0: %d, parsed by 1.5.1: %d"
      % (sum(1 for t in num_unit if isinstance(a[t], dict)),
         sum(1 for t in num_unit if isinstance(b[t], dict))))
for t in num_unit[:20]:
    print("   %-14r 1.5.0 %s | 1.5.1 %s" % (t, a[t], b[t]))

print("\nthe texts the documents cite:")
for t in ["10*m", "m*2", "1/s", "(m/s)^2", "kg*(m/s)^2", "()", "m/(s", "kg^",
          "m garbage", "(*)", "(/)", "(^)", "m*(*)", "1", "(1)"]:
    print("   %-14r in the records: %-5s 1.5.0 %s | 1.5.1 %s"
          % (t, t in a, a.get(t, "-"), b.get(t, "-")))
