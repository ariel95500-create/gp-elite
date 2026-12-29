"""The shape seeds (trial): shapes.py finds closed forms with real exponents,
shape_seeds.py writes them as trees and places them (benchmarks/results_shapes/
PLAN.md)."""
import numpy as np
import pytest

import gp_elite.state as state
from gp_elite import symbolic_regression
from gp_elite.evaluation import evaluate_vector
from gp_elite.shape_seeds import _NEEDS, _form_tree
from gp_elite.shapes import PHI, RELU, Form, describe, shape_forms

OPS_B = {"+", "-", "*", "/", "pow"}
OPS_U = {"exp", "log", "sqrt", "tanh", "sq", "neg", "abs"}


def _data(law, n=160, seed=5, noise=0.01):
    rng = np.random.default_rng(seed)
    X = rng.uniform([1.0, 0.5, 2.0, 1.0], [6.0, 4.0, 12.0, 8.0], (n, 4))
    y = law(*X.T)
    return X, y, y + noise * np.std(y) * rng.standard_normal(n)


def _is_the_law(form, X, y):
    """The constants fitted again on the clean target, the form gives it."""
    L = np.log(np.abs(X))
    f = form.copy().fit(L - L.mean(axis=0), y, 200)
    return f.sse < 1e-9 * np.sum((y - y.mean()) ** 2)


LAWS = {
    "half-integers in a sum": lambda a, b, c, d: 0.6 * (b * c) ** -1.5 + 0.06 * d ** -1.5,
    "one real exponent": lambda a, b, c, d: 1.3 * a ** 0.7 * c ** -1.2,
    "a hard ceiling": lambda a, b, c, d: np.minimum(1.7 * a, 6.0) * np.sqrt(c),
    "a threshold": lambda a, b, c, d: 2.1 * np.maximum(0.0, a - 3.0) * b,
    "two separate effects": lambda a, b, c, d: 0.8 * a * b / (c + 2.0) + 0.5 * d,
}


@pytest.mark.parametrize("name", sorted(LAWS))
def test_the_law_is_the_best_form_under_one_per_cent_of_noise(name):
    X, clean, y = _data(LAWS[name])
    forms = shape_forms(X, y)
    assert forms and _is_the_law(forms[0], X, clean), describe(forms[0], "abcd") if forms else "no form"


def test_the_forms_do_not_depend_on_the_clock(monkeypatch):
    X, _clean, y = _data(LAWS["a hard ceiling"])
    a = [(describe(f, "abcd"), f.sse) for f in shape_forms(X, y)]
    import gp_elite.shapes as S
    ticks = iter(range(10 ** 9))
    monkeypatch.setattr(S.time, "time", lambda: 1e6 * next(ticks))      # a very slow machine
    b = [(describe(f, "abcd"), f.sse) for f in shape_forms(X, y)]
    assert a == b


def test_no_form_on_noise_nor_on_data_noisier_than_the_seeds_accept():
    rng = np.random.default_rng(0)
    X, clean, _y = _data(LAWS["two separate effects"])
    assert shape_forms(X, rng.uniform(1.0, 10.0, len(X))) == []
    assert shape_forms(X, clean + np.std(clean) * rng.standard_normal(len(X))) == []


@pytest.mark.parametrize("name", sorted(list(PHI) + list(RELU)))
def test_the_tree_of_a_shape_gives_the_shape(name):
    X = np.random.default_rng(1).uniform(0.4, 2.0, (80, 3))
    L = np.log(X)
    mean = L.mean(axis=0)
    kappa = -1.5 if name[0] == "m" else 0.1                     # (1 - u)^q needs u < 1
    th = np.array([0.5, 0.0, -1.3, kappa, 0.7, 0.0, -0.5])
    form = Form(((name,),), th, 3)
    target = form._parts(L - mean, th)[0][0]
    form.lin = np.array([1.0, 0.0])
    tree = _form_tree(form, ["X[0]", "X[1]", "X[2]"], [False] * 3, mean, OPS_B, OPS_U)
    got = np.asarray(evaluate_vector(tree, X), dtype=float)
    r = got / target if name not in RELU else (got + 1e-300)[target > 1e-6] / target[target > 1e-6]
    assert np.ptp(r) < 1e-6 * abs(np.mean(r)), name
    if name in _NEEDS:                                          # without the operator, no tree
        assert _form_tree(form, ["X[0]", "X[1]", "X[2]"], [False] * 3, mean, OPS_B, OPS_U - {_NEEDS[name]}) is None


def test_the_tree_of_a_sum_keeps_the_ratio_of_its_terms():
    X, clean, y = _data(LAWS["two separate effects"])
    L = np.log(X)
    mean = L.mean(axis=0)
    form = next(f for f in shape_forms(X, y) if len(f.terms) == 2)
    tree = _form_tree(form, ["X[%d]" % j for j in range(4)], [False] * 4, mean, OPS_B, OPS_U)
    got = np.asarray(evaluate_vector(tree, X), dtype=float)
    A = np.column_stack([got, np.ones(len(X))])
    rest = clean - A @ np.linalg.lstsq(A, clean, rcond=None)[0]
    assert np.sum(rest ** 2) < 1e-3 * np.sum((clean - clean.mean()) ** 2)


def _fit(X, y, **kw):
    return symbolic_regression(X, y, feature_names=list("abcd"), generations=4, seed=0,
                               parallel=False, verbose=False, **kw)


def test_the_engine_returns_a_threshold_law_only_with_the_shape_seeds(monkeypatch):
    X, clean, y = _data(LAWS["a threshold"], n=200)
    err = lambda r: float(np.mean((r.predict(X) - clean) ** 2) / np.var(clean))
    assert err(_fit(X, y)) < 1e-4
    monkeypatch.setattr(state, "_SHAPE_SEEDS", False)
    assert err(_fit(X, y)) > 1e-3


def test_the_stage_waits_for_the_exact_seeds_and_stays_off_under_units(monkeypatch):
    import gp_elite.search as search
    calls = []
    real = search._make_shape_seeds
    monkeypatch.setattr(search, "_make_shape_seeds", lambda *a: calls.append(real(*a)) or calls[-1])
    X, _clean, y = _data(lambda a, b, c, d: a * b / (1.0 + c / d), noise=0.0)
    _fit(X, y)                                                  # an exact binomial seed is placed
    assert calls == []
    X, _clean, y = _data(LAWS["a threshold"])
    _fit(X, y, units=["m", "s", "kg", "K"], target_units="m*s")
    assert calls == [[]]
