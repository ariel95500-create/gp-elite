"""Shape forms (trial): closed forms fitted directly, with real exponents.

    y = a0 + sum over the terms t of
             b_t * prod |x_j|^p_tj * phi(c * prod |x_j|^a_j) [* phi2(...)]

The finders of seeds.py try inner monomials with the exponents -2, -1, 1 and
2 only, and know neither 1 - exp(-u) nor log(1 + u). Here the exponents are
fitted by least squares from several starts, then set one after the other to
a natural value (zero, halves, thirds, one decimal) as long as the price of a
parameter pays for it.

NumPy only, but for the F distribution, taken from SciPy (which scikit-learn
installs). Nothing here depends on the clock unless a deadline is given: the
starts are counted and drawn from a fixed generator, so the same data give the
same forms, whatever the speed of the machine.
"""
from __future__ import annotations

import itertools
import math
import time

import numpy as np

MAX_COLS = 6                   # columns a form may use at most
SMOOTH_GATE = 0.10             # share of the variance a smooth fit may leave


# ------------------------------------------------------------------ shapes

def _plus(q):                                # (1 + u)^q
    return lambda u: q * np.log1p(u), lambda u: q * u / (1.0 + u)


def _minus(q):                               # (1 - u)^q, u < 1
    def lf(u):
        return np.where(u < 1.0, q * np.log1p(-np.minimum(u, 1 - 1e-12)), np.nan)
    return lf, lambda u: -q * u / np.maximum(1.0 - u, 1e-12)


def _x_expm1(u):
    return np.where(u < 1e-8, 1.0, u / np.expm1(np.maximum(u, 1e-300)))


# name -> (log phi(u), d log phi / d log u), u > 0
PHI = {
    "p1": _plus(1.0), "p-1": _plus(-1.0), "p.5": _plus(0.5), "p-.5": _plus(-0.5),
    "p2": _plus(2.0), "p-2": _plus(-2.0),
    "m1": _minus(1.0), "m-1": _minus(-1.0), "m.5": _minus(0.5), "m-.5": _minus(-0.5),
    "exp-": (lambda u: -u, lambda u: -u),
    "exp+": (lambda u: u, lambda u: u),
    "rise": (lambda u: np.log(np.maximum(-np.expm1(-u), 1e-300)), _x_expm1),
    "logf": (lambda u: np.log(np.maximum(np.log1p(u), 1e-300)),
             lambda u: np.where(u < 1e-8, 1.0, u / ((1.0 + u) * np.maximum(np.log1p(u), 1e-300)))),
    "tanh": (lambda u: np.log(np.maximum(np.tanh(u), 1e-300)),
             lambda u: np.where(u < 1e-8, 1.0, 2.0 * u / np.sinh(np.clip(2.0 * u, 1e-300, 700.0)))),
    "sech": (lambda u: -np.logaddexp(u, -u), lambda u: -u * np.tanh(u)),
    "bose": (lambda u: -np.log(np.maximum(np.expm1(np.minimum(u, 700.0)), 1e-300)),
             lambda u: -u - _x_expm1(u)),
    "fermi": (lambda u: -np.logaddexp(0.0, u), lambda u: -u / (1.0 + np.exp(-u))),
    "cap": (lambda u: np.log(np.minimum(u, 1.0)), lambda u: (u < 1.0) * 1.0),      # min(u, 1)
    "floor": (lambda u: np.log(np.maximum(u, 1.0)), lambda u: (u > 1.0) * 1.0),    # max(u, 1)
}
# Thresholds: zero on one side, so fitted on y itself, never on log|y|.
RELU = {
    "relu+": (lambda u: np.log(np.maximum(u - 1.0, 1e-290)),
              lambda u: np.where(u > 1.0, u / np.maximum(u - 1.0, 1e-9), 0.0)),
    "relu-": (lambda u: np.log(np.maximum(1.0 - u, 1e-290)),
              lambda u: np.where(u < 1.0, -u / np.maximum(1.0 - u, 1e-9), 0.0)),
}
SUM_PHI = ("exp-", "p-1", "rise", "tanh", "relu+", "logf", "p.5", "relu-", "cap", "floor")
ONE_PHI = (None, "p1", "p-1", "p.5", "p-.5", "m1", "m-1", "m.5", "m-.5", "exp-", "exp+",
           "rise", "logf", "tanh", "cap", "floor", "relu+", "relu-")
