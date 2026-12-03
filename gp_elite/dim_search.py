"""[v0.4] Dimensionally-constrained SEARCH — the "heavier change" the v0.3
dimensions.py auditor left on the roadmap.

dimensions.py checks formulas *after* the search. This module constrains the
search *itself*: it only ever builds expression trees that are dimensionally
sound and of the requested target dimension, so the engine never spends budget
on physically meaningless candidates.

It deliberately reuses gp_elite.dimensions for all dimension algebra (dicts like
{"m": 1, "s": -1}, _infer, _mul, _pow, _eq). One source of truth: if the auditor
and the search ever disagree, that's a bug, and this design makes it impossible.

Measured effect (minimal GP loop, homogeneous monomials, 6 seeds/point):
    variables   3     4     5     6     7
    typed     6/6   6/6   6/6   6/6   0/6*
    control   1/6   0/6   0/6   0/6   0/6
    (*) n=7 exceeds what MAX_INIT_DEPTH can represent; typed still produces
        valid-but-incomplete laws (median R2 0.71) where control produces none.
From n=4 up, the unconstrained search found ZERO dimensionally valid
expressions across every seed.

Public API
----------
    feat_dims = {0: {"kg": 1}, 1: {"m": 1, "s": -1}}     # per feature index
    target    = {"kg": 1, "m": 2, "s": -2}
    tree  = typed_random_tree(target, max_depth, feat_dims, rng)
    child = typed_mutate(tree, feat_dims, max_depth, rng)
    c1, c2 = typed_crossover(p1, p2, feat_dims, rng)
    ok    = is_typed_valid(tree, feat_dims, target)
"""
import random

from .core import Node
from .dimensions import (_infer, _mul, _inv, _pow, _eq, _is_dimensionless,
                         _DimError, DIMENSIONLESS, _leaf_dim, _combine)

_TRANSCENDENTAL = ("exp", "log", "sin", "cos", "tanh", "arcsin")   # [1.3-A1]


def _ok(op, ops):
    """[v0.7] Respect du pool `operators=`. ops=None : aucun filtrage
    (comportement historique) ; sinon, seuls les operateurs du pool sont
    produits. Sans ce filtre, le generateur type produisait sin/cos meme avec
    le pool par defaut 'physical', qui n'en contient pas."""
    return ops is None or op in ops


# ── canonical hashable key for a dimension dict ─────────────────────────────

def _key(d):
    out = [(k, round(float(v), 9)) for k, v in d.items() if abs(v) > 1e-9]
    out.sort()
    return tuple(out)


def _norm_feat_dims(feat_dims):
    """Accept {0: {...}} or {'X[0]': {...}} -> always 'X[i]' keys (as _infer wants)."""
    out = {}
    for k, v in feat_dims.items():
        key = k if str(k).startswith("X[") else f"X[{k}]"
        out[key] = dict(v)
    return out


def _feat_list(fd):
    """Ordered list of (name, dim) for X[0], X[1], ... present in fd."""
    items = []
    i = 0
    while f"X[{i}]" in fd:
        items.append((f"X[{i}]", fd[f"X[{i}]"]))
        i += 1
    return items


# ── reachability: is `target` in the rational span of the feature dims? ─────

def _reachable(target, feats, _cache):
    if _is_dimensionless(target):
        return True
    k = _key(target)
    if k in _cache:
        return _cache[k]
    try:
        import numpy as np
        bases = sorted({b for _, d in feats for b in d} | set(target))
        if not bases or not feats:
            r = _is_dimensionless(target)
        else:
            V = np.array([[float(d.get(b, 0)) for _, d in feats] for b in bases])
            y = np.array([float(target.get(b, 0)) for b in bases])
            sol, *_ = np.linalg.lstsq(V, y, rcond=None)
            r = bool(np.linalg.norm(V @ sol - y) < 1e-6)
    except Exception:
        r = True                       # numpy absent / degenerate: don't prune
    _cache[k] = r
    return r


