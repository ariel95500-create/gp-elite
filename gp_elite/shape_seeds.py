"""Shape seeds (trial): the forms of shapes.py, written as trees of the
engine and placed like the noise-tolerant seeds.

They are looked for only when no exact seed was placed, on the training rows,
and placed under the threshold of the noise-tolerant seeds; where nothing
fits, nothing is placed. They are placed only when the best of them beats the
seeds already there by more than the noise explains: a look-alike of a law
that is already a seed can be shorter than it, and the final choice prefers
the shorter of two formulas that fit as well. Sine and cosine only when the
pool has them. Where a smooth fit leaves more than a tenth of the variance, the
forms are not held to the threshold of the noise-tolerant seeds, and they are
kept for the final choice too, which must have enough rows to judge them. Off
unless symbolic_regression is called with shape_seeds=True; where it can do
nothing even so, under units= for instance, it says why and the call warns.
"""
from __future__ import annotations

import math
import time

import numpy as np

from . import state
from .config import TRACE, _dim_active
from .tree import Node, to_string
from .final_choice import _MIN_WEIGHED, _lm_to_convergence, _track_val_candidate, _weighs
from .seeds import (_TOLERANT_REL, _half_integer_power, _product,
                    _seed_rel_error, _v1_first)
from .scoring import wrap_linear_scaling
from .shapes import MAX_COLS, SMOOTH_GATE, _exp_cost, scatter, shape_forms

_MIN_ROWS = 30                 # rows it needs, once the hold-out is set aside
_MAX_ROWS = 400                # rows the forms are fitted on at most
_TIME_SHARE = 0.3              # of the time left, when the fit has a deadline
_EXACT = 1e-12                 # a seed under this relative error is the law
_MARGIN = 10.0                 # what the best form must gain on the other seeds (BIC)
_CLOSE = 6.0                   # forms this close to the best are placed with it
_NEEDS = {"exp-": "exp", "exp+": "exp", "rise": "exp", "sech": "exp", "bose": "exp",
          "fermi": "exp", "logf": "log", "tanh": "tanh", "p.5": "sqrt", "p-.5": "sqrt",
          "m.5": "sqrt", "m-.5": "sqrt", "cap": "abs", "floor": "abs", "relu+": "abs",
          "relu-": "abs", "sin": "sin", "cos": "cos", "vers": "cos"}
_DOUBLED = ("cap", "floor", "relu+", "relu-")     # written as twice their value


def _power(term, e, neg, bops, uops):
    """|x|^e as a tree, e > 0; None when the pool has no operator for it."""
    if abs(2 * e - round(2 * e)) < 1e-9 and not neg:
        t = _half_integer_power(term, int(round(2 * e)), uops)
        if t is not None:
            return t
    if "pow" not in bops or e > 6:
        return None
    return Node("pow", Node("neg", Node(term)) if neg else Node(term), Node(float(e)))


def _monomial_tree(terms, neg, ex, bops, uops):
    """prod |x_j|^e_j; None for 1, False when it cannot be written."""
    num, den = [], []
    for t, s, e in zip(terms, neg, ex):
        if abs(e) < 1e-6:
            continue
        f = _power(t, abs(float(e)), s, bops, uops)
        if f is None:
            return False
        (num if e > 0 else den).append(f)
    top, bot = _product(num), _product(den)
    if bot is None:
        return top
    return Node("/", top if top is not None else Node(1.0), bot)


