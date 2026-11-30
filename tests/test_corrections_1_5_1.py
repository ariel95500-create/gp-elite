"""The corrections of 1.5.1 (benchmarks/results_1.5.1/PLAN.md), each from the
audit of 1.5 (benchmarks/results_1.5/release/audit/), numbered as there.

Written before the corrections, as the plan asks: every test of this file
fails on 1.5.0.
"""
import builtins
import math
import random

import numpy as np
import pytest

import gp_elite.api as api
from gp_elite import audit_pareto, check_dimensions, stability_analysis, symbolic_regression
from gp_elite.core import Node
from gp_elite.dim_search import parse_unit_string

Q = dict(generations=3, parallel=False, verbose=False)


def _data(n=60, seed=0):
    X = np.random.RandomState(seed).uniform(1, 4, (n, 2))
    return X, X[:, 0] * X[:, 1]


# 1. mse_train of a constant model is its mean squared error on the training
#    rows, without the penalty of 1,000 the fitness adds to constants.

def test_1_mse_train_of_a_constant_model_is_its_mean_squared_error():
    X, _ = _data()
    for y in (np.full(len(X), 3.0), np.random.RandomState(1).normal(0, 1, len(X))):
        r = symbolic_regression(X, y, seed=0, **Q)
        if r.size == 1:                                  # a constant model
            worst = float(np.max((np.asarray(r.predict(X)) - y) ** 2))
            assert r.mse_train <= worst + 1e-9, (r.expression, r.mse_train)
    r = symbolic_regression(X, np.full(len(X), 3.0), seed=0, **Q)
    assert r.size == 1 and r.mse_train < 1e-12


# 2. A fit leaves the caller's global random generators as they were.

@pytest.mark.parametrize("seed", [0, None])
def test_2_a_fit_leaves_the_callers_random_generators_as_they_were(seed):
    X, y = _data()
    random.seed(123)
    np.random.seed(123)
    expected = (random.random(), float(np.random.rand()))
    random.seed(123)
    np.random.seed(123)
    symbolic_regression(X, y, seed=seed, **Q)
    assert (random.random(), float(np.random.rand())) == expected


def test_2_a_call_that_raises_leaves_them_too():
    X, y = _data()
    random.seed(7)
    np.random.seed(7)
    expected = (random.random(), float(np.random.rand()))
    random.seed(7)
    np.random.seed(7)
    with pytest.raises(ValueError):
        symbolic_regression(X, y, seed=5, time_limit=-1, **Q)
    assert (random.random(), float(np.random.rand())) == expected


# 3. An integer extrapolate_feature must be the index of a column.

@pytest.mark.parametrize("k", [2, -1, 10])
def test_3_an_extrapolate_feature_out_of_range_is_refused(k):
    X, y = _data()                                       # 2 columns
    with pytest.raises(ValueError):
        symbolic_regression(X, y, seed=0, extrapolate_feature=k, **Q)


# 4. Units given as text: a group takes an exponent; a number other than the
#    1 of 1/s, and an empty group, are refused.

def _f(d):
    return {k: float(v) for k, v in d.items()}


@pytest.mark.parametrize("text,dims", [("(m/s)^2", {"m": 2, "s": -2}),
                                       ("kg*(m/s)^2", {"kg": 1, "m": 2, "s": -2}),
                                       ("(kg*m)^-1", {"kg": -1, "m": -1})])
def test_4_a_group_in_parentheses_takes_an_exponent(text, dims):
    assert _f(parse_unit_string(text)) == _f(dims)


@pytest.mark.parametrize("text", ["m*2", "10*m", "2", "()", "kg*()"])
def test_4_a_number_or_an_empty_group_is_refused(text):
    assert _f(parse_unit_string("1/s")) == {"s": -1.0}       # still accepted
    with pytest.raises(ValueError):
        parse_unit_string(text)


# 5. check_dimensions and audit_pareto read a feature given as Xi or by its
#    name, and units given as text; a key that names no feature is refused.

