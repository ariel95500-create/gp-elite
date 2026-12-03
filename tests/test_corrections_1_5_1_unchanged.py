"""What the corrections of 1.5.1 must not change (benchmarks/results_1.5.1/
release/M5_review2.md): behaviours of 1.5.0 that the first candidate of 1.5.1
(f3eb5d3) changed without saying so. Written before their corrections: each
test passes on 1.5.0 and fails on the first candidate.
"""
import inspect
import types
import warnings

import numpy as np
import pytest

import gp_elite.api as api
from gp_elite import GPEliteRegressor, audit_pareto, check_dimensions, symbolic_regression
from gp_elite.core import Node
from gp_elite.dim_search import parse_unit_string

Q = dict(generations=3, parallel=False, verbose=False)


def _data(n=60, seed=0):
    X = np.random.RandomState(seed).uniform(1, 4, (n, 2))
    return X, X[:, 0] * X[:, 1]


# 2. Saving and restoring the caller's generators must not move the warning
#    of an inexact formula, nor hide the signature.

@pytest.fixture
def inexact_formula(monkeypatch):
    real = api._formula.raw_formula

    def inexact(*args, **kwargs):
        rf = real(*args, **kwargs)
        rf.exact, rf.rows_off, rf.max_error = False, 2, 0.5
        return rf

    monkeypatch.setattr(api._formula, "raw_formula", inexact)


def _warning_file(call):
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        call()
    files = [w.filename for w in caught if "departs from predict()" in str(w.message)]
    assert files
    return files[0]


def test_2_the_warning_of_an_inexact_formula_names_the_callers_line(inexact_formula):
    X, y = _data()
    assert _warning_file(lambda: symbolic_regression(X, y, seed=0, **Q)) == __file__


def test_2_through_the_estimator_it_names_the_estimator(inexact_formula):
    X, y = _data()
    f = _warning_file(lambda: GPEliteRegressor(generations=3, parallel=False).fit(X, y))
    assert f.endswith("sklearn_api.py")


def test_2_the_signature_is_the_function_s_own():
    spec = inspect.getfullargspec(symbolic_regression)
    assert spec.args == ["X", "y", "feature_names"] and spec.varargs is None
    assert symbolic_regression.__kwdefaults__["seed"] is None
    assert symbolic_regression.__code__.co_name == "symbolic_regression"


# 4. A malformed text that 1.5.0 refused stays refused.

def test_4_an_operator_raised_to_a_power_stays_refused():
    with pytest.raises(ValueError):
        parse_unit_string("(*)^2")


# 5. Units that are not a text are read as 1.5.0 read them; a key written in
#    digits is a column index, as in 1.5.0.

def test_5_units_given_as_pairs_or_as_a_mapping_are_read_as_before():
    n = Node("X[0]")
    assert check_dimensions(n, {0: [("kg", 1)]}, {"kg": 1})[0]
    kg = types.MappingProxyType({"kg": 1})
    assert check_dimensions(n, {0: kg}, kg)[0]


def test_5_a_key_in_digits_is_a_column_index():
    ratio = Node("/", Node("X[1]"), Node("X[0]"))
    result = types.SimpleNamespace(feature_names=["1", "0"], pareto=None, node=ratio,
                                   size=3, expression="X1 / X0")
    rows = audit_pareto(result, {"1": {"kg": 1}, "0": {"m": 1, "s": -1}},
                        {"kg": 1, "m": -1, "s": 1}, verbose=False)
    assert rows[0]["ok"], rows
