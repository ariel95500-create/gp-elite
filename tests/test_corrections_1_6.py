"""The tests of the corrections C6, C8 and C10 of 1.6
(benchmarks/results_1.6/PLAN.md, "The corrections C6, C8 and C10"), written
and committed before the corrections, as those of 1.5.1 were. Each test of a
correction fails on 1.5.1, for the reason the audit of 1.5 gives
(benchmarks/results_1.5/release/audit/); a test named "unchanged" passes on
1.5.1 and must still pass after the correction."""
import inspect
import json
import pickle
import sys

import numpy as np
import pytest

import gp_elite.core as core
from gp_elite import check_dimensions, memory, parallel, state, symbolic_regression
from gp_elite.core import Node


# ── C6: max2 and min2 take the dimension of their arguments ─────────────────
# Finding 6 of the audit: their dimension was computed as a product, so that
# max2 of two lengths came out in m².

@pytest.mark.parametrize("op", ["max2", "min2"])
def test_c6_of_two_lengths_is_a_length(op):
    n = Node(op, Node("X[0]"), Node("X[1]"))
    ok, msg = check_dimensions(n, {0: {"m": 1}, 1: {"m": 1}}, {"m": 1})
    assert ok, msg
    ok, msg = check_dimensions(n, {0: {"m": 1}, 1: {"m": 1}}, {"m": 2})
    assert not ok, msg


@pytest.mark.parametrize("op", ["max2", "min2"])
def test_c6_of_a_length_and_a_time_is_inconsistent(op):
    n = Node(op, Node("X[0]"), Node("X[1]"))
    ok, msg = check_dimensions(n, {0: {"m": 1}, 1: {"s": 1}})
    assert not ok, msg


def test_c6_unchanged_a_product_and_a_sum():
    prod = Node("*", Node("X[0]"), Node("X[1]"))
    ok, msg = check_dimensions(prod, {0: {"m": 1}, 1: {"m": 1}}, {"m": 2})
    assert ok, msg
    total = Node("+", Node("X[0]"), Node("X[1]"))
    ok, msg = check_dimensions(total, {0: {"m": 1}, 1: {"s": 1}})
    assert not ok, msg


# ── C8: evolve keeps what the console gave it ───────────────────────────────
# Finding 8 of the audit: evolve emptied the library of fragments, the
# co-graph and the memory of sequences at its start, just after the console
# had filled them by an import of a grammar or by the transfer between the
# problems of its benchmark.

KEY = ("c8test", "+", "left")          # a key no run makes by itself


class _Stop(Exception):
    pass


@pytest.fixture
def clean_memory():
    state.SEQ_MEM.transitions.clear()
    yield
    state.SEQ_MEM.transitions.clear()
    if hasattr(state, "_KEEP_LIBRARIES"):
        state._KEEP_LIBRARIES = False


def _first_generation_memory(monkeypatch):
    """Runs a small fit up to its first generation and returns the
    transitions of the memory of sequences that generation starts with."""
    seen = {}

    def first_island(*args, **kwargs):
        seen["transitions"] = {k: dict(v) for k, v in
                               state.SEQ_MEM.transitions.items()}
        raise _Stop

    monkeypatch.setattr(core, "evolve_island", first_island)
    X = np.random.RandomState(0).uniform(1, 3, (40, 1))
    with pytest.raises(_Stop):
        symbolic_regression(X, X[:, 0] ** 2, generations=2, parallel=False,
                            seed=0)
    monkeypatch.undo()
    return seen["transitions"]


def test_c8_an_imported_grammar_reaches_the_first_generation_once(
        monkeypatch, tmp_path, clean_memory):
    path = tmp_path / "grammar.json"
    path.write_text(json.dumps({"version": "16.0", "transitions": {
        "::".join(KEY): {"*": 4.0, "X[0]": 2.0}}}))
    assert state.SEQ_MEM.import_grammar(str(path), decay=0.5)
    first = _first_generation_memory(monkeypatch)
    assert KEY in first
    # the next run, which nothing gave a grammar, starts empty, as before
    second = _first_generation_memory(monkeypatch)
    assert KEY not in second


def test_c8_the_transfer_of_the_benchmark_reaches_the_next_problem(
        monkeypatch, clean_memory):
    state.SEQ_MEM.transitions[KEY] = {"*": 2.0}      # left by a first problem
    memory.warm_transfer()
    first = _first_generation_memory(monkeypatch)
    assert KEY in first
    assert first[KEY]["*"] < 2.0                   # decayed by the transfer


def test_c8_unchanged_a_run_after_a_run_starts_empty(monkeypatch, clean_memory):
    state.SEQ_MEM.transitions[KEY] = {"*": 2.0}      # left by an earlier run
    first = _first_generation_memory(monkeypatch)
    assert KEY not in first


# ── C10: the workers of the Syracuse mode count the usage of the features ───
# Finding 10 of the audit: in the Syracuse mode with parallel islands, the
# workers never reset their counter of usage, which stayed empty, so the
# bias towards the little-used features was off in them.

STATE_NAMES = ("_LS_SCALE_ONLY", "_DIM_UNKNOWN_CONST", "PROBE_X",
               "_USE_LINEAR_SCALING", "_SYRACUSE_MODE", "_SYRACUSE_Y_RAW",
               "_SYRACUSE_X_RAW", "_BATTERY_CSV_MODE", "_GENERIC_CSV_MODE",
               "_GENERIC_BINARY_OPS", "_GENERIC_BINARY_WEIGHTS",
               "_GENERIC_UNARY_OPS", "_GENERIC_UNARY_WEIGHTS",
               "CSV_FEATURE_NAMES", "CSV_TARGET_NAME", "_feature_usage_counter")


def _fresh_worker_counter(monkeypatch, tmp_path, syracuse):
    """Calls the initializer of a worker of the pool in this process, as a
    fresh worker would run it, and returns its counter of usage. The state
    it sets is put back after the test."""
    for name in STATE_NAMES:
        if hasattr(state, name):
            monkeypatch.setattr(state, name, getattr(state, name))
    monkeypatch.setattr(parallel, "_PW", dict(parallel._PW))
    X = np.random.RandomState(0).uniform(1, 3, (30, 4))
    path = tmp_path / "pool.pkl"
    with open(path, "wb") as fh:
        pickle.dump((X, X[:, 0], np.zeros((5, 4)), None, None), fh)
    state._feature_usage_counter = []            # as in a new process
    params = inspect.signature(parallel._parallel_worker_init).parameters
    extra = {"n_features": 4} if "n_features" in params else {}
    before = set(sys.modules)
    try:
        parallel._parallel_worker_init(str(path), False, syracuse, None, False,
                                       False, False, False, **extra)
        return list(state._feature_usage_counter)
    finally:
        for key in ("core", "gp_v20"):
            if key in sys.modules and key not in before:
                del sys.modules[key]


def test_c10_a_worker_of_the_syracuse_mode_counts_the_usage(monkeypatch, tmp_path):
    assert len(_fresh_worker_counter(monkeypatch, tmp_path, True)) == 4


def test_c10_unchanged_outside_the_syracuse_mode(monkeypatch, tmp_path):
    assert _fresh_worker_counter(monkeypatch, tmp_path, False) == []
