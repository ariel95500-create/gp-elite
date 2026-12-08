"""The tests of V1 of 1.6, the seed finders choose their columns
(benchmarks/results_1.6/PLAN.md, "Change V1", mechanics item 5), written and
committed before the change. The tests of V1 fail on 1.5.1; the tests named
"unchanged" pass on 1.5.1 and must still pass after: below their limits
(six columns of one sign for the binomial finder, eight for the elementary
one) the finders return what they return in 1.5.1, the same forms, columns
and exponents and the same numbers to within a relative 1e-6, and do not
rank the columns. (The numbers were first compared bit for bit; see the note
above GOLDEN_1_5_1.)"""
import json
import math

import numpy as np
import pytest

from gp_elite import seeds

KINDS = ["exp", "log", "tanh", "sech", "trig", "aexp"]


def _canon(o):
    if isinstance(o, (float, np.floating)):
        return float(o).hex()
    if isinstance(o, (int, np.integer)) and not isinstance(o, bool):
        return int(o)
    if isinstance(o, np.ndarray):
        return [_canon(v) for v in o.tolist()]
    if isinstance(o, (list, tuple)):
        return [_canon(v) for v in o]
    return o


def _table(n_columns, seed=0, n=400, lo=1.0, hi=5.0):
    return np.random.RandomState(seed).uniform(lo, hi, (n, n_columns))


# ── V1: the screen, and the libraries past the limits ───────────────────────

def test_v1_the_screen_ranks_the_law_columns_first():
    X = _table(15)
    y = X[:, 4] * X[:, 9] ** 2 / X[:, 13]
    ranked = seeds._screen_columns(X, y, list(range(15)))
    assert sorted(ranked) == list(range(15))
    assert set(ranked[:3]) == {4, 9, 13}


def test_v1_past_23_columns_the_binomial_finder_finds_g_of_three_columns():
    # 1.5.1 gives up from 23 columns of one sign: its library passes 4,096
    X = _table(23)
    a, b, c, d = 3, 11, 17, 20
    y = X[:, a] / (1.0 + X[:, b] * X[:, c] / X[:, d])
    forms = seeds._binomial_forms(X, y)
    assert {b, c, d} in [{j for j, _e in form[3]} for form in forms]


def test_v1_past_8_columns_the_sine_takes_a_pair_of_the_columns_ranked_first():
    # 1.5.1 tries pairs of columns in its sine only up to eight columns
    X = _table(12, seed=2, lo=0.5, hi=2.5)
    a, b, c = 1, 6, 10
    y = X[:, a] * (2.0 + np.sin(X[:, b] * X[:, c]))
    forms = seeds._elementary_forms(X, y, KINDS)
    pairs = [{j for j, _e in form[2]} for form in forms if form[0] == "trig"]
    assert {b, c} in pairs


# ── unchanged: below the limits, the finders of 1.5.1 ───────────────────────

# The outputs of 1.5.1, recorded with NumPy 2.4.6 on an Intel processor with
# AVX-512 (the SkylakeX kernels of OpenBLAS). [1.6] They were first compared
# bit for bit, and the CI failed on that from its first run (4e6b503, on
# 1.5.1 as on V1): under NumPy 2.5.5 (Python 3.12 and later) on every runner,
# and under older NumPy on some runners. The kernels of OpenBLAS differ from
# one NumPy and one processor to another and change the last bits of these
# least-squares fits, while 1.5.1 and V1 stay equal bit for bit at equal
# NumPy and processor (benchmarks/results_1.6/v1/golden_numpy/). The forms,
# the columns, the exponents and the number of forms are compared exactly;
# the numbers to a relative 1e-6, the largest difference measured being 7e-9
# (18 settings of NumPy and processor here, and the 125 outputs of the CI
# that failed), and to 1e-9 for the numbers that are noise around zero
# (measured: 3e-15). Bit-for-bit identity at equal NumPy and processor is
# what A1 shows.
GOLDEN_1_5_1 = json.loads("""
{"binomial, 5 columns": {"binomial": [["-0x1.0000000000000p+0", [0, 1, 2, 3, 4], ["0x1.0000000000000p+0", "-0x1.0000000000000p+0", "-0x1.0000000000000p+0", "0x1.0000000000000p+0", "0x0.0p+0"], [[1, -1], [2, -1], [3, 1]], "0x1.000000000000dp+0"]], "binomial_weighted": [["-0x1.0000000000000p+0", [0, 1, 2, 3, 4], ["0x1.0000000000000p+0", "-0x1.0000000000000p+0", "-0x1.0000000000000p+0", "0x1.0000000000000p+0", "-0x0.0p+0"], [[1, -1], [2, -1], [3, 1]], "0x1.000000000000dp+0"]], "elementary": [], "elementary_n2": []}, "exp, 6 columns": {"binomial": [], "binomial_weighted": [], "elementary": [["exp", [[1, 1]], [[2, "0x1.0000000000000p+0"], [4, "-0x1.0000000000000p+0"]], "-0x1.fffffffffffcfp-1"]], "elementary_n2": [["log", [[1, 1]], [[2, "-0x1.0000000000000p+0"], [4, "0x1.0000000000000p+0"]], "0x1.9ee92d26bcbefp+1"], ["trig", [[1, "0x1.0000000000000p+0"]], [[2, -1], [4, 1]], "0x1.6edc7a7633bd3p-7", ["-0x1.1f789369bfc7ap+10", "0x1.61ca1fecfd5a0p+5", "0x1.1f73a3a9bb484p+10"]]]}, "sine, 3 columns": {"binomial": [], "binomial_weighted": [], "elementary": [["trig", [[0, "0x1.0000000000000p+0"]], [[1, 1], [2, 1]], "0x1.ffffffffffff9p-1", ["0x1.ffffffffffffcp+0", "0x1.ffffffffffffap-1", "0x1.1245049fa6408p-51"]]], "elementary_n2": [["trig", [[0, "0x1.0000000000000p+0"]], [[1, 1], [2, 1]], "0x1.ffffffffffff9p-1", ["0x1.ffffffffffffcp+0", "0x1.ffffffffffffap-1", "0x1.1245049fa6408p-51"]]]}}
""")