def _shape_tree(name, c, g):
    """phi(c * g) as a tree (twice phi for the shapes of _DOUBLED)."""
    one = lambda: Node(1.0)
    u = lambda s=1.0: Node(s * c) if g is None else Node("*", Node(s * c), g.copy())
    inv = lambda t: Node("/", one(), t)
    gap = lambda: Node("abs", Node("-", u(), one()))
    if name[1:] in ("1", "-1", ".5", "-.5", "2", "-2"):        # (1 + u)^q, (1 - u)^q
        q = name[1:]
        t = Node("+" if name[0] == "p" else "-", one(), u())
        if q in (".5", "-.5"):
            t = Node("sqrt", t)
        elif q in ("2", "-2"):
            t = Node("*", t, t.copy())
        return inv(t) if q[0] == "-" else t
    if name == "exp-":
        return Node("exp", u(-1.0))
    if name == "exp+":
        return Node("exp", u())
    if name == "rise":
        return Node("-", one(), Node("exp", u(-1.0)))
    if name == "logf":
        return Node("log", Node("+", one(), u()))
    if name == "tanh":
        return Node("tanh", u())
    if name == "sech":
        return inv(Node("+", Node("exp", u()), Node("exp", u(-1.0))))
    if name == "bose":
        return inv(Node("-", Node("exp", u()), one()))
    if name == "fermi":
        return inv(Node("+", Node("exp", u()), one()))
    if name in ("sin", "cos"):
        return Node(name, u())
    if name == "vers":
        return Node("-", one(), Node("cos", u()))
    if name == "cap":                                          # 2 min(u, 1)
        return Node("-", Node("+", one(), u()), gap())
    if name == "floor":                                        # 2 max(u, 1)
        return Node("+", Node("+", one(), u()), gap())
    if name == "relu+":                                        # 2 max(u - 1, 0)
        return Node("+", Node("-", u(), one()), gap())
    return Node("+", Node("-", one(), u()), gap())             # relu-: 2 max(1 - u, 0)


def _form_tree(form, terms, neg, mean, bops, uops):
    """The tree of a form, without its overall factor and constant, which the
    linear scaling of the engine finds; None when it cannot be written. mean:
    the means of log|x_j| the form was centred on."""
    d, parts = form.d, []
    for s, names in form.layout():
        p = form.th[s:s + d]
        m = _monomial_tree(terms, neg, p, bops, uops)
        if m is False:
            return None
        factors = [] if m is None else [m]
        log_scale = -float(p @ mean)
        for i, nm in enumerate(names):
            k = s + d + i * (d + 1)
            a = form.th[k + 1:k + 1 + d]
            log_c = float(form.th[k] - a @ mean)
            g = _monomial_tree(terms, neg, a, bops, uops)
            if (nm in _NEEDS and _NEEDS[nm] not in uops) or g is False or abs(log_c) > 80:
                return None
            factors.append(_shape_tree(nm, math.exp(log_c), g))
            log_scale -= math.log(2.0) if nm in _DOUBLED else 0.0
        parts.append((_product(factors) if factors else Node(1.0), log_scale))
    tree, s0 = parts[0]
    for (t, s1), b in zip(parts[1:], form.lin[1:-1]):
        r = float(b / form.lin[0]) * math.exp(max(min(s1 - s0, 300.0), -300.0)) if form.lin[0] else math.nan
        if not math.isfinite(r) or not 1e-9 < abs(r) < 1e9:
            return None
        tree = Node("+" if r > 0 else "-", tree, Node("*", Node(abs(r)), t))
    return tree


def _price(tree, n, exponent=False) -> float:
    """What the constants of a tree cost, in the units of the BIC: log(n) each,
    an exponent as shapes.py prices it, nothing for a 1."""
    v = tree.value
    if tree.left is None and tree.right is None:
        if isinstance(v, str) or abs(v) == 1.0:
            return 0.0
        return _exp_cost(float(v)) if exponent else math.log(n)
    out = _price(tree.left, n) if tree.left is not None else 0.0
    return out + (_price(tree.right, n, v == "pow") if tree.right is not None else 0.0)


def _score(tree, X, y) -> float:
    """n log(relative error) + the price of the constants."""
    n = len(y)
    r = _seed_rel_error(tree, X, y)
    return n * math.log(max(r, 1e-26)) + _price(tree, n) if math.isfinite(r) else math.inf


def _score_to_beat(rivals, X, y, cfg):
    """The best score of the seeds already placed, their constants fitted by
    the engine as the forms had theirs; None when one of them is exact."""
    best = math.inf
    for t in rivals:
        if _seed_rel_error(t, X, y) < _EXACT:
            return None
        try:
            with np.errstate(all="ignore"):
                fitted = _lm_to_convergence(t, X, y, cfg)
        except Exception:
            fitted = None
        best = min(best, _score(t, X, y), math.inf if fitted is None else _score(fitted, X, y))
    return best


def _one_sign(X) -> list:
    """The columns that keep one sign and vary: the only ones a form can use."""
    return [j for j in range(X.shape[1])
            if (np.all(X[:, j] > 0) or np.all(X[:, j] < 0)) and np.ptp(X[:, j]) > 0]