# ── what _build reuses from one call to the next ────────────────────────────
#
# [v0.9] _build runs millions of times in a typed fit (phase 3 profile of
# Feynman II.11.3: 86 % of the time). At each call it computed again the key
# of every feature dimension and twice the key of its target, the
# reachability of the target (a least-squares solve) with a cache rebuilt at
# every mutation, its list of productions, and the dimension dicts of its
# subtrees. None of these draws a random number. They are now computed once
# per set of units and pool of operators, and kept: a dimension travels
# through _build as its exact key (the sorted items of its dict, floats
# untouched), and every result is computed from the same floats as before,
# then memorised. Every draw, and the order of the draws, is unchanged, so
# the trees built are the same.

_CTX = {}
_EMPTY = ()
_MEMO_MAX = 200000


def _ek(d):
    """Exact key of a dimension dict: its items sorted, values untouched."""
    return tuple(sorted(d.items()))


class _Ctx:
    __slots__ = ("feats", "terms", "reach", "prods", "info", "mi", "pw")


def _context(feats, ops):
    sig = (tuple((name, _ek(d)) for name, d in feats), ops)
    ctx = _CTX.get(sig)
    if ctx is not None:
        return ctx
    if len(_CTX) >= 64:
        _CTX.clear()
    ctx = _Ctx()
    ctx.feats = feats
    ctx.terms = {}
    for name, d in feats:
        ctx.terms.setdefault(_key(d), []).append(name)
    ctx.reach = {}
    ctx.info = {}
    ctx.mi = {}
    ctx.pw = {}
    prods = {}
    for dimless in (False, True):
        p = [("neg",), ("abs",), ("+",), ("-",), ("sqrt",), ("sq",), ("cube",)]
        if dimless:
            p += [(f,) for f in _TRANSCENDENTAL]
        for A in [d for _, d in feats] + [dict(DIMENSIONLESS)]:
            p.append(("*", _ek(A)))
            p.append(("/", _ek(A)))
        # cube n'etait pas produit historiquement : seulement si le pool le demande
        # [1.3-A1] arcsin non plus : seulement dans un pool qui l'a
        prods[dimless] = tuple(q for q in p if _ok(q[0], ops) and
                               (q[0] not in ("cube", "arcsin") or ops is not None))
    ctx.prods = prods
    _CTX[sig] = ctx
    return ctx


def _info(ctx, ek):
    """(dimensionless?, feature names of exactly this dimension, reachable?)
    for the dimension of exact key `ek`."""
    r = ctx.info.get(ek)
    if r is None:
        if len(ctx.info) >= _MEMO_MAX:
            ctx.info.clear()
        target = dict(ek)
        dimless = _is_dimensionless(target)
        tk = _key(target)
        if dimless:
            reach = True
        else:
            reach = ctx.reach.get(tk)
            if reach is None:
                reach = ctx.reach[tk] = _reachable(target, ctx.feats, {})
        r = ctx.info[ek] = (dimless, ctx.terms.get(tk, _EMPTY), reach)
    return r


def _mi(ctx, a, b):
    """Exact key of _mul(a, _inv(b))."""
    k = (a, b)
    r = ctx.mi.get(k)
    if r is None:
        if len(ctx.mi) >= _MEMO_MAX:
            ctx.mi.clear()
        r = ctx.mi[k] = _ek(_mul(dict(a), _inv(dict(b))))
    return r


def _pw(ctx, a, p):
    """Exact key of _pow(a, p)."""
    k = (a, p)
    r = ctx.pw.get(k)
    if r is None:
        if len(ctx.pw) >= _MEMO_MAX:
            ctx.pw.clear()
        r = ctx.pw[k] = _ek(_pow(dict(a), p))
    return r


# ── constructive generation ─────────────────────────────────────────────────

def _build(target, depth, feats, rng, cache, budget, ops=None):
    """Return a tree of dimension exactly `target`, or None. (`cache` is no
    longer used: what it held is kept per set of units, see _context.)"""
    return _build_ek(_ek(target), depth, _context(feats, ops), rng, budget)


