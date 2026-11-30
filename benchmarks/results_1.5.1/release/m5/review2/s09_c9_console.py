"""M5, review 2, correction 9: option 7 of the console, run to its end.

The menu is driven by scripted answers (option 7, the CSV, target y, axis
t, direction h, 1 restart), from an empty folder that holds no api.py,
through the entry point of the `gp-elite` command (gp_elite.cli.main). The
real symbolic_regression runs, made small: it is wrapped to force
generations=3 and parallel=False, everything else as option 7 passes it.
Four CSVs: 20 rows (as in test_9), 29, 30 and 60 rows.

    python s09_c9_console.py WORKDIR
"""
import builtins
import contextlib
import io
import os
import sys
import traceback
import warnings

import numpy as np


def main(work):
    import gp_elite
    import gp_elite.api as api
    from gp_elite import cli
    warnings.simplefilter("ignore")
    print("engine", gp_elite.__version__)
    os.makedirs(work, exist_ok=True)
    os.chdir(work)
    print("folder %s holds api.py: %s" % (work, os.path.exists("api.py")))
    real = api.symbolic_regression
    seen = []

    def small(*a, **k):
        seen.append({x: k[x] for x in ("generations", "restarts", "extrapolate_feature", "extrapolate_direction")
                     if x in k})
        k.update(generations=3, parallel=False)
        return real(*a, **k)
    api.symbolic_regression = small
    for n in (20, 29, 30, 60):
        t = np.arange(1.0, n + 1.0)
        path = os.path.join(work, "trend_%d.csv" % n)
        with open(path, "w") as fh:
            fh.write("t,y\n" + "\n".join("%g,%g" % (a, 2 * a + 1) for a in t))
        answers = iter(["7", path, "y", "t", "h", "1"])
        builtins.input = lambda *a, **k: next(answers, "")
        seen.clear()
        out = io.StringIO()
        err = None
        with contextlib.redirect_stdout(out):
            try:
                cli.main()
            except SystemExit as e:
                err = "SystemExit(%r), the exit status of the command" % (e.code,)
            except BaseException as e:      # noqa: B902
                err = "%s: %s | at %s" % (type(e).__name__, e,
                                          traceback.extract_tb(e.__traceback__)[-1].line)
        lines = [l.rstrip() for l in out.getvalue().splitlines() if l.strip()]
        keep = [l for l in lines if any(s in l for s in ("[ERROR]", "Model", "R²", "→", "Done in", "FORECAST",
                                                         "points |", "ERREUR", "Error:", "TypeError"))]
        print("\n-- %d rows: symbolic_regression reached: %s %s" % (n, bool(seen), seen[:1]))
        for l in keep:
            print("   " + l)
        print("   ended with: %s" % (err or "a normal return"))
    api.symbolic_regression = real


if __name__ == "__main__":
    main(sys.argv[1])