def _no_effect(cfg, bops, X):
    """Why the stage can do nothing in this fit, in words; None if it can."""
    if _dim_active(cfg):
        return "it does not handle units= yet"
    if bool(getattr(cfg, "EXTRAPOLATION_MODE", False)):
        return "it is off in extrapolation mode"
    if not {"+", "-", "*", "/"} <= bops:
        return "the operators of this pool do not include the division"
    if len(X) < _MIN_ROWS:
        return "it needs %d rows once the hold-out is set aside, and there are %d" % (_MIN_ROWS, len(X))
    if not _one_sign(X):
        return "it only uses columns that keep one sign, and there is none"
    return None


def _too_scattered():
    """Why the stage leaves scattered data alone, in words."""
    n = 0 if state._VAL_YS is None else len(state._VAL_YS)
    if n < _MIN_WEIGHED:
        return "on data this scattered it needs %d rows of hold-out, and there are %d" % (_MIN_WEIGHED, n)
    return "on data this scattered it only works with the default loss"


def _make_shape_seeds(xs, ys, cfg, rivals=()) -> list:
    """0 to 6 trees, the best form first. rivals: the seeds already placed."""
    if not getattr(cfg, "SHAPE_SEEDS", False) or not state._GENERIC_CSV_MODE:
        return []
    terms = list(getattr(cfg, "TERMINALS", []) or [])
    bops, uops = set(state._GENERIC_BINARY_OPS), set(state._GENERIC_UNARY_OPS)
    try:
        X = np.asarray(xs, dtype=float)
        y = np.asarray(ys, dtype=float)
    except Exception:
        return []
    X = X.reshape(-1, 1) if X.ndim == 1 else X
    if X.ndim != 2 or y.ndim != 1 or X.shape != (y.shape[0], len(terms)) \
            or not (np.all(np.isfinite(X)) and np.all(np.isfinite(y))) or not np.var(y) > 0:
        return []
    why = _no_effect(cfg, bops, X)
    if why is not None:
        TRACE.set("shape_seed_off", why)
        return []
    cols = _one_sign(X)
    if len(cols) > MAX_COLS:
        cols = _v1_first(X, y, cols, MAX_COLS)
    t0, end = time.time(), getattr(cfg, "DEADLINE", None)
    beat = _score_to_beat(rivals, X, y, cfg)
    if beat is None:
        return []
    rows = np.unique(np.linspace(0, len(y) - 1, min(len(y), _MAX_ROWS)).astype(int))
    Xr, yr = X[rows][:, cols], y[rows]
    mean, neg = np.log(np.abs(Xr)).mean(axis=0), [bool(X[0, j] < 0) for j in cols]
    write = lambda f: _form_tree(f, [terms[j] for j in cols], neg, mean, bops, uops)
    trig, scattered = {"sin", "cos"} <= uops, False
    try:
        with np.errstate(all="ignore"):
            scattered = scatter(Xr, yr, trig) > SMOOTH_GATE
            if scattered and not _weighs():
                TRACE.set("shape_seed_off", _too_scattered())
                return []
            forms = shape_forms(Xr, yr, trig=trig, usable=lambda f: write(f) is not None, scattered=scattered,
                                deadline=None if end is None else t0 + _TIME_SHARE * max(end - t0, 0.0))
            if len(rows) < len(y):                             # their constants, on every row
                L = np.log(np.abs(X[:, cols])) - mean
                forms = [f.fit(L, y) for f in forms]
    except Exception:                                          # a trial must not stop a fit
        forms = []
    scored, seen = [], set()
    for f in forms:
        t = write(f)
        if t is None or not (scattered or _seed_rel_error(t, X, y) <= _TOLERANT_REL):
            continue
        h = t.canonical_hash()
        if h not in seen:
            seen.add(h)
            scored.append((_score(t, X, y) + f.owed, len(scored), t))
    scored.sort(key=lambda r: r[:2])
    out = []
    if scored and scored[0][0] < beat - _MARGIN:
        out = [t for sc, _i, t in scored if sc <= scored[0][0] + _CLOSE]
    if scattered:
        # Where the noise is large the search easily loses a form for a shorter
        # one, which fits about as well: the forms, with their scale, are also
        # kept for the final choice.
        for t in out:
            _track_val_candidate(wrap_linear_scaling(t, X, y))
    TRACE.set("shape_seed_s", round(time.time() - t0, 3))
    if out:
        TRACE.set("shape_seed", " | ".join(to_string(t) for t in out))
    return out
