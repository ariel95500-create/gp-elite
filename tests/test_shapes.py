"""The shape seeds (trial): shapes.py finds closed forms with real exponents,
shape_seeds.py writes them as trees and places them, with shape_seeds=True
(benchmarks/results_shapes/)."""
import inspect
import warnings

import numpy as np
import pytest

import gp_elite.shapes as shapes
from gp_elite import GPEliteRegressor, symbolic_regression
from gp_elite.evaluation import evaluate_vector
from gp_elite.shape_seeds import _NEEDS, _form_tree
from gp_elite.shapes import PHI, RELU, TRIG, Form, describe, shape_forms

OPS_B = {"+", "-", "*", "/", "pow"}
OPS_U = {"exp", "log", "sqrt", "tanh", "sq", "neg", "abs", "sin", "cos"}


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


WAVES = {
    "a damped sine beside a square root": lambda a, b, c, d: 1.8 * np.sin(1.4 * b) * np.exp(-0.12 * c) + 0.4 * np.sqrt(a),
    "one minus a cosine": lambda a, b, c, d: 2.0 * a * (1.0 - np.cos(0.8 * b * d)),
    "an interference of three terms": lambda a, b, c, d: a + b + 2.0 * np.sqrt(a * b) * np.cos(c),
    "a modulated factor": lambda a, b, c, d: 1.5 * d * (1.0 + 0.6 * a * np.cos(b)),
}


@pytest.mark.parametrize("name", sorted(LAWS) + sorted(WAVES))
def test_the_law_is_the_best_form_under_one_per_cent_of_noise(name):
    X, clean, y = _data({**LAWS, **WAVES}[name])
    forms = shape_forms(X, y, trig=name in WAVES)
    assert forms and _is_the_law(forms[0], X, clean), describe(forms[0], "abcd") if forms else "no form"


@pytest.mark.parametrize("name", sorted(LAWS))
def test_a_law_without_oscillation_is_found_with_trig_too(name):
    """Two laws of the author were lost to a wave that was not there."""
    X, clean, y = _data(LAWS[name])
    forms = shape_forms(X, y, trig=True)
    assert forms and _is_the_law(forms[0], X, clean), describe(forms[0], "abcd") if forms else "no form"


def test_the_forms_that_cannot_be_used_leave_their_place():
    X, _clean, y = _data(LAWS["two separate effects"])
    single = shape_forms(X, y, usable=lambda f: len(f.terms) == 1)
    assert single and all(len(f.terms) == 1 for f in single)
    assert shape_forms(X, y, usable=lambda f: False) == []


def test_no_sine_nor_cosine_without_trig():
    X, _clean, y = _data(WAVES["a modulated factor"])
    assert not any(n in TRIG for f in shape_forms(X, y) for t in f.terms for n in t)


def test_the_forms_do_not_depend_on_the_clock(monkeypatch):
    X, _clean, y = _data(LAWS["a hard ceiling"])
    a = [(describe(f, "abcd"), f.sse) for f in shape_forms(X, y)]
    ticks = iter(range(10 ** 9))
    monkeypatch.setattr(shapes.time, "time", lambda: 1e6 * next(ticks))      # a very slow machine
    b = [(describe(f, "abcd"), f.sse) for f in shape_forms(X, y)]
    assert a == b


@pytest.mark.parametrize("fits", (1, 200, 600, 1200))
def test_the_stage_may_run_out_of_work_anywhere(monkeypatch, fits):
    monkeypatch.setattr(shapes, "MAX_FITS", fits)
    monkeypatch.setattr(shapes, "MAX_WAVE_FITS", fits)
    for name, laws in (("a threshold", LAWS), ("a damped sine beside a square root", WAVES)):
        X, _clean, y = _data(laws[name])
        assert shape_forms(X, y, trig=laws is WAVES)


def test_no_form_on_noise_nor_on_data_noisier_than_the_seeds_accept():
    rng = np.random.default_rng(0)
    X, clean, _y = _data(LAWS["two separate effects"])
    assert shape_forms(X, rng.uniform(1.0, 10.0, len(X))) == []
    assert shape_forms(X, clean + np.std(clean) * rng.standard_normal(len(X))) == []


@pytest.mark.parametrize("name", sorted(list(PHI) + list(RELU) + list(TRIG)))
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
    r = got[np.abs(target) > 1e-6] / target[np.abs(target) > 1e-6]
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


def _fit(X, y, shape_seeds=True, **kw):
    return symbolic_regression(X, y, feature_names=list("abcd"), generations=4, seed=0,
                               parallel=False, verbose=False, shape_seeds=shape_seeds, **kw)


def test_the_engine_returns_a_threshold_law_only_with_the_shape_seeds():
    X, clean, y = _data(LAWS["a threshold"], n=200)
    err = lambda r: float(np.mean((r.predict(X) - clean) ** 2) / np.var(clean))
    assert err(_fit(X, y)) < 1e-4
    assert err(_fit(X, y, shape_seeds=False)) > 1e-3


