"""Shape seeds (trial): the forms of shapes.py, written as trees of the
engine and placed like the noise-tolerant seeds.

They are looked for only when no exact seed was placed, on the training rows,
and placed under the threshold of the noise-tolerant seeds; where nothing
fits, nothing is placed. Not under units= for now, nor below 30 rows. The
switch is state._SHAPE_SEEDS.
"""
from __future__ import annotations

import math
import time

import numpy as np

from . import state
from .config import TRACE, _dim_active
from .tree import Node, to_string
from .seeds import (_TOLERANT_REL, _half_integer_power, _product,
                    _seed_rel_error, _v1_first)
from .shapes import MAX_COLS, shape_forms

_MAX_ROWS = 1000               # rows the forms are fitted on at most
_TIME_SHARE = 0.2              # of the time left, when the fit has a deadline
_NEEDS = {"exp-": "exp", "exp+": "exp", "rise": "exp", "sech": "exp", "bose": "exp",
          "fermi": "exp", "logf": "log", "tanh": "tanh", "p.5": "sqrt", "p-.5": "sqrt",
          "m.5": "sqrt", "m-.5": "sqrt", "cap": "abs", "floor": "abs", "relu+": "abs",
          "relu-": "abs"}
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


def _make_shape_seeds(xs, ys, cfg) -> list:
    """0 to 6 trees, the best form first."""
    if not state._SHAPE_SEEDS or not state._GENERIC_CSV_MODE or _dim_active(cfg) \
            or bool(getattr(cfg, "EXTRAPOLATION_MODE", False)):
        return []
    terms = list(getattr(cfg, "TERMINALS", []) or [])
    bops, uops = set(state._GENERIC_BINARY_OPS), set(state._GENERIC_UNARY_OPS)
    try:
        X = np.asarray(xs, dtype=float)
        y = np.asarray(ys, dtype=float)
    except Exception:
        return []
    X = X.reshape(-1, 1) if X.ndim == 1 else X
    if X.ndim != 2 or y.ndim != 1 or X.shape != (y.shape[0], len(terms)) or y.shape[0] < 30 \
            or not {"+", "-", "*", "/"} <= bops \
            or not (np.all(np.isfinite(X)) and np.all(np.isfinite(y))) or not np.var(y) > 0:
        return []
    cols = [j for j in range(X.shape[1])
            if (np.all(X[:, j] > 0) or np.all(X[:, j] < 0)) and np.ptp(X[:, j]) > 0]
    if len(cols) > MAX_COLS:
        cols = _v1_first(X, y, cols, MAX_COLS)
    if not cols:
        return []
    t0, end = time.time(), getattr(cfg, "DEADLINE", None)
    rows = np.unique(np.linspace(0, len(y) - 1, min(len(y), _MAX_ROWS)).astype(int))
    Xr, yr = X[rows][:, cols], y[rows]
    try:
        with np.errstate(all="ignore"):
            forms = shape_forms(Xr, yr, None if end is None else t0 + _TIME_SHARE * max(end - t0, 0.0))
    except Exception:                                          # a trial must not stop a fit
        forms = []
    mean, neg = np.log(np.abs(Xr)).mean(axis=0), [bool(X[0, j] < 0) for j in cols]
    out, seen = [], set()
    for f in forms:
        t = _form_tree(f, [terms[j] for j in cols], neg, mean, bops, uops)
        if t is None or not _seed_rel_error(t, X, y) <= _TOLERANT_REL:
            continue
        h = t.canonical_hash()
        if h not in seen:
            seen.add(h)
            out.append(t)
    TRACE.set("shape_seed_s", round(time.time() - t0, 3))
    if out:
        TRACE.set("shape_seed", " | ".join(to_string(t) for t in out))
    return out