def _small_tables():
    r = np.random.RandomState(1)
    X5 = r.uniform(1, 5, (300, 5))
    X6 = r.uniform(1, 5, (300, 6))
    X3 = r.uniform(0.5, 2.5, (300, 3))
    return [
        ("binomial, 5 columns", X5, X5[:, 0] / (1.0 + X5[:, 1] * X5[:, 2] / X5[:, 3])),
        ("exp, 6 columns", X6, X6[:, 1] * np.exp(-X6[:, 2] / X6[:, 4])),
        ("sine, 3 columns", X3, X3[:, 0] * (2.0 + np.sin(X3[:, 1] * X3[:, 2]))),
    ]


def _outputs(X, y):
    return dict(
        binomial=_canon(seeds._binomial_forms(X, y)),
        binomial_weighted=_canon(seeds._binomial_forms(X, y, tol=0.015,
                                                       weighted=True)),
        elementary=_canon(seeds._elementary_forms(X, y, KINDS)),
        elementary_n2=_canon(seeds._elementary_forms(X, y, KINDS, tol=0.015,
                                                     weighted=True, scan=True)),
    )


def _is_number(o):
    return isinstance(o, str) and o.startswith(("0x", "-0x"))


def _differences(a, b, path=""):
    """Where two outputs differ: anything but a number must be equal; two
    numbers (kept as float.hex) must agree to a relative 1e-6, or lie within
    1e-9 of each other."""
    if _is_number(a) and _is_number(b):
        fa, fb = float.fromhex(a), float.fromhex(b)
        return [] if math.isclose(fa, fb, rel_tol=1e-6, abs_tol=1e-9) else [
            "%s: %r, recorded %r" % (path, fa, fb)]
    if isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        return [d for i, (x, z) in enumerate(zip(a, b))
                for d in _differences(x, z, "%s[%d]" % (path, i))]
    if isinstance(a, dict) and isinstance(b, dict) and a.keys() == b.keys():
        return [d for k in a for d in _differences(a[k], b[k], "%s[%r]" % (path, k))]
    return [] if a == b else ["%s: %r, recorded %r" % (path, a, b)]


def test_v1_unchanged_the_comparison_of_outputs_sees_a_change():
    g = GOLDEN_1_5_1["exp, 6 columns"]
    assert _differences(g, g) == []
    moved = json.loads(json.dumps(g))
    v = float.fromhex(moved["elementary"][0][3])
    moved["elementary"][0][3] = (v * (1 + 1e-5)).hex()
    assert len(_differences(moved, g)) == 1
    fewer = json.loads(json.dumps(g))
    fewer["elementary_n2"].pop()
    assert _differences(fewer, g)
    other = json.loads(json.dumps(g))
    other["elementary"][0][2][0][0] = 3
    assert _differences(other, g)


@pytest.mark.parametrize("name", list(GOLDEN_1_5_1))
def test_v1_unchanged_below_the_limits_the_finders_return_what_1_5_1_returns(name):
    X, y = {n: (X, y) for n, X, y in _small_tables()}[name]
    assert _differences(_outputs(X, y), GOLDEN_1_5_1[name]) == []


def test_v1_unchanged_below_the_limits_no_column_is_ranked(monkeypatch):
    def screen(*args, **kwargs):
        raise AssertionError("the columns were ranked below the limits")
    monkeypatch.setattr(seeds, "_screen_columns", screen, raising=False)
    for _name, X, y in _small_tables():
        _outputs(X, y)
