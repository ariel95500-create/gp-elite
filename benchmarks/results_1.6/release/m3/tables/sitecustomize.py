"""The tables behind the public figures, for the list of M3
(../../../PLAN_RELEASE_1.6.md, "M3, the public figures V1 can move").

With this folder on PYTHONPATH and M3_TABLES_LOG set, every fit a command
runs writes one line to that log: the table the seed finders receive (its
rows, its columns, and how many of them keep one sign), as evolve passes it
to them, after the normalisation and the hold-out split. And every time V1
acts, that is every time gp_elite.seeds._v1_first ranks columns because a
finder is past its limit, one more line says so. V1 changes nothing else: a
fit where it never acts is the fit of 1.5.1, operation for operation
(tests/test_v1_columns.py).

Every fit is cut to one generation and runs its islands in sequence, so that
the commands of the public figures run in minutes. Neither changes the table
or the seeds: the seeds are placed before the first generation, from the
table alone. No figure is read from these runs. The fits of gplearn
(benchmarks/duel.py) are cut to one generation of 50 programs.

M3_TABLES_LABEL names the command in the log.
"""
import json
import os

LOG = os.environ.get("M3_TABLES_LOG")
LABEL = os.environ.get("M3_TABLES_LABEL", "")


def _write(rec):
    rec = dict(rec, command=LABEL, pid=os.getpid())
    with open(LOG, "a") as fh:
        fh.write(json.dumps(rec) + "\n")


def _shape(X):
    import numpy as np
    X = np.asarray(X, dtype=float)
    if X.ndim == 1:
        X = X.reshape(-1, 1)
    one = int(sum(bool(np.all(X[:, c] > 0) or np.all(X[:, c] < 0))
                  for c in range(X.shape[1])))
    return int(X.shape[0]), int(X.shape[1]), one


def _install_gp_elite():
    import gp_elite
    import gp_elite.console as console
    import gp_elite.core as core
    import gp_elite.search as search
    import gp_elite.seeds as seeds

    v1_first = seeds._v1_first

    def _v1_first(X, y, cols, limit):
        first = v1_first(X, y, cols, limit)
        if first is not None:
            rows, columns, one = _shape(X)
            _write(dict(event="v1_acts", rows=rows, columns=columns, one_sign=one,
                        finder_columns=len(cols), limit=limit))
        return first

    seeds._v1_first = _v1_first

    power_law = search._make_power_law_seeds

    def _make_power_law_seeds(xs, ys, cfg, *args, **kwargs):
        try:
            rows, columns, one = _shape(xs)
            _write(dict(event="table", rows=rows, columns=columns, one_sign=one,
                        units=getattr(cfg, "FEAT_DIMS", None) is not None,
                        csv_mode=bool(getattr(gp_elite.state, "_GENERIC_CSV_MODE", False))))
        except Exception as e:                       # noqa: BLE001
            _write(dict(event="table_unread", error=repr(e)))
        return power_law(xs, ys, cfg, *args, **kwargs)

    search._make_power_law_seeds = _make_power_law_seeds
    search._parallel_enabled = lambda cfg: False

    evolve = search.evolve

    def _evolve(func, cfg, *args, **kwargs):
        cfg.GENERATIONS = 1
        return evolve(func, cfg, *args, **kwargs)

    for m in (search, core, console):
        if getattr(m, "evolve", None) is evolve:
            m.evolve = _evolve
    _write(dict(event="installed", version=gp_elite.__version__))


def _install_gplearn():
    from gplearn.genetic import SymbolicRegressor
    fit = SymbolicRegressor.fit

    def _fit(self, *args, **kwargs):
        self.generations = 1
        self.population_size = 50
        return fit(self, *args, **kwargs)

    SymbolicRegressor.fit = _fit


def _install_pmlb():
    """The notebooks read a dataset of PMLB from its address on GitHub: it is
    read from the data cache of the campaigns instead (M3_PMLB_CACHE), the
    same file, so that the runs need no network."""
    cache = os.environ.get("M3_PMLB_CACHE")
    if not cache:
        return
    import pandas as pd
    read_csv = pd.read_csv
    prefix = "https://github.com/EpistasisLab/pmlb/raw/master/datasets/"

    def _read_csv(src, *args, **kwargs):
        if isinstance(src, str) and src.startswith(prefix):
            local = os.path.join(cache, src.rsplit("/", 1)[1])
            if os.path.exists(local):
                _write(dict(event="pmlb_from_cache", url=src))
                src = local
        return read_csv(src, *args, **kwargs)

    pd.read_csv = _read_csv


if LOG:
    try:
        _install_gp_elite()
    except Exception as e:                           # noqa: BLE001
        _write(dict(event="install_failed", error=repr(e)))
    try:
        _install_gplearn()
    except ImportError:
        pass
    _install_pmlb()
