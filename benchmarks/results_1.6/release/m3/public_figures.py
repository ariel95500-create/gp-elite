"""The list of the public figures, for M3 of ../../PLAN_RELEASE_1.6.md ("M3,
the public figures V1 can move"), written before any figure is measured
again.

    python public_figures.py <commit> <benchmarks folder> <m2 table_columns.jsonl> \
        <tables.jsonl of record_tables.sh> > public_figures.txt

The documents are read as they stand at the commit given (git show): the two
READMEs, LIMITATIONS.md and its French version, the pages of docs/ in both
languages, the paper, the notebooks and the case studies. Each is cut into
sections at its headings, and each section into blocks (a paragraph, an item
of a list, a row of a table, the comment of a line of code); every block that
holds a digit is a block of figures. A block takes the sources of its
section, written below by hand for the English documents (SECTIONS), and
for each French document those of the section of the English one at the
same place (the script stops if the headings do not pair). Every section
that holds a figure has its sources, or the script stops.

A source is a set of tables, and the script finds the columns of each:
- the benches of the release measurements (F41, its noisy and typed
  versions, the real datasets, the frozen sets) from the table_columns.jsonl
  of M2, which reads their data;
- the TP diagnostic and TPT10, the size study of 1.5 and the bench of the
  variables, from their own data functions;
- every script, example and notebook from the record of record_tables.sh,
  which ran each of them once, every fit cut to one generation, and wrote
  the table the seed finders received and every action of V1.

V1 acts only on a table with more than six columns of one sign or more than
eight columns, as the seed finders receive it (after the normalisation and
the hold-out split). For a bench, the table of the data is read; for a
command, the table the finders received, and whether V1 acted on it, are
recorded. The output gives, for each source, its tables and their columns;
for each document, its blocks of figures with their sources; and at the end
the figures of a source where V1 can act, which M2 or the cell of M3
measures again.
"""
import json
import os
import re
import subprocess
import sys
from collections import OrderedDict, defaultdict

import numpy as np

REPO = "/home/user/gp-elite"

# ───────────────────────────────────────────────────────── the sources ──

M2_KINDS = {
    "F41": ["feyn"], "F41N": ["feyn_n1", "feyn_n10"], "U41": ["ufeyn"],
    "U41N": ["ufeyn_n1", "ufeyn_n10"], "R7": ["real", "realraw"],
    "TF78": ["tf"], "TF78U": ["utf"], "TF78N": ["tf_n1", "tf_n10"],
    "TF78NU": ["utf_n1", "utf_n10"], "TS14": ["ts"], "TR25": ["tr", "trraw"],
}
SOURCES = OrderedDict([
    ("F41", "the 41 Feynman equations of the decision bench, without noise"),
    ("F41N", "the same with 1 % and 10 % noise on the target (F41N1, F41N10)"),
    ("U41", "the 41 with their units (U41)"),
    ("U41N", "the 41 with their units and noise (U41N1, U41N10)"),
    ("R7", "the 7 real datasets of the bench: 6 standardised (R6), 7 in their units (R7raw)"),
    ("TF78", "frozen test set: 78 other Feynman equations"),
    ("TF78U", "TF78 under units"),
    ("TF78N", "TF78 with 1 % and 10 % noise (TF78N)"),
    ("TF78NU", "TF78N under units"),
    ("TS14", "frozen test set: 14 Strogatz systems"),
    ("TR25", "frozen test set: 25 real datasets, standardised and in their units"),
    ("TP", "the TP diagnostic (benchmarks/tp_diagnostic.py)"),
    ("TPT10", "its frozen set TPT10"),
    ("SIZE_ROWS", "the size study of 1.5, rows: the 41 at 100, 1,000, 10,000 and 100,000 rows"),
    ("DVAR", "the 41 with 5, 10 and 20 added variables (the size study of 1.5, and var_bench.py k5, k10, k20)"),
    ("code", "figures of the code or of the work (lines, modules, names, commits, versions, dates)"),
    ("none", "no figure measured on a table (a version, a date, a parameter, a threshold)"),
    ("author_note", "the author's note of the TP notebook (4 problems, 15 datasets): no record in the repository"),
])
# every command of record_tables.sh is a source of its own, by its label
COMMANDS = [
    "feynman15", "feynman15_none", "duel", "mystery_constant", "robust_example",
    "kepler_demo", "kepler_plot", "kepler_gif", "battery", "readme_kepler",
    "readme_fr_kepler", "usage_example", "usage_fr_example", "console_hooke",
    "formula_fuzz", "pools", "snippet_kepler30", "snippet_hooke", "snippet_coulomb",
    "snippet_torque", "snippet_optionB", "snippet_tp", "snippet_nikuradse",
    "robustness", "scale", "small_data", "bad_inputs", "nikuradse_full", "ab_ood",
    "units15", "scaling", "time_limit", "case_kepler", "case_hubble",
    "case_nikuradse", "kepler_minmax", "deduced_constant", "nb_GP_ELITE_demo",
    "nb_quickstart", "nb_quickstart_fr", "nb_tp_six_lois",
    "nb_tp_regression_symbolique", "nb_kepler_units", "nb_kepler_units_fr",
    "nb_hubble_1929", "nb_hubble_1929_fr", "nb_nikuradse_full",
    "nb_nikuradse_full_fr",
]