# What a shape and an exponent cost to write, in the units of the BIC.
PHI_COST = dict({k: 4.0 for k in PHI},
                **{"p1": 1.0, "p-1": 1.0, "exp-": 1.0, "tanh": 2.0, "rise": 2.0, "logf": 2.0,
                   "p.5": 2.0, "p-.5": 2.0, "exp+": 2.0, "m1": 2.0, "m-1": 2.0, "m.5": 3.0,
                   "m-.5": 3.0, "cap": 2.0, "floor": 2.0, "relu+": 2.0, "relu-": 2.0})
NATURAL = (-3.0, -2.0, -1.5, -1.0, -0.5, 0.0, 0.5, 1.0, 1.5, 2.0, 3.0)
FREE_COST = 3.0                              # above log(n), for an exponent left free


def _exp_cost(e):
    a = abs(e)
    for vals, c in (((0.0,), 0.0), ((1.0,), 1.0), ((0.5, 2.0), 2.0), ((1.5, 3.0), 3.0),
                    ((1 / 3, 2 / 3, 4 / 3, 5 / 3, 2.5), 5.0)):
        if min(abs(a - v) for v in vals) < 1e-9:
            return c
    return 6.5


def _lphi(name, v):
    u = np.exp(np.clip(v, -60.0, 30.0))
    lf, ps = PHI[name] if name in PHI else RELU[name]
    return lf(u), ps(u)


# --------------------------------------------------------------- log stage

