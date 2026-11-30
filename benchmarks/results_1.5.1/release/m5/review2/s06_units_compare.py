"""M5, review 2, correction 4: compare what 1.5.0 (A) and 1.5.1 (B) make of
the same unit texts (outputs of s06_units_eval.py).

Every text falls in one of four classes. For the texts that 1.5.0 parses
and 1.5.1 refuses, the reason is checked independently of the parser: each
must hold, outside an exponent, a number other than 1 (where a unit is
expected), an empty group '()', or a ')' right after an operator or a '('
(the claims of the plan and the commit). For the texts that 1.5.1 parses
and 1.5.0 refuses, each must hold a group followed by '^'.

    python s06_units_compare.py A.json B.json
"""
import json
import re
import sys

TOK = re.compile(r"[A-Za-z_]+|-?\d+(?:\.\d+)?|[*/^()]")


def reasons(t):
    toks = TOK.findall(t)
    out = set()
    for i, tok in enumerate(toks):
        prev = toks[i - 1] if i else None
        if re.fullmatch(r"-?\d+(?:\.\d+)?", tok) and tok != "1" and prev != "^":
            out.add("a number where a unit is expected")
        if tok == ")" and prev == "(":
            out.add("an empty group")
        if tok == ")" and prev in ("*", "/", "^", None):
            out.add("a ')' after an operator or first")
    return out


def main(fa, fb):
    a, b = json.load(open(fa)), json.load(open(fb))
    pa, pb = a["parse"], b["parse"]
    assert set(pa) == set(pb)
    ok = lambda v: isinstance(v, dict)
    same = [t for t in pa if ok(pa[t]) and ok(pb[t]) and pa[t] == pb[t]]
    changed = [t for t in pa if ok(pa[t]) and ok(pb[t]) and pa[t] != pb[t]]
    refused = [t for t in pa if ok(pa[t]) and not ok(pb[t])]
    newly = [t for t in pa if not ok(pa[t]) and ok(pb[t])]
    both_err = [t for t in pa if not ok(pa[t]) and not ok(pb[t])]
    print("%s against %s: %d texts" % (a["engine"], b["engine"], len(pa)))
    print("  parsed by both, the same dimension:      %7d" % len(same))
    print("  parsed by both, another dimension:       %7d  %s" % (len(changed), changed[:10]))
    print("  parsed by 1.5.0, refused by 1.5.1:       %7d" % len(refused))
    print("  refused by 1.5.0, parsed by 1.5.1:       %7d" % len(newly))
    print("  refused by both:                         %7d" % len(both_err))
    # the refusals, by reason; any without one of the three reasons is listed
    by = {}
    unexplained = []
    bogus = 0
    for t in refused:
        r = reasons(t)
        if not r:
            unexplained.append(t)
        for x in r:
            by[x] = by.get(x, 0) + 1
        keys = list(pa[t])
        if any(re.fullmatch(r"-?\d+(?:\.\d+)?|\)", k) for k in keys):
            bogus += 1
    print("\nthe refusals of 1.5.1 among the texts 1.5.0 parsed, by reason (a text may have several):")
    for x, n in sorted(by.items()):
        print("  %-36s %7d" % (x, n))
    print("  with none of these reasons:          %7d  %s" % (len(unexplained), unexplained[:20]))
    print("  of the refused, 1.5.0 gave a dimension named by a number or ')': %d; a dimension without one: %d"
          % (bogus, len(refused) - bogus))
    clean = [t for t in refused if not any(re.fullmatch(r"-?\d+(?:\.\d+)?|\)", k) for k in pa[t])]
    print("  examples of the latter (the numbers cancel, or a group is raised to a power):")
    for t in sorted(clean, key=len)[:12]:
        print("     %-14r 1.5.0 %-34s 1.5.1 %s" % (t, pa[t], pb[t][:70]))
    print("\nthe texts 1.5.1 parses and 1.5.0 refused: all hold a group followed by '^': %s"
          % all(re.search(r"\)\^", t) for t in newly))
    for t in sorted(newly, key=len)[:8]:
        print("     %-14r 1.5.0 %-50s 1.5.1 %s" % (t, pa[t][:50], pb[t]))
    # what 1.5.1 still accepts and turns into a dimension named by something
    # that is not a unit (an operator, a parenthesis or a number)
    word = re.compile(r"[A-Za-z_]+")
    odd_b = [t for t in pa if ok(pb[t]) and any(not word.fullmatch(k) for k in pb[t])]
    odd_both = [t for t in odd_b if ok(pa[t])]
    odd_new = [t for t in odd_b if not ok(pa[t])]
    print("\ntexts 1.5.1 accepts with a dimension named by an operator, a parenthesis or a number: %d"
          " (accepted the same way by 1.5.0: %d; refused by 1.5.0: %d)" % (len(odd_b), len(odd_both), len(odd_new)))
    for t in sorted(odd_b, key=lambda t: (len(t), t))[:16]:
        print("     %-12r 1.5.0 %-40s 1.5.1 %s" % (t, str(pa[t])[:40], pb[t]))
    print("\nhand-written texts:")
    from s06_units_eval import HAND
    for t in HAND:
        if pa[t] != pb[t]:
            print("  %-14r 1.5.0 %-45s | 1.5.1 %s" % (t, str(pa[t])[:45], str(pb[t])[:80]))
        else:
            print("  %-14r both  %s" % (t, str(pa[t])[:80]))
    print("\nthe units= argument of a fit (normalize_units_arg), 2 features:")
    for k in a["units_arg"]:
        print("  units=%-38s 1.5.0 %s\n  %-44s 1.5.1 %s" % (k, a["units_arg"][k][:90], "", b["units_arg"][k][:90]))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