def _build_ek(ek, depth, ctx, rng, budget):
    budget[0] -= 1
    if budget[0] <= 0:
        return None
    dimless, terms, reach = _info(ctx, ek)
    if not reach:
        return None

    if depth <= 0:
        if terms:
            return Node(rng.choice(terms))
        return Node(round(rng.uniform(-3, 3), 4)) if dimless else None

    if terms and rng.random() < 0.30:
        return Node(rng.choice(terms))
    if dimless and rng.random() < 0.12:
        return Node(round(rng.uniform(-3, 3), 4))

    prods = list(ctx.prods[dimless])
    rng.shuffle(prods)

    for p in prods:
        op = p[0]
        if op in ("neg", "abs"):
            c = _build_ek(ek, depth - 1, ctx, rng, budget)
            if c is not None:
                return Node(op, c)
        elif op in ("+", "-"):
            l = _build_ek(ek, depth - 1, ctx, rng, budget)
            if l is None:
                continue
            r = _build_ek(ek, depth - 1, ctx, rng, budget)
            if r is not None:
                return Node(op, l, r)
        elif op == "sqrt":
            c = _build_ek(_pw(ctx, ek, 2), depth - 1, ctx, rng, budget)
            if c is not None:
                return Node("sqrt", c)
        elif op == "sq":
            c = _build_ek(_pw(ctx, ek, 0.5), depth - 1, ctx, rng, budget)
            if c is not None:
                return Node("sq", c)
        elif op == "cube":
            c = _build_ek(_pw(ctx, ek, 1.0 / 3.0), depth - 1, ctx, rng, budget)
            if c is not None:
                return Node("cube", c)
        elif op in _TRANSCENDENTAL:
            c = _build_ek(_EMPTY, depth - 1, ctx, rng, budget)
            if c is not None:
                return Node(op, c)
        elif op == "*":
            A = p[1]
            l = _build_ek(A, depth - 1, ctx, rng, budget)
            if l is None:
                continue
            r = _build_ek(_mi(ctx, ek, A), depth - 1, ctx, rng, budget)
            if r is not None:
                return Node("*", l, r)
        elif op == "/":
            A = p[1]
            l = _build_ek(A, depth - 1, ctx, rng, budget)
            if l is None:
                continue
            r = _build_ek(_mi(ctx, A, ek), depth - 1, ctx, rng, budget)
            if r is not None:
                return Node("/", l, r)

    if terms:
        return Node(rng.choice(terms))
    return Node(round(rng.uniform(-3, 3), 4)) if dimless else None


def _monomial_tree(target, feats, rng, max_terms=12, ops=None):
    """CHEMIN RAPIDE : resout directement les exposants entiers e_i tels que
    prod(dim_i ^ e_i) == target (moindres carres + arrondi + verification),
    puis construit l'arbre produit correspondant. Evite la recherche aveugle,
    qui coute ~0.65 s/arbre sur des unites composees.
    Retourne None si aucune solution entiere courte n'est trouvee.

    [v1.2-D0] max_terms passe de 8 a 12. Feynman III.19.51,
    m·q^4/(eps^2·h^2), demande 9 facteurs : refuse ici, il tombait dans la
    recherche aveugle, qui echouait 9 fois sur 10 et prenait ~440 a 735 s
    au depart du fit (benchmarks/results_1.2/d0/D0.md). Sur les 81 fits de
    D0, seul ce depart change."""
    try:
        import numpy as np
    except Exception:
        return None
    if not feats:
        return None
    bases = sorted({b for _, d in feats for b in d} | set(target))
    if not bases:
        return None
    V = np.array([[float(d.get(b, 0.0)) for _, d in feats] for b in bases])
    yv = np.array([float(target.get(b, 0.0)) for b in bases])
    try:
        sol, *_ = np.linalg.lstsq(V, yv, rcond=None)
    except Exception:
        return None

    # plusieurs arrondis candidats : la solution moindres carres n'est pas
    # forcement entiere, on essaie quelques perturbations dans le noyau
    cands = [np.round(sol)]
    for _ in range(6):
        cands.append(np.round(sol + np.array(
            [rng.uniform(-0.6, 0.6) for _ in range(len(sol))])))
    for e in cands:
        if np.linalg.norm(V @ e - yv) > 1e-6:
            continue
        if np.abs(e).sum() > max_terms or np.abs(e).max() > 4:
            continue
        if not _ok("/", ops) and np.any(e < 0):
            continue                     # pool sans division : exposants >= 0
        node = None
        for i, k in enumerate(e):
            k = int(k)
            if k == 0:
                continue
            name = feats[i][0]
            for _ in range(abs(k)):
                leaf = Node(name)
                if k > 0:
                    node = leaf if node is None else Node("*", node, leaf)
                else:
                    node = (Node("/", Node(1.0), leaf) if node is None
                            else Node("/", node, leaf))
        if node is None:
            continue
        # coefficient libre devant, que le LM ajustera
        return Node("*", Node(round(rng.uniform(-2, 2), 4)), node)
    return None


