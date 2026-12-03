"""The reading of outputs.jsonl: for each NumPy and each setting of the
processor, whether 1.5.1 and V1 give the same outputs bit for bit, and how
far each is from the numbers recorded in GOLDEN_1_5_1 (NumPy 2.4.6, this
machine's default kernels).

    python3 -I summary.py <test_v1_columns.py> outputs.jsonl
"""
import json
import sys


def golden(path):
    text = open(path).read()
    return json.loads(text.split('GOLDEN_1_5_1 = json.loads("""')[1].split('""")')[0])


def is_number(o):
    return isinstance(o, str) and o.startswith(("0x", "-0x"))


def walk(a, b, acc):
    """True when everything but the numbers is equal; the pairs of numbers
    go to acc."""
    if is_number(a) and is_number(b):
        acc.append((float.fromhex(a), float.fromhex(b)))
        return True
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all([walk(x, z, acc) for x, z in zip(a, b)])
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all([walk(a[k], b[k], acc) for k in a])
    return a == b


def main(test_file, path):
    G = golden(test_file)
    recs = [json.loads(l) for l in open(path) if l.strip()]
    by = {(r["numpy"], r["setting"], r["engine"]): r for r in recs}
    worst_rel, worst_small = 0.0, 0.0
    print("%-7s %-74s %-22s %-10s %-10s %s" % ("NumPy", "setting", "1.5.1 = V1 bit for bit",
                                               "structure", "numbers", "differing from the record"))
    for (np_v, setting, engine), r in sorted(by.items()):
        if engine != "V1":
            continue
        other = by.get((np_v, setting, "1.5.1"))
        acc = []
        same_structure = walk(r["out"], G, acc)
        differing = [(a, b) for a, b in acc if a != b]
        for a, b in differing:
            if max(abs(a), abs(b)) > 1e-9:
                worst_rel = max(worst_rel, abs(a - b) / max(abs(a), abs(b)))
            else:
                worst_small = max(worst_small, abs(a - b))
        print("%-7s %-74s %-22s %-10s %-10d %d" % (
            np_v, setting, "yes" if other and other["out"] == r["out"] else "NO",
            "same" if same_structure else "DIFFERENT", len(acc), len(differing)))
    print("\nthe largest relative difference from the record, numbers above 1e-9: %.2e" % worst_rel)
    print("the largest absolute difference from the record, numbers below 1e-9: %.2e" % worst_small)
    print("records: %d; engines: %s" % (len(recs), sorted({(r["engine"], r["engine_file"]) for r in recs})))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
