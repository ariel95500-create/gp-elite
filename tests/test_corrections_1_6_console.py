"""The tests of the corrections C11 and C12 of 1.6, two faults of mode 5 of
the console (Syracuse) found beside the report of C10
(benchmarks/results_1.6/c10/console_bugs.txt) and corrected in 1.6 by the
author's decision of 4 December 2026 (benchmarks/results_1.6/PLAN.md),
written and committed before the corrections. Each test of a correction
fails on 1.5.1; a test named "unchanged" passes on 1.5.1 and must still pass
after the corrections.

The search itself is not run: evolve is replaced by a stand-in, as the tests
of option 7 of the console replace the API (tests/test_corrections_1_5_1.py).
What mode 5 leaves in the global state (the Syracuse mode, its series, the
libraries) is put back after each test."""
import builtins
import json
import re

import pytest

from gp_elite import console, evaluation, state
from gp_elite.core import Node
from gp_elite.datasets import _collatz_flight_time


class _Reached(Exception):
    pass


@pytest.fixture
def mode5(tmp_path, monkeypatch):
    """Runs mode 5 of the console in tmp_path, N_MAX 100, the ultrafast mode;
    returns what the stand-in of evolve saw."""
    for name in ("_SYRACUSE_MODE", "_SYRACUSE_X_RAW", "_SYRACUSE_Y_RAW",
                 "_SYRACUSE_FEAT_MINS", "_SYRACUSE_FEAT_MAXS", "_KEEP_LIBRARIES"):
        monkeypatch.setattr(state, name, getattr(state, name, None), raising=False)
    monkeypatch.setitem(evaluation._HOT_ZONES, "SYRACUSE",
                        evaluation._HOT_ZONES.get("SYRACUSE"))
    monkeypatch.chdir(tmp_path)
    answers = iter(["5", "100", "u", ""])
    monkeypatch.setattr(builtins, "input", lambda *a, **k: next(answers, ""))
    seen = {}

    def run(stop_at_search=False):
        def evolve(func, cfg, problem_key="1", X_override=None, y_override=None, **kw):
            seen.update(X=X_override, y=y_override, problem_key=problem_key,
                        transitions=dict(state.SEQ_MEM.transitions),
                        keep=state._KEEP_LIBRARIES)
            if stop_at_search:
                raise _Reached
            return Node("X[2]"), X_override, y_override
        monkeypatch.setattr(console, "evolve", evolve)
        try:
            console._interactive_menu()
        except _Reached:
            pass
        return seen

    yield run
    state.SEQ_MEM.transitions.clear()
    state.FRAGMENT_LIB.fragments.clear()


# ── C11: the verification on a few famous values ────────────────────────────
# It built 4 features for each n while the dataset has 10: IndexError after
# the final result, and the grammar of the run was never exported.

def _rows(out):
    part = out.split("Verification on a few famous values:")[1]
    rows = {}
    for line in part.splitlines():
        m = re.match(r"^\s+(\d+)\s+(\d+)\s+(-?[\d.]+)\s+(-?[\d.]+)\s*$", line)
        if m:
            rows[int(m.group(1))] = (int(m.group(2)), float(m.group(3)), float(m.group(4)))
        elif rows and line.strip() == "":
            break
    return rows


def test_c11_mode_5_checks_the_famous_values_on_the_features_of_the_dataset(mode5, capsys, tmp_path):
    seen = mode5()
    out = capsys.readouterr().out
    rows = _rows(out)
    assert sorted(rows) == [2, 3, 6, 7, 27, 97]
    assert rows[27][0] == 111 and rows[97][0] == 118
    X = seen["X"]
    y_min, y_max = float(state._SYRACUSE_Y_RAW.min()), float(state._SYRACUSE_Y_RAW.max())
    for n, (true_ft, pred, err) in rows.items():
        assert true_ft == _collatz_flight_time(n)
        # the stand-in model is X[2]: its value on the row of n, in steps
        expected = y_min + (float(X[n - 2, 2]) + 2.0) / 4.0 * (y_max - y_min)
        assert pred == pytest.approx(expected, abs=0.006)
        assert err == pytest.approx(abs(expected - true_ft), abs=0.011)


def test_c11_mode_5_exports_its_grammar_at_the_end(mode5, capsys, tmp_path):
    mode5()
    out = capsys.readouterr().out
    assert "[META] Grammars exported" in out
    assert (tmp_path / "grammar_meta_SYRACUSE.json").exists()
    assert (tmp_path / "grammar_shared_base.json").exists()


# ── C12: a grammar left in the folder ───────────────────────────────────────
# With a file grammar_shared_base.json in the folder (mode 4 writes one),
# mode 5 stopped before its search: its test read nd_key, which only mode 4
# sets.

def test_c12_mode_5_loads_the_shared_grammar_of_the_folder(mode5, capsys, tmp_path):
    grammar = {"version": "16.0", "n_transitions": 2,
               "transitions": {"*::+::left": {"X[0]": 3.0, "*": 1.0},
                               "root::root::unary": {"+": 2.0}}}
    (tmp_path / "grammar_shared_base.json").write_text(json.dumps(grammar))
    seen = mode5(stop_at_search=True)
    out = capsys.readouterr().out
    assert seen.get("problem_key") == "SYRACUSE"
    assert "[TRANSFER] Structural grammar loaded" in out
    assert ("*", "+", "left") in seen["transitions"]
    assert seen["keep"] is True


def test_c12_unchanged_without_a_grammar_in_the_folder_mode_5_loads_none(mode5, capsys):
    seen = mode5(stop_at_search=True)
    out = capsys.readouterr().out
    assert seen.get("problem_key") == "SYRACUSE"
    assert "[TRANSFER]" not in out
    assert not seen["keep"]