# ─────────────────────────────────── the sources of each section, by hand ──

KEPLER = ["readme_kepler", "readme_fr_kepler", "kepler_demo", "kepler_gif", "kepler_plot"]
CASES = ["case_kepler", "case_hubble", "case_nikuradse"]
ALL_M2 = list(M2_KINDS)
SECTIONS = {
    "README.md": [
        ("# GP_ELITE", KEPLER),
        ("## Why GP_ELITE", ["none"]),
        ("## Install", ["none"]),
        ("## Quick start", ["none"]),
        ("## What it finds, measured", ["F41", "F41N", "U41", "U41N", "TF78U", "TF78NU", "duel"]),
        ("## How the results are measured", ["code"]),
        ("## Documentation", ["none"]),
        ("## Did it fail on your data? Please say so", ["none"]),
        ("## License and citation", ["none"]),
    ],
    "LIMITATIONS.md": [
        ("# What GP_ELITE does not do", ["F41", "F41N", "U41", "R7", "TF78", "TS14", "TR25", "SIZE_ROWS", "DVAR"]),
        ("## 1. Laws it still misses", ["F41", "TF78", "TP"]),
        ("## 2. The gains are smaller away from the bench they were built for", ["F41", "TF78", "TS14"]),
        ("## 3. Noise", ["F41N", "U41N", "TP"]),
        ("## 4. Real data, out of the training range", ["R7", "TR25"]),
        ("## 5. Exact data that no seed covers", ["kepler_minmax", "F41", "time_limit", "scaling",
                                                  "robustness", "small_data", "TF78", "TS14"]),
        ("## 6. A formula that departs from its predictions", ["R7", "TR25", "F41", "F41N", "U41",
                                                               "TF78", "nb_tp_regression_symbolique"]),
        ("## 7. The same seed on another machine", ["none"]),
        ("## 8. Physical units", ["ab_ood", "U41", "nb_tp_six_lois"]),
        ("## 9. Size and kind of data", ["SIZE_ROWS", "DVAR"]),
        ("## 10. The stop under the defaults", ["F41", "F41N", "U41", "U41N", "R7"]),
        ("## 11. What 1.4 measured and left out", ["TP", "F41"]),
        ("## 12. The tables of the teaching results are simulated", ["TP", "TPT10", "TF78N"]),
    ],
    "docs/architecture.md": [
        ("# How the engine is organised", ["F41", "code"]),
        ("## The modules", ["code"]),
        ("## The shared state", ["code"]),
        ("## gp_elite.core, the door", ["code"]),
        ("## For contributors", ["code"]),
    ],
    "docs/examples.md": [
        ("# Examples", ["none"]),
        ("## Example on simulated battery-ageing data", ["battery"]),
        ("## Case studies on public data", CASES),
    ],
    "docs/features.md": [
        ("# Technical features and history", ["none"]),
        ("## Technical features", ["none"]),
        ("## What's new", ["F41", "F41N", "U41", "U41N", "SIZE_ROWS", "DVAR", "nb_tp_six_lois",
                           "TF78", "TS14", "TR25", "R7", "TF78U", "ab_ood", "code"]),
    ],
    "docs/how-it-is-made.md": [
        ("# How GP_ELITE is made", ["code"]),
        ("## Before the assistant", ["code"]),
        ("## Who does what", ["code"]),
        ("## What the history shows", ["code"]),
        ("## How it is checked", ["code"]),
        ("## Why say it", ["code"]),
    ],
    "docs/measurements.md": [
        ("# How GP_ELITE is measured", ["none"]),
        ("## The size of the data", ["scaling"]),
        ("## Is it solid?", ["F41", "R7", "TF78", "TS14", "TR25", "TF78U", "TF78N", "TF78NU"]),
        ("## What is GP_ELITE good (and less good) at?", ["feynman15", "feynman15_none", "duel",
                                                          "F41", "R7", "units15"]),
    ],
    "docs/robust.md": [
        ("# Robust regression", ["none"]),
        ("## 🛡️ Robust regression (outlier-resistant custom loss)", ["robust_example"]),
    ],
    "docs/units.md": [
        ("# Physical units", ["none"]),
        ("## ⚖️ Dimensional constraints (physical laws only)", ["ab_ood", "F41", "U41",
                                                               "mystery_constant", "deduced_constant"]),
    ],
    "docs/usage.md": [
        ("# Using GP_ELITE", ["none"]),
        ("## Is this for you?", ["none"]),
        ("## Usage", ["none"]),
        ("### One line, on your own data (console UI)", ["console_hooke"]),
        ("### Programmatically (notebooks, pipelines)", ["usage_example", "usage_fr_example",
                                                         "time_limit", "nb_tp_six_lois", "bad_inputs",
                                                         "robustness"] + ALL_M2),
        ("### Reading the result", ["F41", "R7", "feynman15", "kepler_demo"]),
        ("## Tests", ["none"]),
    ],
    "paper/paper.md": [
        ("# Summary", ["F41", "F41N", "TF78"]),
        ("# Statement of need", ["none"]),
        ("# State of the field", ["duel", "feynman15", "F41", "TF78"]),
        ("# Software design", ["ab_ood"]),
        ("# Research impact statement", ["ab_ood", "U41", "U41N", "TF78U", "TF78NU", "TF78", "TS14",
                                         "TR25", "TF78N", "mystery_constant"] + CASES),
        ("# AI usage disclosure", ["code"]),
        ("# Acknowledgements", ["none"]),
        ("# References", ["none"]),
    ],
    "examples/case_studies/README.md": [
        ("# Case studies / Études de cas", CASES),
    ],
}
FRENCH = {
    "README.fr.md": "README.md", "LIMITATIONS.fr.md": "LIMITATIONS.md",
    "docs/fr/architecture.md": "docs/architecture.md",
    "docs/fr/exemples.md": "docs/examples.md",
    "docs/fr/caracteristiques.md": "docs/features.md",
    "docs/fr/comment-il-est-fait.md": "docs/how-it-is-made.md",
    "docs/fr/mesures.md": "docs/measurements.md",
    "docs/fr/robuste.md": "docs/robust.md",
    "docs/fr/unites.md": "docs/units.md",
    "docs/fr/utilisation.md": "docs/usage.md",
}
# a notebook takes its own run, the scripts that measure its figures, and the
# benches its text quotes, for all its sections
NOTEBOOKS = {
    "GP_ELITE_demo.ipynb": ["nb_GP_ELITE_demo", "snippet_coulomb", "snippet_optionB",
                            "snippet_nikuradse", "units15", "robust_example"],
    "examples/quickstart.ipynb": ["nb_quickstart", "snippet_kepler30", "snippet_hooke",
                                  "snippet_nikuradse", "feynman15_none"],
    "examples/quickstart.fr.ipynb": ["nb_quickstart_fr", "snippet_kepler30", "snippet_hooke",
                                     "snippet_nikuradse", "feynman15_none"],
    "examples/tp_six_lois.ipynb": ["nb_tp_six_lois", "snippet_tp", "TP"],
    "examples/tp_regression_symbolique.ipynb": ["nb_tp_regression_symbolique", "author_note"],
    "examples/case_studies/kepler_units.ipynb": ["nb_kepler_units", "case_kepler"],
    "examples/case_studies/kepler_units.fr.ipynb": ["nb_kepler_units_fr", "case_kepler"],
    "examples/case_studies/hubble_1929.ipynb": ["nb_hubble_1929", "case_hubble"],
    "examples/case_studies/hubble_1929.fr.ipynb": ["nb_hubble_1929_fr", "case_hubble"],
    "examples/case_studies/nikuradse_full.ipynb": ["nb_nikuradse_full", "case_nikuradse",
                                                   "nikuradse_full"],
    "examples/case_studies/nikuradse_full.fr.ipynb": ["nb_nikuradse_full_fr", "case_nikuradse",
                                                      "nikuradse_full"],
}

