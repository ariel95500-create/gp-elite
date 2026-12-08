"""The numbers the machines of the CI actually gave, run against the corrected
comparison. For each job of the runs 514 to 522 whose log holds a failure of
test_v1_unchanged_below_the_limits_the_finders_return_what_1_5_1_returns,
pytest printed the full diff of the two outputs (the CI does not shorten
it): the runner's whole output (the left side) and the record (the right
side) are read back from it, the right side is checked against GOLDEN_1_5_1,
and the left side is given to _differences of the corrected
tests/test_v1_columns.py, which must find nothing. Read only.

    python3 -I ci_differing.py <tests folder> <folder of the job logs>
"""
import ast
import glob
import os
import re
import sys

sys.path.insert(0, sys.argv[1])
import test_v1_columns as T  # noqa: E402

STAMP = re.compile(r"^\d{4}-\d\d-\d\dT[\d:.]+Z ")
HEAD = re.compile(r"^_+ (test_v1_unchanged_below_the_limits_the_finders_return_what_1_5_1_returns\[.*\]) _+$")


def sides(path):
    """(test id, the runner's output, the record) for each failure in the
    log, from the lines of pytest's full diff: "E", nine spaces, the mark of
    difflib.ndiff ("  " both, "+ " the left only, "- " the right only, "? "
    a hint), then the text."""
    lines = [STAMP.sub("", l.rstrip("\n")) for l in open(path, encoding="utf-8", errors="replace")]
    name, i = None, 0
    while i < len(lines):
        m = HEAD.match(lines[i])
        if m:
            name = m.group(1)
        if lines[i].startswith("E         Full diff:") and name:
            left, right, j = [], [], i + 1
            while j < len(lines) and lines[j].startswith("E "):
                mark, text = lines[j][10:12], lines[j][12:]
                if mark in ("  ", "+ "):
                    left.append(text)
                if mark in ("  ", "- "):
                    right.append(text)
                j += 1
            yield name, ast.literal_eval("\n".join(left)), ast.literal_eval("\n".join(right))
            name, i = None, j
            continue
        i += 1


def numbers(a, b, acc):
    """The pairs of numbers of two outputs of the same structure."""
    if T._is_number(a) and T._is_number(b):
        acc.append((float.fromhex(a), float.fromhex(b)))
    elif isinstance(a, list) and isinstance(b, list):
        for x, z in zip(a, b):
            numbers(x, z, acc)
    elif isinstance(a, dict) and isinstance(b, dict):
        for k in a:
            if k in b:
                numbers(a[k], b[k], acc)
    return acc


def main(tests, logs):
    n = bad = 0
    worst_rel = worst_small = 0.0
    for path in sorted(glob.glob(os.path.join(logs, "*.log"))):
        for name, left, right in sides(path):
            table = name.split("[", 1)[1][:-1]
            assert right == T.GOLDEN_1_5_1[table], (path, name)
            found = T._differences(left, right)
            n += 1
            bad += bool(found)
            for a, b in numbers(left, right, []):
                if max(abs(a), abs(b)) > 1e-9:
                    worst_rel = max(worst_rel, abs(a - b) / max(abs(a), abs(b)))
                else:
                    worst_small = max(worst_small, abs(a - b))
            print("%-28s %-22s %s" % (os.path.basename(path)[:-4], table,
                                      "no difference" if not found else "DIFFERS: %s" % found))
    print("\n%d outputs of the CI that failed the comparison bit for bit, %d of them still "
          "differ under the corrected comparison" % (n, bad))
    print("the largest relative difference from the record, numbers above 1e-9: %.2e" % worst_rel)
    print("the largest absolute difference from the record, numbers below 1e-9: %.2e" % worst_small)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