def _log_stage(L, z, w, names, K0, iters):
    """Levenberg-Marquardt on log|y| from many starts at once, the linear part
    (the constant and the outer exponents) projected out. K0: one start per
    row, (kappa, a) for each shape of `names`. Returns (costs, parameters)."""
    n, d = L.shape
    B = np.column_stack([np.ones(n), L])
    Q = np.linalg.qr(B * w[:, None])[0]

    def resid(K):
        tot, psi = np.zeros((K.shape[0], n)), []
        for i, nm in enumerate(names):
            lf, ps = _lphi(nm, K[:, i * (d + 1):(i + 1) * (d + 1)] @ B.T)
            tot = tot + lf
            psi.append(ps)
        r = (z - tot) * w
        r = r - (r @ Q) @ Q.T
        c = np.einsum("sn,sn->s", r, r)
        return r, np.where(np.isfinite(c), c, np.inf), psi

    K, lam = K0.copy(), np.full(K0.shape[0], 1e-2)
    with np.errstate(all="ignore"):
        r, c, psi = resid(K)
        for it in range(iters):
            J = np.concatenate([-(ps * w)[:, None, :] * B.T[None] for ps in psi], axis=1)
            J = np.nan_to_num(J - (J @ Q) @ Q.T, nan=0.0, posinf=0.0, neginf=0.0)
            rr = np.nan_to_num(r, nan=0.0, posinf=0.0, neginf=0.0)
            H = J @ J.transpose(0, 2, 1)
            g = np.einsum("skn,sn->sk", J, rr)
            D = np.einsum("skk->sk", H)
            H = H + (lam[:, None] * (D + 1e-9 * (1.0 + D.max(axis=1, keepdims=True))))[:, :, None] \
                * np.eye(H.shape[1])
            try:
                step = np.linalg.solve(H, g[:, :, None])[:, :, 0]
            except np.linalg.LinAlgError:
                break
            K2 = np.clip(K - np.clip(np.nan_to_num(step), -2.0, 2.0), -25.0, 25.0)
            r2, c2, psi2 = resid(K2)
            ok = c2 < c
            lam = np.where(ok, np.maximum(lam * 0.3, 1e-9), np.minimum(lam * 4.0, 1e6))
            K = np.where(ok[:, None], K2, K)
            r = np.where(ok[:, None], r2, r)
            c = np.where(ok, c2, c)
            psi = [np.where(ok[:, None], b, a) for a, b in zip(psi, psi2)]
            if it == iters // 3 and K.shape[0] >= 16:          # keep the better half
                keep = np.argsort(c, kind="stable")[:K.shape[0] // 2]
                K, r, c, lam, psi = K[keep], r[keep], c[keep], lam[keep], [p[keep] for p in psi]
    return c, K


# ------------------------------------------------------------------- forms

class Form:
    """terms: one tuple of shape names per term, e.g. (("exp-",), ()) for
    b1*x^p*exp(-u) + b2*x^q. th: for each term p(d), then (kappa, a(d)) for
    each of its shapes; free: mask of the parameters still fitted; lin: the
    coefficients of the terms, then a0."""

    def __init__(self, terms, th, d, free=None):
        self.terms, self.d = tuple(tuple(t) for t in terms), d
        self.th = np.asarray(th, float).copy()
        self.free = np.ones(len(self.th), bool) if free is None else free.copy()
        self.sse, self.lin = math.inf, None

    def copy(self):
        f = Form(self.terms, self.th, self.d, self.free)
        f.sse, f.lin = self.sse, None if self.lin is None else self.lin.copy()
        return f

    def layout(self):
        """(start of the term, its shapes) for each term."""
        s, out = 0, []
        for t in self.terms:
            out.append((s, t))
            s += self.d + len(t) * (self.d + 1)
        return out

    def slots(self):
        """Indices of the exponents (every parameter but the kappas)."""
        d, out = self.d, []
        for s, t in self.layout():
            out += list(range(s, s + d))
            for i in range(len(t)):
                k = s + d + i * (d + 1)
                out += list(range(k + 1, k + 1 + d))
        return out

    def _parts(self, L, th):
        d, F, P = self.d, [], []
        for s, t in self.layout():
            lp, psi = L @ th[s:s + d], []
            for i, nm in enumerate(t):
                k = s + d + i * (d + 1)
                lf, ps = _lphi(nm, th[k] + L @ th[k + 1:k + 1 + d])
                lp = lp + lf
                psi.append(ps)
            F.append(np.exp(np.clip(lp, -600, 300)))
            P.append(psi)
        return F, P

    def solve_lin(self, L, y, th=None):
        """The linear coefficients in closed form: (sse, lin, residual, terms,
        their derivatives, scaled basis), None when a term cannot be used."""
        F, P = self._parts(L, self.th if th is None else th)
        A = np.column_stack(F + [np.ones(len(y))])
        sc = np.max(np.abs(A), axis=0)
        if not (np.all(np.isfinite(A)) and np.all(sc > 1e-200)):
            return None
        c = np.linalg.lstsq(A / sc, y, rcond=1e-12)[0] / sc
        r = y - A @ c
        return float(r @ r), c, r, F, P, A / sc

    def fit(self, L, y, iters=40):
        """Levenberg-Marquardt on y, the linear coefficients projected out."""
        with np.errstate(all="ignore"):
            cur = self.solve_lin(L, y)
            if cur is None:
                self.sse = math.inf
                return self
            lam, idx = 1e-3, np.where(self.free)[0]
            B = np.column_stack([np.ones(len(y)), L])
            for _ in range(iters):
                if not idx.size:
                    break
                sse, c, r, F, P, A = cur
                cols = []
                for t, (f, psi) in enumerate(zip(F, P)):
                    cols.append((c[t] * f)[:, None] * L)
                    cols += [(c[t] * f * ps)[:, None] * B for ps in psi]
                J = np.column_stack(cols)[:, idx]
                Q = np.linalg.qr(A)[0]
                J = J - Q @ (Q.T @ J)
                if not np.all(np.isfinite(J)):
                    break
                H, gr = J.T @ J, J.T @ r
                D = np.diag(H).copy()
                new = None
                for _t in range(7):
                    try:
                        st = np.linalg.solve(H + lam * np.diag(D + 1e-10 * (1e-300 + D.max())), gr)
                    except np.linalg.LinAlgError:
                        lam *= 10
                        continue
                    th = self.th.copy()
                    th[idx] = np.clip(th[idx] + np.clip(st, -3, 3), -25, 25)
                    trial = self.solve_lin(L, y, th)
                    if trial is not None and math.isfinite(trial[0]) and trial[0] < sse:
                        self.th, new, lam = th, trial, max(lam * 0.2, 1e-12)
                        break
                    lam *= 6
                if new is None:
                    break
                cur = new
                if new[0] > sse * (1 - 1e-7):
                    break
            self.sse, self.lin = cur[0], cur[1]
        return self

    def score(self, n, tss):
        """n log(residual) + the price of the parameters, of the exponents as
        they are written, and of the shapes (the lower the better)."""
        ln = math.log(n)
        k = ln * (1 + sum(1 + len(t) for t in self.terms))
        k += sum(ln + FREE_COST if self.free[i] else _exp_cost(self.th[i]) for i in self.slots())
        return n * math.log(max(self.sse / tss, 1e-26)) + k + sum(PHI_COST[p] for t in self.terms for p in t)


def _without_shape(form, t, i):
    """The form less shape i of term t, the exponents of that term free again."""
    d = form.d
    s = form.layout()[t][0]
    k = s + d + i * (d + 1)
    keep = np.r_[np.arange(k), np.arange(k + d + 1, len(form.th))]
    f = Form([tuple(n for j, n in enumerate(x) if (q, j) != (t, i)) for q, x in enumerate(form.terms)],
             form.th[keep], d, form.free[keep])
    f.free[s:s + d] = True
    return f


def _simplify(form, L, y, tss, late, tries=450):
    """Set the free exponents to a natural value, the others fitted again each
    time, as long as the score improves: first the small ones to zero
    together, then one at a time, two when one does not help; drop the shapes
    that do not pay their price; then try the neighbours. At most `tries`
    fits."""
    n, left = len(y), [tries]
    key = lambda f: f.score(n, tss)

    def attempt(vals, base, iters=12):
        left[0] -= 1
        f = base.copy()
        for i, v in vals:
            f.th[i], f.free[i] = v, False
        return f.fit(L, y, iters)

    def stop():
        return left[0] <= 0 or late()

    def near(i, base, k):
        out = sorted(NATURAL, key=lambda v: abs(v - base.th[i]))[:k]
        if 0.0 not in out and abs(base.th[i]) < 1.0:
            out.append(0.0)
        return out

    def fix(best):
        for lim in (0.25, 0.08):                                # the small ones together
            small = [i for i in best.slots() if best.free[i] and abs(best.th[i]) < lim]
            if len(small) > 1:
                f = attempt([(i, 0.0) for i in small], best, 25)
                if key(f) < key(best):
                    best = f
                    break
        while not stop():
            free = [i for i in best.slots() if best.free[i]]
            if not free:
                break
            hit = min((attempt([(i, v)], best) for i in free for v in near(i, best, 2)), key=key)
            if not key(hit) < key(best) and 2 <= len(free) <= 5:
                pairs = [attempt([(p, u), (q, v)], best) for p, q in itertools.combinations(free, 2)
                         for u in near(p, best, 2) for v in near(q, best, 2)]
                hit = min(pairs + [hit], key=key)
            if not key(hit) < key(best):
                hit = min((attempt([(i, v)], best) for i in free
                           for v in sorted({round(best.th[i] * 3) / 3, round(best.th[i], 1)})), key=key)
            if not key(hit) < key(best):
                break
            best = hit
        return best

    best = fix(form)
    for _round in range(3):
        hit = None
        for t, names in enumerate(best.terms):                  # shapes that do not pay
            for i in range(len(names)):
                if not stop():
                    f = _without_shape(best, t, i).fit(L, y, 25)
                    if n * math.log(max(f.sse, 1e-300) / max(best.sse, 1e-300)) < 30.0:
                        f = fix(f)
                        if key(f) < key(hit or best):
                            hit = f
        if hit is None:
            for i in best.slots():                              # neighbours
                if stop():
                    break
                if best.free[i] or abs(best.th[i]) < 1e-12:
                    continue
                for v in sorted(NATURAL, key=lambda v: abs(v - best.th[i]))[:3]:
                    if abs(v - best.th[i]) > 1e-9:
                        f = attempt([(i, v)], best)
                        if key(f) < key(hit or best):
                            hit = f
        if hit is None:
            break
        best = hit
    return best.fit(L, y, 40)


def _natural(form):
    """Every exponent of the form has a natural value."""
    return all(not form.free[i] and _exp_cost(form.th[i]) < 5.0 for i in form.slots())


# -------------------------------------------------------------- diagnostics

def _ftest(r0, r1, k, n, kt):
    """p-value of k more terms (kt in all) that take the residual from r0 to r1."""
    from scipy.stats import f as F
    if r1 <= 0 or n - kt < 5:
        return 1.0
    return float(F.sf(max(r0 - r1, 0.0) / k / (r1 / (n - kt)), k, n - kt))


def _standard(A):
    return (A - A.mean(0)) / np.maximum(A.std(0), 1e-12)


def _lack_of_fit(form, L, y):
    """True when the residual still depends on the columns (F test, 1 %)."""
    cur = form.solve_lin(L, y)
    if cur is None:
        return True
    r = cur[2]
    n, d = L.shape
    Z = _standard(L)
    A = np.column_stack([np.ones(n)] + [Z[:, j] for j in range(d)]
                        + [Z[:, i] * Z[:, j] for i in range(d) for j in range(i, d)]
                        + [Z[:, j] ** 3 for j in range(d)])
    if n < A.shape[1] + 20:
        A = A[:, :1 + d + d * (d + 1) // 2]
    q = np.linalg.qr(A)[0]
    e = r - q @ (q.T @ r)
    return _ftest(float(r @ r), float(e @ e), A.shape[1] - 1, n, A.shape[1]) < 0.01


def _blocks(X, L):
    """Smooth functions of each column, and of each pair of columns."""
    n, d = X.shape
    Z, M = _standard(X), _standard(L)
    own = {j: np.column_stack([Z[:, j], Z[:, j] ** 2, Z[:, j] ** 3, M[:, j], M[:, j] ** 2]) for j in range(d)}
    pair = {(i, j): np.column_stack([Z[:, i] * Z[:, j], Z[:, i] ** 2 * Z[:, j],
                                     Z[:, i] * Z[:, j] ** 2, M[:, i] * M[:, j]])
            for i in range(d) for j in range(i + 1, d)}
    if n < 1 + 5 * d + 4 * len(pair) + 25:
        pair = {k: v[:, :1] for k, v in pair.items()}
    return own, pair


def _rss(blocks, y):
    A = np.column_stack([np.ones(len(y))] + blocks)
    return float(np.sum((y - A @ np.linalg.lstsq(A, y, rcond=1e-10)[0]) ** 2)), A.shape[1]


def smooth_share(X, y):
    """Share of the variance of y a smooth fit leaves, corrected for its
    number of terms: about the noise, plus what the fit cannot follow."""
    own, pair = _blocks(X, np.log(np.abs(X)))
    r, k = _rss(list(own.values()) + list(pair.values()), y)
    n = len(y)
    return (r / max(n - k, 1)) / max(float(np.var(y)), 1e-300)


def _groups(X, L, y):
    """Columns that act together in a sum: two columns are linked when their
    cross terms matter to y beyond a smooth function of each. Returns, when
    there are two groups or three, each group and y less the smooth part of
    the others."""
    n, d = X.shape
    own, pair = _blocks(X, L)
    full, kt = _rss(list(own.values()) + list(pair.values()), y)
    tss = float(np.sum((y - y.mean()) ** 2))
    comp = {j: {j} for j in range(d)}
    active = set()
    for j in range(d):
        r0 = _rss([b for k, b in own.items() if k != j] + [b for k, b in pair.items() if j not in k], y)[0]
        if _ftest(r0, full, 5, n, kt) < 1e-4 and (r0 - full) > 3e-4 * tss:
            active.add(j)
    for (i, j), b in pair.items():
        if i in active and j in active:
            r0 = _rss(list(own.values()) + [v for k, v in pair.items() if k != (i, j)], y)[0]
            if _ftest(r0, full, b.shape[1], n, kt) < 1e-4 and (r0 - full) > 3e-4 * tss:
                u = comp[i] | comp[j]
                for k in u:
                    comp[k] = u
    groups = sorted({tuple(sorted(comp[j])) for j in active})
    if not 2 <= len(groups) <= 3:
        return []
    parts = [np.column_stack([own[j] for j in g] + [pair[k] for k in pair if k[0] in g and k[1] in g])
             for g in groups]
    c = np.linalg.lstsq(np.column_stack([np.ones(n)] + parts), y, rcond=1e-10)[0]
    fits, s = [], 1
    for b in parts:
        fits.append(b @ c[s:s + b.shape[1]])
        s += b.shape[1]
    return [(g, y - sum(f for k, f in enumerate(fits) if k != i)) for i, g in enumerate(groups)]


# ------------------------------------------------------------------ search

def _starts(rng, S, d):
    K = np.zeros((S, d + 1))
    vals = np.array([-2, -1.5, -1, -.5, .5, 1, 1.5, 2])
    for s in range(S):
        m = int(rng.integers(1, min(3, d) + 1))
        K[s, 1 + rng.choice(d, size=m, replace=False)] = rng.choice(vals, size=m)
        K[s, 0] = rng.normal(0.0, 1.2)
    return K


def _sparse(rng, d, m0, m1):
    v = np.zeros(d)
    m = int(rng.integers(m0, min(m1, d) + 1))
    if m:
        v[rng.choice(d, size=m, replace=False)] = rng.choice(np.array([-2, -1, -.5, .5, 1, 2]), size=m)
    return v


def _best_of(rough, keep):
    """The forms of the lowest residual, one per kind."""
    out, seen = [], set()
    for _s, _i, f in sorted(rough, key=lambda r: r[:2]):
        if f.terms not in seen:
            seen.add(f.terms)
            out.append(f)
        if len(out) >= keep:
            break
    return out


def _one_term(rng, L, y, late, reps):
    """The best single terms (with a0) on y itself, whatever its sign."""
    d, rough = L.shape[1], []
    for rep in range(reps * len(ONE_PHI)):
        if late():
            break
        nm = ONE_PHI[rep % len(ONE_PHI)]
        th = _sparse(rng, d, 1, 2) if nm is None else np.r_[
            _sparse(rng, d, 0, 2) * ((rep // len(ONE_PHI)) % 2), rng.normal(0, 1), _sparse(rng, d, 1, 2)]
        f = Form(((nm,) if nm else (),), th, d).fit(L, y, 12)
        if math.isfinite(f.sse):
            rough.append((f.sse, rep, f))
    out = _best_of(rough, 5)
    if all(f.terms != ((),) for f in out):
        out += [f for f in _best_of([r for r in rough if r[2].terms == ((),)], 1)]
    return [f.fit(L, y, 30) for f in out]


def shape_forms(X, y, deadline=None, keep=6, verbose=False):
    """The best simplified forms of X (columns of one sign) and y, the best
    first; [] when a smooth fit already leaves more than SMOOTH_GATE of the
    variance. The stages stop at the first form that is natural and leaves no
    trace of the columns in the residual."""
    t0 = time.time()
    late = (lambda: False) if deadline is None else (lambda: time.time() > deadline)
    rng = np.random.default_rng(20261229)
    n, d = X.shape
    tss = float(np.sum((y - y.mean()) ** 2))
    if not tss > 0 or smooth_share(X, y) > SMOOTH_GATE:
        return []
    L = np.log(np.abs(X))
    L = L - L.mean(axis=0)
    key = lambda f: f.score(n, tss)

    def enough(f, what):
        ok = math.isfinite(f.sse) and _natural(f) and not _lack_of_fit(f, L, y)
        if verbose:
            print("   %-12s %.1fs %s %.2e %s" % (what, time.time() - t0, f.terms, f.sse / tss, "enough" if ok else ""))
        return ok

    sgn = 1.0 if np.sum(y > 0) >= np.sum(y < 0) else -1.0
    good, logs = sgn * y > 0, []
    if good.mean() > 0.9:                                      # noise constant, then proportional
        ay = np.abs(y[good])
        logs = [(L[good], np.log(ay), ay / ay.max()), (L[good], np.log(ay), np.ones(len(ay)))]

    def from_logs(names, c, K, k_best, base):
        lg, z, w = base
        B, out = np.column_stack([np.ones(len(z)), lg]), []
        for s in np.argsort(c, kind="stable")[:k_best]:
            if np.isfinite(c[s]):
                tot = np.zeros(len(z))
                for i, nm in enumerate(names):
                    tot = tot + _lphi(nm, B @ K[s, i * (d + 1):(i + 1) * (d + 1)])[0]
                p = np.linalg.lstsq(B * w[:, None], (z - tot) * w, rcond=None)[0][1:]
                out.append(Form((names,), np.r_[p, K[s]], d).fit(L, y, 30))
        return out

    # 1. a power law
    p0 = np.zeros(d)
    if logs:
        lg, z, w = logs[0]
        p0 = np.linalg.lstsq(np.column_stack([np.ones(len(z)), lg]) * w[:, None], z * w, rcond=None)[0][1:]
    pool = [_simplify(Form(((),), p0, d).fit(L, y), L, y, tss, late)]
    done = enough(pool[0], "power")
    # 2. one shape
    if not done and logs:
        for base in logs:
            for nm in PHI:
                if not late():
                    pool += from_logs((nm,), *_log_stage(*base, (nm,), _starts(rng, 40, d), 36), 2, base)
        pool.sort(key=key)
        pool = sorted([_simplify(f, L, y, tss, late) for f in pool[:4] if not late()] + pool, key=key)
        done = enough(pool[0], "one shape")
    # 3. a sum of effects of separate columns
    if not done and not late():
        found = []
        for g, yg in _groups(X, L, y):
            Lg, tg = L[:, list(g)], float(np.sum((yg - yg.mean()) ** 2))
            fs = [_simplify(f, Lg, yg, tg, late, 120) for f in _one_term(rng, Lg, yg, late, 8 + 6 * len(g))]
            fs.sort(key=lambda f: f.score(n, tg))
            found.append((g, fs[:3] + [f for f in fs[3:] if f.terms == ((),)]))
        if found and all(fs for _g, fs in found):
            sums = []
            for combo in itertools.islice(itertools.product(*[fs for _g, fs in found]), 36):
                th, fr = [], []
                for (g, _fs), f in zip(found, combo):
                    g, lg_, m = list(g), len(g), len(f.terms[0])
                    big, free = np.zeros(d + m * (d + 1)), np.zeros(d + m * (d + 1), bool)
                    big[g], free[g] = f.th[:lg_], f.free[:lg_]
                    for i in range(m):
                        k, kk = lg_ + i * (lg_ + 1), d + i * (d + 1)
                        big[kk], free[kk] = f.th[k], True
                        big[[kk + 1 + j for j in g]] = f.th[k + 1:k + 1 + lg_]
                        free[[kk + 1 + j for j in g]] = f.free[k + 1:k + 1 + lg_]
                    th.append(big)
                    fr.append(free)
                sums.append(Form([f.terms[0] for f in combo], np.concatenate(th), d, np.concatenate(fr)).fit(L, y, 30))
            sums.sort(key=key)
            pool = sorted([_simplify(f, L, y, tss, late) for f in sums[:3]] + sums + pool, key=key)
            done = enough(pool[0], "sum")
    # 4. two shapes
    if not done and logs and not late():
        heads, seen = [], set()
        for f in pool:
            if len(f.terms) == 1 and len(f.terms[0]) == 1 and f.terms[0][0] not in seen:
                seen.add(f.terms[0][0])
                heads.append(f)
            if len(heads) == 3:
                break
        for h in heads:
            for nm in PHI:
                if not late():
                    names = (h.terms[0][0], nm)
                    K0 = np.column_stack([np.repeat(h.th[None, d:2 * d + 1], 20, axis=0), _starts(rng, 20, d)])
                    pool += from_logs(names, *_log_stage(*logs[0], names, K0, 27), 1, logs[0])
        pool.sort(key=key)
        pool = sorted([_simplify(f, L, y, tss, late) for f in pool[:3] if not late()] + pool, key=key)
        done = enough(pool[0], "two shapes")
    # 5. thresholds, and sums that share columns
    if not done and not late():
        rough = []
        for rep in range(360):
            if late():
                break
            nm = SUM_PHI[rep % len(SUM_PHI)]
            th = np.r_[_sparse(rng, d, 0, 2), rng.normal(0, 1), _sparse(rng, d, 1, 2)]
            if nm in RELU and (rep // len(SUM_PHI)) % 2:
                f = Form(((nm,),), th, d)
            else:
                f = Form(((nm,), ()), np.r_[th, _sparse(rng, d, 1, 2)], d)
            f.fit(L, y, 5)
            if math.isfinite(f.sse):
                rough.append((f.sse, rep, f))
        pool = sorted([f.fit(L, y, 40) for f in _best_of(rough, 8)] + pool, key=key)
        enough(pool[0], "mixed")
    pool = [f for f in pool if math.isfinite(f.sse)]
    if not pool:
        return []
    lim = n * math.log(max(min(f.sse for f in pool) / tss, 1e-26)) + 40.0
    near = [f for f in pool if n * math.log(max(f.sse / tss, 1e-26)) < lim]
    pick = sorted(near, key=key)[:5]
    pick += [f for f in sorted(near, key=lambda f: f.sse)[:5] if all(f is not g for g in pick)]
    out, seen = [], set()
    for f in pick:
        g = f if _natural(f) or late() else _simplify(f, L, y, tss, late, 250)
        k = (g.terms, tuple(np.round(g.th[~g.free], 3)), round(g.sse / tss, 8))
        if k not in seen:
            seen.add(k)
            out.append(g)
    return sorted(out, key=key)[:keep]


def describe(form, names):
    """The form as text, constants left out (for traces and tests)."""
    d = form.d

    def mono(e):
        return "*".join("%s^%.3g" % (nm, v) for nm, v in zip(names, e) if abs(v) > 1e-9) or "1"
    out = []
    for s, t in form.layout():
        k = [s + d + i * (d + 1) for i in range(len(t))]
        out.append(" * ".join([mono(form.th[s:s + d])] + [
            "%s[%s]" % (nm, mono(form.th[j + 1:j + 1 + d])) for nm, j in zip(t, k)]))
    return "  +  ".join(out)