# ─────────────────────────────────────────────────── the documents ──


def show(commit, path):
    return subprocess.run(["git", "-C", REPO, "show", "%s:%s" % (commit, path)],
                          capture_output=True, text=True, check=True).stdout


def blocks_of_markdown(text, first_line=1):
    """(line, heading, text) of every block of the text, and the headings in
    order. A block is a paragraph, an item of a list, a row of a table, a
    heading, or the comment of a line of code."""
    out, heads = [], []
    head = "(before the first heading)"
    cur, start, code = [], None, False

    def flush():
        nonlocal cur, start
        if cur:
            out.append((start, head, " ".join(s.strip() for s in cur)))
        cur, start = [], None

    for k, line in enumerate(text.split("\n")):
        n = first_line + k
        s = line.strip()
        if s.startswith("```"):
            flush()
            code = not code
            continue
        if code:
            if "#" in line:
                out.append((n, head, line.strip()))
            continue
        if re.match(r"#{1,6} ", s):
            flush()
            head = s
            heads.append(s)
            out.append((n, head, s))
            continue
        if not s:
            flush()
            continue
        if s.startswith("|") or re.match(r"([-*+]|\d+\.) ", s) or s.startswith(">"):
            flush()
            if s.startswith("|"):
                out.append((n, head, s))
                continue
        if start is None:
            start = n
        cur.append(line)
    flush()
    return out, heads