def infer_dim(tree, feat_dims):
    """[v0.5] Dimension de `tree`, ou None s'il est INTERNEMENT incoherent
    (addition de grandeurs non homogenes, exposant dimensionne...).

    Sert au mode « constante mystere » : on n'exige plus que l'arbre atteigne
    la dimension cible, seulement qu'il ait UNE dimension bien definie. La
    constante de tete absorbe l'ecart avec la cible.
    """
    fd = _norm_feat_dims(feat_dims)
    try:
        return _infer(tree, fd)
    except _DimError:
        return None
    except Exception:
        return None


def _surrogate_target(feats, rng, max_exp=2):
    """[v0.5] Tire une dimension ATTEIGNABLE au hasard : le monome
    prod(dim_i ^ e_i) avec e_i entiers dans [-max_exp, max_exp].

    En mode « constante mystere » la cible n'est plus imposee, mais la
    generation typee a quand meme besoin d'une cible pour construire. On lui
    en fournit une tiree au sort : la population initiale couvre ainsi
    plusieurs classes dimensionnelles, et la selection retient celle qui colle
    aux donnees. Les trois lois de reference sont dans cet espace :
    Hooke e=(1), Newton e=(1,1,-2), gaz parfaits e=(1,1,-1).
    """
    if not feats:
        return {}
    out = {}
    for _name, d in feats:
        e = rng.randint(-max_exp, max_exp)
        if e == 0:
            continue
        for b, v in d.items():
            out[b] = out.get(b, 0.0) + e * float(v)
    return {k: v for k, v in out.items() if abs(v) > 1e-9}


def typed_random_tree(target_dim, max_depth, feat_dims, rng=None, tries=40,
                      unknown_constant=False, ops=None):
    """Random tree GUARANTEED to have dimension `target_dim`. None if impossible.

    [v0.5] Si unknown_constant, `target_dim` est ignore : on tire une cible de
    substitution atteignable, et l'arbre rendu a une dimension quelconque mais
    bien definie.
    """
    rng = rng or random
    fd = _norm_feat_dims(feat_dims)
    feats = _feat_list(fd)
    cache = {}
    if unknown_constant:
        for _ in range(6):
            tgt = _surrogate_target(feats, rng)
            for _ in range(2):
                t = _monomial_tree(tgt, feats, rng, ops=ops)
                if t is not None:
                    return t
            t = _build(tgt, rng.randint(2, max(2, max_depth)),
                       feats, rng, cache, [4000], ops)
            if t is not None:
                return t
        return None
    tgt = dict(target_dim)
    # chemin rapide d'abord (majorite des cas, quasi instantane)
    for _ in range(3):
        t = _monomial_tree(tgt, feats, rng, ops=ops)
        if t is not None:
            return t
    for _ in range(tries):
        d = rng.randint(2, max(2, max_depth))
        t = _build(tgt, d, feats, rng, cache, [4000], ops)
        if t is not None:
            return t
    return None


# ── dimension-preserving mutation & crossover ───────────────────────────────

def _nodes(t):
    out, stack = [], [t]
    while stack:
        n = stack.pop()
        out.append(n)
        if n.left is not None:
            stack.append(n.left)
        if n.right is not None:
            stack.append(n.right)
    return out