def test_5_check_dimensions_reads_Xi_and_names_and_units_as_text():
    n = Node("X[0]")
    assert check_dimensions(n, {"X0": {"kg": 1}}, {"kg": 1})[0]
    assert check_dimensions(n, {"mass": "kg"}, "kg", feature_names=["mass"])[0]
    assert not check_dimensions(n, {"mass": "kg"}, "m", feature_names=["mass"])[0]


def test_5_check_dimensions_refuses_a_key_that_names_no_feature():
    with pytest.raises(ValueError):
        check_dimensions(Node("X[0]"), {"mass": {"kg": 1}}, {"kg": 1})


def test_5_audit_pareto_reads_units_as_text_and_the_names_of_the_result():
    X, y = _data()
    r = symbolic_regression(X, y, seed=0, feature_names=["mass", "speed"], **Q)
    rows = audit_pareto(r, {"mass": "kg", "speed": "m/s"}, "kg*m/s", verbose=False)
    assert rows and any(row["ok"] for row in rows)


# 7. stability_analysis says why every run failed, and carries median_r2.

def test_7_stability_analysis_says_why_every_run_failed():
    X, y = _data(40)
    res = stability_analysis(X, y, n_bootstrap=2, operators="phsyical",
                             generations=2, parallel=False, verbose=False)
    assert res["n_bootstrap"] == 0
    assert math.isnan(res["median_r2"])
    assert "phsyical" in res["error"]


# 9. Option 7 of the console reaches the API of the installed package, from a
#    folder that holds no api.py.

class _Reached(Exception):
    pass


def test_9_option_7_of_the_console_reaches_the_api_of_the_package(tmp_path, monkeypatch):
    t = np.arange(1.0, 21.0)
    (tmp_path / "trend.csv").write_text("t,y\n" + "\n".join("%g,%g" % (a, 2 * a + 1) for a in t))
    answers = iter(["7", str(tmp_path / "trend.csv"), "y", "t", "h", "1"])
    monkeypatch.setattr(builtins, "input", lambda *a, **k: next(answers, ""))
    calls = []

    def reached(*args, **kwargs):
        calls.append(kwargs)
        raise _Reached

    monkeypatch.setattr(api, "symbolic_regression", reached)
    monkeypatch.chdir(tmp_path)
    from gp_elite.console import _interactive_menu
    try:
        _interactive_menu()
    except _Reached:
        pass
    assert calls and calls[0]["extrapolate_feature"] == "t"


# ---------------------------------------------------------------------------
# After M5 of 1.5.1 (benchmarks/results_1.5.1/release/M5_review1.md and
# M5_review2.md): what the first candidate (f3eb5d3) left undone, and tests
# that hold each correction more tightly. Written before their corrections:
# each test below fails on 1.5.0; those of the cases left undone fail on the
# first candidate too.

# 1. mse_train and mse_validation of a constant model add up to its error on
#    all the rows: the hold-out of 60 rows at 0.2 is 12 rows.

def test_1_the_errors_of_a_constant_model_add_up_over_the_rows():
    X, _ = _data()
    y = np.random.RandomState(1).normal(0, 1, len(X))
    r = symbolic_regression(X, y, seed=0, **Q)
    assert r.size == 1, r.expression                 # the model is a constant
    every = float(np.mean((np.asarray(r.predict(X)) - y) ** 2))
    assert 48 * r.mse_train + 12 * r.mse_validation == pytest.approx(60 * every, rel=1e-9)


# 3. A bool or a number that is not an integer is not the index of a column.

@pytest.mark.parametrize("k", [True, False, np.True_, 1.9, 0.5, 1.0])
def test_3_a_bool_or_a_float_is_refused(k):
    X, y = _data()
    with pytest.raises(ValueError):
        symbolic_regression(X, y, seed=0, extrapolate_feature=k, **Q)


# 4. An operator where a unit is expected is refused, as a number is; a ')'
#    after an operator too.

@pytest.mark.parametrize("text", ["(*)", "(/)", "(^)", "(*)*m", "m/(/)", "(m*)", "(kg/)"])
def test_4_an_operator_where_a_unit_is_expected_is_refused(text):
    with pytest.raises(ValueError):
        parse_unit_string(text)


# 5. A key past the last column names no feature, when the number of
#    features is known: given by feature_names=, and always in audit_pareto.