def blocks_of_notebook(text):
    nb = json.loads(text)
    out, heads = [], []
    for ci, c in enumerate(nb["cells"]):
        if c["cell_type"] != "markdown":
            continue
        b, h = blocks_of_markdown("".join(c["source"]))
        out += [("cell %d, line %d" % (ci, ln), hd, t) for ln, hd, t in b]
        heads += h
    return out, heads


def figures(text):
    """The numbers of a block, without the addresses and the targets of links."""
    t = re.sub(r"\]\([^)]*\)", "]", text)
    t = re.sub(r"https?://\S+", "", t)
    return re.findall(r"[-−]?\d[\d,.  ]*\d%?|[-−]?\d%?", t)


# ───────────────────────────────────────────────────────── the tables ──


def tables_m2(path):
    """kind -> {(problem, split): (columns, one sign)} from table_columns.jsonl."""
    out = defaultdict(dict)
    for line in open(path):
        r = json.loads(line)
        out[r["kind"]][(r["problem"], r["split"])] = (r["n_columns"], r["n_one_sign"])
    return out


def _one_sign(X):
    X = np.asarray(X, dtype=float)
    return int(sum(bool(np.all(X[:, c] > 0) or np.all(X[:, c] < 0)) for c in range(X.shape[1])))


def tables_tp(bench):
    sys.path.insert(0, bench)
    import tp_diagnostic as T
    out = {}
    for s in ("tp", "tpt10"):
        t = {}
        for j in T.all_jobs(exp_set=s):
            k = (j["exp"], j["n"], j["noise"], j["draw"])
            if k not in t:
                X = T.data(j["exp"], j["n"], j["noise"], j["draw"])[0]
                t[k] = (int(X.shape[1]), _one_sign(X))
        out[s.upper()] = t
    return out


def tables_size(bench):
    sys.path.insert(0, os.path.join(bench, "results_1.5", "size"))
    sys.path.insert(0, bench)
    import feynman_bench as F
    import size_bench as S
    t = {}
    for cell in ("r100", "r1000", "r10000", "r100000"):
        for i in range(len(F.PROBS)):
            X = S.data(i, cell)[0]
            t[(F.PROBS[i][0], cell)] = (int(X.shape[1]), _one_sign(X))
    return t


def tables_var(bench):
    sys.path.insert(0, os.path.join(bench, "results_1.6"))
    sys.path.insert(0, bench)
    import var_bench as V
    t = {}
    for j in V.all_jobs(["k5", "k10", "k20"]):
        k = (j["problem"], j["cell"])
        if k not in t:
            X = V.data(j["set"], j["eq"], j["cell"])[0]
            t[k] = (int(X.shape[1]), _one_sign(X))
    return t


def tables_recorded(path):
    """label -> (list of (rows, columns, one sign), number of actions of V1,
    other events)."""
    fits = defaultdict(list)
    v1 = defaultdict(int)
    other = defaultdict(list)
    for line in open(path):
        r = json.loads(line)
        if r["event"] == "table":
            fits[r["command"]].append((r["rows"], r["columns"], r["one_sign"]))
        elif r["event"] == "v1_acts":
            v1[r["command"]] += 1
        elif r["event"] != "installed":
            other[r["command"]].append(r["event"])
    return fits, v1, other


def can_act(columns, one_sign):
    return one_sign > 6 or columns > 8


# ─────────────────────────────────────────────────────────────── main ──