def test_the_option_is_off_by_default(monkeypatch):
    import gp_elite.shape_seeds as shape_seeds
    assert inspect.signature(symbolic_regression).parameters["shape_seeds"].default is False
    assert GPEliteRegressor().shape_seeds is False
    ran = []
    monkeypatch.setattr(shape_seeds, "shape_forms", lambda *a, **k: ran.append(1) or [])
    X, _clean, y = _data(LAWS["a threshold"])
    kw = dict(generations=2, seed=0, parallel=False)
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        symbolic_regression(X, y, **kw)
        assert ran == []
        symbolic_regression(X, y, shape_seeds=True, **kw)
        assert ran == [1]
        symbolic_regression(X, y, **kw)                         # the choice of a call is not kept
        assert ran == [1]


def test_the_scikit_learn_class_passes_the_option_on(monkeypatch):
    import gp_elite.sklearn_api as sklearn_api
    seen, real = [], sklearn_api.symbolic_regression
    monkeypatch.setattr(sklearn_api, "symbolic_regression", lambda *a, **k: seen.append(k["shape_seeds"]) or real(*a, **k))
    X, _clean, y = _data(LAWS["a threshold"], n=60)
    for on in (True, False):
        GPEliteRegressor(shape_seeds=on, generations=1, parallel=False).fit(X, y)
    assert seen == [True, False]


@pytest.mark.parametrize("kw, words", [
    (dict(units=["m", "s", "kg", "K"], target_units="m*s"), "units="),
    (dict(extrapolate=True), "extrapolation"),
    (dict(operators="conserve"), "division"),
    (dict(normalize="standard"), "keep one sign"),
    (dict(rows=30), "30 rows"),
])
def test_an_option_that_can_do_nothing_says_so(kw, words):
    X, _clean, y = _data(LAWS["a threshold"])
    n, kw = kw.get("rows", len(y)), {k: v for k, v in kw.items() if k != "rows"}
    with pytest.warns(UserWarning, match="shape_seeds=True had no effect.*" + words):
        _fit(X[:n], y[:n], **kw)
    with warnings.catch_warnings():
        warnings.simplefilter("error", UserWarning)
        _fit(X[:n], y[:n], shape_seeds=False, **kw)


def test_the_stage_waits_for_the_exact_seeds_and_stays_off_under_units(monkeypatch):
    import gp_elite.search as search
    calls = []
    real = search._make_shape_seeds
    monkeypatch.setattr(search, "_make_shape_seeds", lambda *a, **k: calls.append(real(*a, **k)) or calls[-1])
    X, _clean, y = _data(lambda a, b, c, d: a * b / (1.0 + c / d), noise=0.0)
    _fit(X, y)                                                  # an exact binomial seed is placed
    assert calls == []
    X, _clean, y = _data(LAWS["a threshold"])
    with pytest.warns(UserWarning, match="units="):
        _fit(X, y, units=["m", "s", "kg", "K"], target_units="m*s")
    assert calls == [[]]


def test_nothing_is_placed_beside_a_seed_that_is_already_the_law(monkeypatch):
    """Under noise a look-alike shorter than the law would win the final choice
    (II.11.27, I.18.12 and III.15.12 were lost to the first version)."""
    import gp_elite.search as search
    placed = []
    real = search._make_shape_seeds
    monkeypatch.setattr(search, "_make_shape_seeds", lambda *a, **k: placed.append((k["rivals"], real(*a, **k))) or placed[-1][1])
    X, _clean, y = _data(lambda a, b, c, d: a * b * c / (1.0 - 0.012 * a * c))
    _fit(X, y)
    rivals, shapes = placed[-1]
    assert rivals and shapes == []
    monkeypatch.setattr(search, "_make_shape_seeds", lambda *a, **k: placed.append(real(*a, rivals=())) or placed[-1])
    _fit(X, y)
    assert placed[-1]                                           # without the rivals, forms are placed


def test_an_exact_power_law_does_not_start_the_stage(monkeypatch):
    import gp_elite.shape_seeds as shape_seeds
    monkeypatch.setattr(shape_seeds, "shape_forms", lambda *a, **k: pytest.fail("the stage ran"))
    X, clean, _y = _data(lambda a, b, c, d: 3.0 * a * b ** 2 / c, noise=0.0)
    r = _fit(X, clean)
    assert np.max(np.abs(r.predict(X) - clean)) < 1e-6 * np.max(np.abs(clean))


def test_the_engine_returns_a_three_term_interference_with_the_trig_pool():
    X, clean, y = _data(WAVES["an interference of three terms"], n=200)
    r = _fit(X, y, operators="trig")
    assert float(np.mean((r.predict(X) - clean) ** 2) / np.var(clean)) < 1e-4


def test_the_constants_come_from_every_row_of_a_large_table(monkeypatch):
    import gp_elite.shape_seeds as shape_seeds
    seen, real = [], shape_seeds.shape_forms
    monkeypatch.setattr(shape_seeds, "shape_forms", lambda *a, **k: seen.extend(real(*a, **k)) or seen)
    X, clean, y = _data(LAWS["a hard ceiling"], n=6000)
    _fit(X, y)
    assert seen and min(f.sse for f in seen) > 0.5 * np.sum((y - clean) ** 2)      # not of 400 rows