@pytest.mark.parametrize("key", [2, "2", "X2", "X[2]", 5])
def test_5_a_key_past_the_last_column_is_refused_when_the_names_are_known(key):
    with pytest.raises(ValueError):
        check_dimensions(Node("X[0]"), {0: "kg", key: "m"}, "kg",
                         feature_names=["mass", "speed"])


def test_5_audit_pareto_refuses_a_key_past_the_last_column():
    X, y = _data()
    r = symbolic_regression(X, y, seed=0, **Q)
    with pytest.raises(ValueError):
        audit_pareto(r, {"X1": "kg", "X2": "m/s"}, verbose=False)   # keys from 1


def test_5_the_names_are_read_in_their_order_and_the_formula_both_ways():
    ratio = Node("/", Node("X[0]"), Node("X[1]"))
    units = {"mass": "kg", "speed": "m/s"}
    assert check_dimensions(ratio, units, "kg*s/m", feature_names=["mass", "speed"])[0]
    assert check_dimensions(ratio, units, "m/(s*kg)", feature_names=["speed", "mass"])[0]
    assert not check_dimensions(ratio, units, "kg*s/m", feature_names=["speed", "mass"])[0]


def test_5_a_negative_index_and_Xi_beyond_nine():
    with pytest.raises(ValueError):
        check_dimensions(Node("X[0]"), {-1: "kg"})
    names = ["v%d" % i for i in range(11)]
    assert check_dimensions(Node("X[10]"), {"X10": "kg"}, "kg", feature_names=names)[0]


def test_5_the_message_of_a_key_that_names_no_feature():
    X, y = _data()
    r = symbolic_regression(X, y, seed=0, feature_names=["mass", "speed"], **Q)
    with pytest.raises(ValueError) as e:
        audit_pareto(r, {"mass": "kg", "sped": "m/s"}, verbose=False)
    assert "sped" in str(e.value) and "feature_names=" not in str(e.value)
    with pytest.raises(ValueError, match="names no feature"):
        check_dimensions(Node("X[0]"), {"X²": "kg"})         # a superscript two


# 7. The first exception is the one kept and printed; with no run asked,
#    nothing failed.

def test_7_the_first_exception_is_kept_and_printed(monkeypatch, capsys):
    import gp_elite.stability as st
    n = iter(range(10))

    def fails(*args, **kwargs):
        raise ValueError("run %d failed" % next(n))

    monkeypatch.setattr(st, "symbolic_regression", fails)
    X, y = _data(40)
    res = st.stability_analysis(X, y, n_bootstrap=3, verbose=True)
    assert res["error"] == "ValueError: run 0 failed"
    assert "run 0 failed" in capsys.readouterr().out


def test_7_no_run_asked_is_not_a_failure(capsys):
    X, y = _data(40)
    res = stability_analysis(X, y, n_bootstrap=0, verbose=True)
    assert res["n_bootstrap"] == 0 and math.isnan(res["median_r2"])
    assert "error" not in res
    assert "failed" not in capsys.readouterr().out


# 9. Option 7 runs to its end, the fit made small, on a table of 20 rows,
#    which has no hold-out (no R² of validation).

def test_9_option_7_runs_to_its_end_on_a_small_table(tmp_path, monkeypatch, capsys):
    t = np.arange(1.0, 21.0)
    (tmp_path / "trend.csv").write_text("t,y\n" + "\n".join("%g,%g" % (a, 2 * a + 1) for a in t))
    answers = iter(["7", str(tmp_path / "trend.csv"), "y", "t", "h", "1"])
    monkeypatch.setattr(builtins, "input", lambda *a, **k: next(answers, ""))
    real = api.symbolic_regression

    def small(*args, **kwargs):
        kwargs.update(generations=3, parallel=False)
        return real(*args, **kwargs)

    monkeypatch.setattr(api, "symbolic_regression", small)
    monkeypatch.chdir(tmp_path)
    from gp_elite.console import _interactive_menu
    _interactive_menu()
    out = capsys.readouterr().out
    assert "FORECAST RESULT" in out and "Projection beyond the data" in out