def main():
    commit, bench, m2_path, rec_path = sys.argv[1:5]
    m2 = tables_m2(m2_path)
    tp = tables_tp(bench)
    size = tables_size(bench)
    var = tables_var(bench)
    fits, v1, other = tables_recorded(rec_path)

    # the tables of each source
    src_tables = {}
    for s, kinds in M2_KINDS.items():
        src_tables[s] = [(k, key, c) for k in kinds for key, c in sorted(m2[k].items())]
    src_tables["TP"] = [("tp", k, c) for k, c in sorted(tp["TP"].items())]
    src_tables["TPT10"] = [("tpt10", k, c) for k, c in sorted(tp["TPT10"].items())]
    src_tables["SIZE_ROWS"] = [("size", k, c) for k, c in sorted(size.items())]
    src_tables["DVAR"] = [("var", k, c) for k, c in sorted(var.items())]
    for c in COMMANDS:
        src_tables[c] = [("run", i, (cols, one)) for i, (_r, cols, one) in enumerate(fits.get(c, []))]

    def verdict(s):
        if s in ("none", "code"):
            return "no table"
        if s == "author_note":
            return "tables unknown"
        t = src_tables.get(s, [])
        if s in COMMANDS:
            if not t:
                return "no fit recorded"
            return "V1 acted %d times" % v1[s] if v1.get(s) else "V1 never acted"
        return "V1 can act on %d tables" % sum(can_act(*c) for _k, _key, c in t) \
            if any(can_act(*c) for _k, _key, c in t) else "V1 cannot act"

    def moves(s):
        v = verdict(s)
        return v.startswith("V1 can act") or v.startswith("V1 acted")

    print("The public figures of %s, for M3 of PLAN_RELEASE_1.6.md (public_figures.py)" % commit)
    print()
    print("== The sources and their tables (columns as the seed finders receive them: "
          "V1 can act past six columns of one sign or eight columns)")
    print()
    for s in list(SOURCES) + COMMANDS:
        t = src_tables.get(s, [])
        desc = SOURCES.get(s, "the command %s of record_tables.sh" % s)
        if t:
            cols = [c[0] for _k, _key, c in t]
            ones = [c[1] for _k, _key, c in t]
            over6 = sum(1 for c in cols if c > 6)
            print("%-28s %s" % (s, desc))
            print("%-28s %d tables, %d to %d columns, at most %d of one sign, %d with more "
                  "than six columns: %s" % ("", len(t), min(cols), max(cols), max(ones), over6,
                                             verdict(s)))
            for k, key, c in t:
                if c[0] > 6:
                    print("%-30s %s %s: %d columns, %d of one sign%s"
                          % ("", k, key, c[0], c[1], "  <- V1 can act" if can_act(*c) else ""))
        else:
            print("%-28s %s: %s%s" % (s, desc, verdict(s),
                                      " (%s)" % ", ".join(sorted(set(other[s]))) if other.get(s) else ""))
    print()

    # the documents
    docs = list(SECTIONS) + list(FRENCH) + list(NOTEBOOKS)
    flagged = defaultdict(list)
    n_blocks = 0
    for d in docs:
        text = show(commit, d)
        if d.endswith(".ipynb"):
            blocks, heads = blocks_of_notebook(text)
            secmap = {h: NOTEBOOKS[d] for h in heads + ["(before the first heading)"]}
        else:
            blocks, heads = blocks_of_markdown(text)
            en = FRENCH.get(d, d)
            spec = SECTIONS[en]
            if en == d:
                got = [h for h, _s in spec]
                if got != heads:
                    sys.exit("%s: the headings are %r, the list has %r" % (d, heads, got))
            elif len(heads) != len(spec):
                sys.exit("%s: %d headings, %s has %d" % (d, len(heads), en, len(spec)))
            secmap = {h: spec[i][1] for i, h in enumerate(heads)}
            secmap["(before the first heading)"] = ["none"]
        print("== %s" % d)
        last = None
        for line, head, block in blocks:
            f = figures(block)
            if not f:
                continue
            srcs = secmap.get(head)
            if srcs is None:
                sys.exit("%s: no sources for the section %r" % (d, head))
            n_blocks += 1
            if head != last:
                print("  %s  [%s]" % (head, ", ".join(srcs)))
                last = head
            mv = [s for s in srcs if moves(s)]
            print("    %-18s %s%s" % (line, block[:150], "  <- V1: " + ", ".join(mv) if mv else ""))
            if mv:
                flagged[tuple(mv)].append((d, line, block))
        print()

    print("== The blocks of figures whose sources hold a table where V1 can act, or where it acted")
    print()
    for mv, items in sorted(flagged.items()):
        print("-- %s: %d blocks" % (", ".join(mv), len(items)))
        for d, line, block in items:
            print("   %s %s: %s" % (d, line, block[:200]))
        print()
    print("%d blocks of figures in %d documents; %d of them from a source where V1 can act or acted"
          % (n_blocks, len(docs), sum(len(v) for v in flagged.values())))


if __name__ == "__main__":
    main()
