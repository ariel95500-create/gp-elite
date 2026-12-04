"""A notebook, or a block of code of a page, as a script, for the recorder of
the tables of M3 (record_tables.sh).

    python nb_script.py notebook <file.ipynb> <out.py>
    python nb_script.py block <file.md> <marker> <out.py>

A notebook: its code cells in order, without the lines that start with "!"
or "%" (the installation and the magics of Jupyter), each cell run in one
shared namespace, a cell that fails reported and the next cells run (the
cells that ask for a file to upload fail outside Colab). A page: the first
block of Python after the marker, run as it stands.
"""
import json
import sys

HEAD = '''import sys
G = {"__name__": "__main__", "display": print}
CELLS = %s
for i, src in CELLS:
    try:
        exec(compile(src, "<cell %%d>" %% i, "exec"), G)
    except Exception as e:  # noqa: BLE001
        print("[cell %%d] %%s: %%s" %% (i, type(e).__name__, e))
        sys.stdout.flush()
'''


def notebook(path, out):
    nb = json.load(open(path, encoding="utf-8"))
    cells = []
    for i, c in enumerate(nb["cells"]):
        if c["cell_type"] != "code":
            continue
        lines = "".join(c["source"]).split("\n")
        keep = [ln for ln in lines if not ln.lstrip().startswith(("!", "%"))]
        cells.append((i, "\n".join(keep) + "\n"))
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(HEAD % repr(cells))


def block(path, marker, out):
    text = open(path, encoding="utf-8").read()
    i = text.index(marker)
    i = text.index("```python\n", i) + len("```python\n")
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(text[i:text.index("```", i)])


if __name__ == "__main__":
    if sys.argv[1] == "notebook":
        notebook(sys.argv[2], sys.argv[3])
    else:
        block(sys.argv[2], sys.argv[3], sys.argv[4])