def _graft(root, old, new):
    if root is old:
        return new
    if root.left is None and root.right is None:
        return root
    l = _graft(root.left, old, new) if root.left is not None else None
    r = _graft(root.right, old, new) if root.right is not None else None
    return Node(root.value, l, r)


def typed_mutate(tree, feat_dims, max_depth, rng=None, ops=None):
    """Replace a random subtree by a fresh one of the SAME dimension."""
    rng = rng or random
    fd = _norm_feat_dims(feat_dims)
    ctx = _context(_feat_list(fd), ops)
    nodes = _nodes(tree)
    rng.shuffle(nodes)
    for pick in nodes:
        try:
            d = _infer(pick, fd)
        except _DimError:
            continue
        ek = _ek(d)
        for _ in range(12):
            sub = _build_ek(ek, rng.randint(1, max(2, max_depth)), ctx, rng,
                            [2000])
            if sub is not None:
                return _graft(tree, pick, sub).copy()
    return tree


def _infer_all(root, fd):
    """[v0.9] The dimension of every subtree of `root`, in one pass from the
    leaves up: {id(node): dimension dict, or None where _infer would raise
    _DimError}. The same rules as _infer (dimensions._leaf_dim and _combine),
    but each subtree is inferred once instead of once per ancestor."""
    out = {}
    stack = [(root, False)]
    while stack:
        n, ready = stack.pop()
        if n.left is None and n.right is None:
            out[id(n)] = _leaf_dim(n.value, fd)
            continue
        if not ready:
            stack.append((n, True))
            if n.right is not None:
                stack.append((n.right, False))
            stack.append((n.left, False))
            continue
        dl = out[id(n.left)]
        dr = out[id(n.right)] if n.right is not None else None
        if dl is None or (n.right is not None and dr is None):
            out[id(n)] = None
            continue
        try:
            out[id(n)] = _combine(n, dl, dr)
        except _DimError:
            out[id(n)] = None
    return out


def typed_crossover(p1, p2, feat_dims, rng=None):
    """Swap subtrees of EQUAL dimension -> both children stay valid."""
    rng = rng or random
    fd = _norm_feat_dims(feat_dims)

    def annotated(t):
        dims = _infer_all(t, fd)
        out = []
        for n in _nodes(t):
            d = dims[id(n)]
            if d is not None:
                out.append((n, _key(d)))
        return out

    a, b = annotated(p1), annotated(p2)
    by = {}
    for n, k in b:
        by.setdefault(k, []).append(n)

    cands = []
    for n, k in a:
        if k in by:
            partners = [m for m in by[k] if not (n is p1 and m is p2)]
            if partners:
                cands.append((n, partners))
    if not cands:
        return p1.copy(), p2.copy()

    n1, partners = rng.choice(cands)
    n2 = rng.choice(partners)
    return (_graft(p1, n1, n2.copy()).copy(),
            _graft(p2, n2, n1.copy()).copy())


def _is_const_leaf(n):
    return (n is not None and n.left is None and n.right is None
            and isinstance(n.value, (int, float)) and not isinstance(n.value, bool))


def _strip_linear_scaling(node):
    """Retire un enrobage de scaling lineaire AU SOMMET : a + b*f  ->  f.

    wrap_linear_scaling() produit `a + b*inner`. La regle stricte ("une
    constante ajustee est adimensionnee") rejette l'addition `a + ...`, alors
    que physiquement `a` est un decalage exprime dans l'unite de la cible.
    On tolere donc ce motif, mais UNIQUEMENT au sommet de l'arbre : la
    contrainte reste stricte partout ailleurs.
    """
    n = node
    if n.value == "+" and n.left is not None and n.right is not None:
        if _is_const_leaf(n.left):
            n = n.right
        elif _is_const_leaf(n.right):
            n = n.left
    if n.value == "*" and n.left is not None and n.right is not None:
        if _is_const_leaf(n.left):
            n = n.right
        elif _is_const_leaf(n.right):
            n = n.left
    return n


def is_typed_valid(tree, feat_dims, target_dim, unknown_constant=False):
    """Porte de validite. STRICTEMENT alignee sur dimensions.check_dimensions.

    Une tolerance avait ete introduite ici pour accepter l'enrobage `a + b*f`
    produit par wrap_linear_scaling. Elle creait une DIVERGENCE avec
    l'auditeur : `1 + 2*x` avec x en metres etait REJETE par l'auditeur et
    ACCEPTE par la porte, ce qui vidait de sa substance la promesse d'une
    seule source de verite. Depuis que le scaling est multiplicatif seul sous
    units= (_LS_SCALE_ONLY, v0.4.1), l'enrobage additif n'apparait plus : la
    tolerance est retiree et les deux verdicts coincident a nouveau.

    [v0.5] Si unknown_constant, le critere devient la COHERENCE INTERNE seule :
    l'arbre doit avoir une dimension bien definie, pas necessairement egale a
    la cible. C'est la constante multiplicative de tete qui porte l'ecart.
    """
    fd = _norm_feat_dims(feat_dims)
    if unknown_constant:
        try:
            _infer(tree, fd)
            return True
        except Exception:
            return False
    try:
        return _eq(_infer(tree, fd), target_dim)
    except _DimError:
        return False

def normalize_units_arg(units, target_units, n_features, feature_names=None):
    """Convertit l'argument utilisateur en (FEAT_DIMS, TARGET_DIM).

    `units` accepte :
      - un dict par nom de feature : {"X0": "kg", "X1": {"m":1,"s":-1}}
      - un dict par index          : {0: "kg", 1: "m/s"}
      - une liste ordonnée         : ["kg", "m/s"]
    Les valeurs peuvent être un dict de dimensions, ou une chaîne simple
    ("kg", "m", "s"...) résolue par dimensions.unit().
    """
    def _as_dim(v):
        if v is None:
            return {}
        if isinstance(v, dict):
            return {k: float(x) for k, x in v.items()}
        return parse_unit_string(v)

    names = list(feature_names) if feature_names else [f"X{i}" for i in range(n_features)]
    feat = {}
    if isinstance(units, (list, tuple)):
        if len(units) != n_features:
            raise ValueError(f"units: {len(units)} entrées pour {n_features} features")
        for i, v in enumerate(units):
            feat[i] = _as_dim(v)
    elif isinstance(units, dict):
        for k, v in units.items():
            if isinstance(k, int):
                idx = k
            else:
                ks = str(k)
                if ks.startswith("X[") and ks.endswith("]"):
                    idx = int(ks[2:-1])
                elif ks in names:
                    idx = names.index(ks)
                elif ks.startswith("X") and ks[1:].isdigit():
                    idx = int(ks[1:])
                else:
                    raise ValueError(f"units: feature inconnue {k!r}")
            feat[idx] = _as_dim(v)
        missing = [i for i in range(n_features) if i not in feat]
        if missing:
            raise ValueError(f"units: unités manquantes pour les features {missing}")
    else:
        raise TypeError("units doit être un dict ou une liste")

    if target_units is None:
        raise ValueError("target_units est requis quand units est fourni")
    return feat, _as_dim(target_units)


# ── parseur de chaînes d'unités composées ("m/s", "kg*m/s^2", "N", "J") ─────

_DERIVED = {
    "N":  {"kg": 1, "m": 1, "s": -2},
    "J":  {"kg": 1, "m": 2, "s": -2},
    "W":  {"kg": 1, "m": 2, "s": -3},
    "Pa": {"kg": 1, "m": -1, "s": -2},
    "Hz": {"s": -1},
    "C":  {"A": 1, "s": 1},
    "V":  {"kg": 1, "m": 2, "s": -3, "A": -1},
    "ohm": {"kg": 1, "m": 2, "s": -3, "A": -2},
    "T":  {"kg": 1, "s": -2, "A": -1},
    "rad": {}, "sr": {},
}


def parse_unit_string(s):
    """'m/s' -> {'m':1,'s':-1} ; 'kg*m/s^2' -> ... ; 'J' -> {kg,m^2,s^-2}

    Reconnait les unites SI de base, les unites derivees usuelles, et les
    operateurs * / ^ ( ).

    [CORRECTIF] Validation STRICTE de la chaine. La version precedente
    acceptait silencieusement des entrees mal formees : 'm garbage' -> {'m':1},
    'm/(s' -> {'m':1,'s':-1}, 'kg**m' -> {'kg':1,'*':1}, '@@@' -> {}. Une unite
    mal saisie produisait alors une contrainte dimensionnelle fausse SANS
    aucun avertissement, ce qui est pire que pas de contrainte du tout.
    Toute chaine invalide leve desormais ValueError.
    """
    import re
    from .dimensions import _mul, _inv, _pow, unit as _unit

    txt = str(s).strip()
    if txt in ("", "1", "-", "none", "dimensionless"):
        return {}

    # 1) aucun caractere etranger
    if re.search(r"[^A-Za-z0-9_.\*/^()+\-\s]", txt):
        raise ValueError("unite invalide %r : caractere non autorise" % s)
    toks = re.findall(r"[A-Za-z_]+|-?\d+(?:\.\d+)?|[*/^()]", txt)
    if "".join(toks) != re.sub(r"\s+", "", txt):
        raise ValueError("unite invalide %r : jeton non reconnu" % s)
    if toks.count("(") != toks.count(")"):
        raise ValueError("unite invalide %r : parentheses desequilibrees" % s)

    # 2) grammaire : deux unites accolees, ou deux operateurs de suite,
    #    ou un operateur en fin de chaine, sont des erreurs
    def kind(t):
        if t in "*/^": return "op"
        if t in "()":  return t
        return "num" if re.fullmatch(r"-?\d+(?:\.\d+)?", t) else "sym"
    prev = None
    for t in toks:
        k = kind(t)
        if prev in ("sym", "num", ")") and k in ("sym", "num", "("):
            raise ValueError("unite invalide %r : operateur manquant entre "
                             "%r et %r" % (s, prev_tok, t))
        if prev == "op" and k == "op":
            raise ValueError("unite invalide %r : deux operateurs consecutifs" % s)
        prev, prev_tok = k, t
    if prev == "op":
        raise ValueError("unite invalide %r : se termine par un operateur" % s)

    pos = [0]

    def peek():
        return toks[pos[0]] if pos[0] < len(toks) else None

    # [1.5.1] A group in parentheses takes an exponent, as a unit does
    # ('(m/s)^2'); a number where a unit is expected, but the 1 of '1/s',
    # and an empty group '()' are refused, where they became dimensions of
    # their own ('10*m' gave {'10': 1, 'm': 1}). (Audit of 1.5, point 4.)
    # [after M5] So is an operator where a unit is expected: '(*)' gave
    # {'*': 1}, and with the exponent of a group '(*)^2' gave {'*': 2}.
    def exponent(d):
        if peek() == "^":
            pos[0] += 1
            e = peek()
            pos[0] += 1
            try:
                d = _pow(d, float(e))
            except (TypeError, ValueError):
                raise ValueError("unite invalide %r : exposant illisible" % s)
        return d

    def factor():
        t = peek()
        if t == "(":
            pos[0] += 1
            if peek() == ")":
                raise ValueError("unite invalide %r : groupe vide" % s)
            d = expr()
            if peek() == ")":
                pos[0] += 1
            return exponent(d)
        if t == ")":
            raise ValueError("unite invalide %r : parenthese inattendue" % s)
        if t is not None and kind(t) == "num" and t != "1":
            raise ValueError("unite invalide %r : nombre %r a la place d'une "
                             "unite" % (s, t))
        if t is not None and kind(t) == "op":
            raise ValueError("unite invalide %r : operateur %r a la place "
                             "d'une unite" % (s, t))
        pos[0] += 1
        if t is None:
            return {}
        d = dict(_DERIVED[t]) if t in _DERIVED else _unit(t)
        return exponent(d)

    def expr():
        d = factor()
        while peek() in ("*", "/"):
            op = peek()
            pos[0] += 1
            r = factor()
            d = _mul(d, r) if op == "*" else _mul(d, _inv(r))
        return d

    out = expr()
    if pos[0] != len(toks):
        raise ValueError("unite invalide %r : fin de chaine inattendue" % s)
    return out

