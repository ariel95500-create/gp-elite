"""The 0.8 speed work must not change a single result.

Each optimised routine is compared here, value for value and bit for bit, with
the 0.7.0 code it replaces (copied below as the reference). The whole engine
is also checked end to end by benchmarks/speed_equivalence.py, which compares
the models returned by two versions at equal seed on thirteen configurations.
"""
import itertools
import warnings

import numpy as np
import pytest

from gp_elite import core

_SAFE_LIMIT = core._SAFE_LIMIT


# ---------------------------------------------------------------- references
# Verbatim from gp_elite 0.7.0 (gp_elite/core.py).

def _ref_safe_div(a, b):
    a = np.clip(a, -_SAFE_LIMIT, _SAFE_LIMIT)
    b_safe = np.where(np.abs(b) < 1e-8, 1.0, b)
    with np.errstate(divide='ignore', invalid='ignore', over='ignore'):
        r = np.where(np.abs(b) < 1e-8, a, a / b_safe)
    return np.where(np.isfinite(r), r, 0.0)


def _ref_safe_pow(a, b):
    b = np.clip(b, -6.0, 6.0)
    a = np.clip(a, -100.0, 100.0)
    with np.errstate(all='ignore'):
        b_int = np.round(b)
        is_int = np.abs(b - b_int) < 1e-6
        r_int = np.sign(a) * np.power(np.abs(a) + 1e-12, np.abs(b_int))
        r_int = np.where(b_int >= 0, r_int, 1.0 / (np.abs(r_int) + 1e-12) * np.sign(r_int))
        r_real = np.power(np.abs(a) + 1e-12, b)
        r = np.where(is_int, r_int, r_real)
    return np.where(np.isfinite(r) & (np.abs(r) < _SAFE_LIMIT), r, 1.0)


def _ref_safe_pow_var(a, b):
    b = np.clip(b, -6.0, 6.0)
    a = np.clip(a, -100.0, 100.0)
    with np.errstate(all='ignore'):
        r = np.power(np.abs(a) + 1e-12, b)
    return np.where(np.isfinite(r) & (np.abs(r) < _SAFE_LIMIT), r, 1.0)


def _ref_safe_exp(a):
    with np.errstate(over='ignore', invalid='ignore'):
        r = np.exp(np.clip(a, -88.0, 88.0))
    return np.where(np.isfinite(r), r, 0.0)


# ------------------------------------------------------------------ helpers

_SPECIAL = [0.0, -0.0, 1e-9, -1e-9, 1e-8, -1e-8, 9.999999e-9, 1.0000001e-8,
            0.5, -0.5, 1.0, -1.0, 2.0, -2.0, 3.0000001, 2.9999995, 2.5, -2.5,
            6.0, -6.0, 7.5, -7.5, 99.0, 100.0, 101.0, -150.0, 1e6, -1e6, 1e7,
            -1e7, 1e300, -1e300, np.inf, -np.inf, np.nan, 5e-324]


def _same(x, y):
    """Bit-for-bit equality (signed zeros distinguished, NaN == NaN)."""
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    if x.shape != y.shape:
        return False
    both_nan = np.isnan(x) & np.isnan(y)
    bits = x.view(np.uint64) == y.view(np.uint64)
    return bool(np.all(both_nan | bits))


def _operands(rng):
    """Scalars of every kind and arrays mixing ordinary and special values."""
    sp = np.array(_SPECIAL)
    arr = np.concatenate([sp, rng.normal(0, 3, 200), rng.normal(0, 1e4, 50),
                          rng.uniform(-1e-7, 1e-7, 50)])
    rng.shuffle(arr)
    out = [arr, arr[::3]]                                   # contiguous and strided
    out += [float(v) for v in sp[::4]]                     # Python floats
    out += [np.float64(v) for v in sp[1::5]]               # NumPy scalars
    out += [np.array(v) for v in sp[2::6]]                 # 0-d arrays
    return out


# -------------------------------------------------------------------- tests

@pytest.mark.parametrize("new, ref", [
    (core._np_safe_div, _ref_safe_div),
    (core._np_safe_pow_var, _ref_safe_pow_var),
])
def test_binary_protected_ops_bit_identical(new, ref):
    rng = np.random.RandomState(0)
    ops = _operands(rng)
    n = 0
    for a, b in itertools.product(ops, ops):
        if np.ndim(a) and np.ndim(b) and np.shape(a) != np.shape(b):
            continue
        with warnings.catch_warnings():
            warnings.simplefilter("error")
            got = new(a, b)
        assert _same(got, ref(a, b)), (a, b)
        n += 1
    assert n > 300


def test_safe_pow_bit_identical():
    """_safe_pow receives constant exponents (scalar path) but must also keep
    the 0.7 values for array exponents."""
    rng = np.random.RandomState(1)
    ops = _operands(rng)
    exps = [float(v) for v in _SPECIAL] + [np.float64(v) for v in _SPECIAL]
    exps += [np.array(2.0), np.array(-3.0), np.array(np.nan), np.array(0.49999999)]
    exps += [x for x in ops if np.ndim(x)]                 # array exponents too
    n = 0
    for a in ops:
        for b in exps:
            if np.ndim(a) and np.ndim(b) and np.shape(a) != np.shape(b):
                continue
            with warnings.catch_warnings():
                warnings.simplefilter("error")
                got = core._np_safe_pow(a, b)
            assert _same(got, _ref_safe_pow(a, b)), (a, b)
            n += 1
    assert n > 500


def test_safe_exp_bit_identical():
    rng = np.random.RandomState(2)
    for a in _operands(rng):
        assert _same(core._np_safe_exp(a), _ref_safe_exp(a)), a


def _make_selector(E):
    s = object.__new__(core.EpsilonLexicaseSelector)
    s.pop = [core.Node(float(i)) for i in range(E.shape[0])]
    s.E = E
    med = np.median(E, axis=0)
    s.eps = np.median(np.abs(E - med), axis=0)
    s.n_cases = E.shape[1]
    s._case_buf = np.arange(s.n_cases)
    s._ET = np.ascontiguousarray(E.T)
    return s


def test_block_lexicase_matches_case_by_case():
    """select() (blocks of cases) must return the same parent as the 0.7
    case-by-case filter, draw for draw, and consume the random stream the
    same way."""
    rng = np.random.RandomState(0)
    n_checked = 0
    for trial in range(120):
        P = int(rng.choice([1, 2, 3, 10, 60, 200]))
        C = int(rng.choice([1, 2, 7, 50, 140, 700]))
        kind = trial % 4
        if kind == 0:
            E = rng.rand(P, C)
        elif kind == 1:        # duplicated rows (linear-scaling equivalents)
            base = rng.rand(max(1, P // 5), C)
            E = base[rng.randint(0, base.shape[0], P)]
        elif kind == 2:        # near duplicates, within epsilon
            base = rng.rand(max(1, P // 5), C)
            E = base[rng.randint(0, base.shape[0], P)] + 1e-9 * rng.rand(P, C)
        else:                  # many ties and 1e9 sentinels
            E = rng.randint(0, 3, (P, C)).astype(float)
            E[rng.rand(P, C) < 0.05] = 1e9
        s = _make_selector(E)
        for k in range(8):
            seed = trial * 100 + k
            buf0 = s._case_buf.copy()
            np.random.seed(seed)
            a = s.select().value
            state_a = np.random.get_state()
            buf_a = s._case_buf.copy()
            s._case_buf[:] = buf0
            np.random.seed(seed)
            b = s._select_reference().value
            state_b = np.random.get_state()
            assert a == b
            assert np.array_equal(buf_a, s._case_buf)
            assert np.array_equal(state_a[1], state_b[1]) and state_a[2] == state_b[2]
            n_checked += 1
    assert n_checked == 960


def _toy_memories(rng):
    """A fragment library and a co-occurrence graph filled with random
    entries, as the search would leave them."""
    lib = core.FragmentLibrary()
    hashes = []
    for i in range(60):
        node = core.Node("+", core.Node("X[%d]" % (i % 3)), core.Node(float(i)))
        h = 1000 + i
        sig = rng.normal(size=5) if i % 4 else None
        lib.fragments[h] = core.FragmentEntry(
            node=node, tau=float(rng.uniform(0.01, 3.0)), freq=1,
            best_fitness=1.0, last_gen=0, size=int(rng.randint(2, 16)),
            depth=2, root_op=["+", "*", "sin"][i % 3], semantic_signature=sig)
        hashes.append(h)
    cog = core.FragmentCoGraph()
    for _ in range(400):
        a, b = rng.choice(hashes + [5, 6, 7], 2)    # 5, 6, 7: not in the library
        cog.co[cog._key(int(a), int(b))] = float(rng.uniform(0.001, 2.0))
    return lib, cog


def test_frozen_sampling_tables_draw_the_same():
    """Inside begin_sampling()/end_sampling() the library and the graph reuse
    precomputed tables; every draw must equal the draw of the 0.7 path."""
    import random as pyrandom
    rng = np.random.RandomState(3)
    lib, cog = _toy_memories(rng)
    old_sig = core.CURRENT_RESIDUAL_SIG
    try:
        for res_sig in (None, rng.normal(size=5)):
            core.CURRENT_RESIDUAL_SIG = res_sig
            roots = list(lib.fragments)[:12] + [5]
            calls = [("sample", (2, 15, None)), ("sample", (3, 8, "+")),
                     ("sample", (40, 50, None)), ("pair", ())]
            calls += [("comp", (h,)) for h in roots]

            def run(frozen):
                pyrandom.seed(11)
                if frozen:
                    lib.begin_sampling()
                    cog.begin_sampling(lib)
                out = []
                for _ in range(30):
                    for kind, args in calls:
                        if kind == "sample":
                            r = lib.sample(*args)
                            out.append(None if r is None else core.to_string(r))
                        elif kind == "pair":
                            a, b = cog.sample_pair(lib)
                            out.append((core.to_string(a), core.to_string(b)))
                        else:
                            r = cog.sample_companion(args[0], lib)
                            out.append(None if r is None else core.to_string(r))
                lib.end_sampling()
                cog.end_sampling()
                return out, pyrandom.random()

            assert run(False) == run(True)
    finally:
        core.CURRENT_RESIDUAL_SIG = old_sig


def test_memories_never_carry_a_sampling_table_across_processes():
    import pickle
    rng = np.random.RandomState(4)
    lib, cog = _toy_memories(rng)
    lib.begin_sampling()
    cog.begin_sampling(lib)
    old_sig = core.CURRENT_RESIDUAL_SIG
    core.CURRENT_RESIDUAL_SIG = None      # toy signatures have 5 probes
    try:
        lib.sample(2, 15)
        cog.sample_pair(lib)
    finally:
        core.CURRENT_RESIDUAL_SIG = old_sig
    lib2 = pickle.loads(pickle.dumps(lib))
    cog2 = pickle.loads(pickle.dumps(cog))
    assert lib2._sampling is None and cog2._sampling is None
    # any change to a memory closes the window
    lib.evaporate()
    cog.evaporate()
    assert lib._sampling is None and cog._sampling is None


# ------------------------------------------------ incremental LM jacobian

_BIN = ["+", "-", "*", "/", "pow", "max2", "min2"]
_UN = ["sin", "cos", "tan", "tanh", "exp", "log", "sqrt", "abs", "neg", "sq",
       "cube", "step"]


def _rand_tree(rng, d, nvar):
    if d == 0 or rng.random() < 0.3:
        u = rng.random()
        if u < 0.45:
            return core.Node(rng.uniform(-3, 3))
        if u < 0.5:
            return core.Node(float(rng.choice([0.0, 1.0, -1.0, 2.0, -0.5, 1e-9])))
        return core.Node("X[%d]" % rng.randrange(nvar))
    if rng.random() < 0.6:
        return core.Node(rng.choice(_BIN), _rand_tree(rng, d - 1, nvar),
                         _rand_tree(rng, d - 1, nvar))
    return core.Node(rng.choice(_UN), _rand_tree(rng, d - 1, nvar))


def test_incremental_lm_plan_matches_compiled_function():
    """Full evaluation and every jacobian column of the incremental plan
    equal the compiled parametric function evaluated at the perturbed
    constants, bit for bit, on every operator."""
    import random as pyrandom
    rng = pyrandom.Random(0)
    X = np.random.RandomState(0).uniform(-3, 3, (40, 3))
    X[5] = 0.0
    n_cols = 0
    for _ in range(700):
        tree = _rand_tree(rng, rng.randint(1, 6), 3)
        consts = core._collect_constants_ordered(tree)
        if not consts:
            continue
        fn, _ = core.compile_parametric(tree)
        plan = core._lm_build_plan(tree, consts)
        assert fn is not None and plan is not None
        c = np.array([cn.value for cn in consts])
        with np.errstate(all="ignore"):
            base, vals = plan.full(X, c)
            assert _same(base, fn(X, c))
            for j in range(len(consts)):
                cp = c.copy()
                cp[j] += 1e-6 * (1 + abs(c[j]))
                got = base if plan.cols[j] is None else core._lm_column(plan, j, cp, vals)
                assert _same(got, fn(X, cp)), (core.to_string(tree), j)
                n_cols += 1
    assert n_cols > 800


def test_levenberg_marquardt_returns_the_same_constants(monkeypatch):
    """optimize_constants_lm with the incremental jacobian and with the 0.7
    full re-evaluation return the same tree, constant for constant."""
    import random as pyrandom
    rng = pyrandom.Random(1)
    nr = np.random.RandomState(1)
    X = nr.uniform(0.5, 3, (50, 3))
    y = X[:, 0] * np.sin(X[:, 1]) + 0.3 * X[:, 2] ** 2
    cfg = core.Config()
    trees = [_rand_tree(rng, rng.randint(2, 5), 3) for _ in range(60)]
    fast = [core.optimize_constants_lm(t, X, y, cfg) for t in trees]
    monkeypatch.setattr(core, "_lm_plan", lambda node, consts: None)
    slow = [core.optimize_constants_lm(t, X, y, cfg) for t in trees]
    for a, b in zip(fast, slow):
        assert core.to_string(a) == core.to_string(b)
        assert [float(n.value).hex() for n in core._collect_constants_ordered(a)] == \
               [float(n.value).hex() for n in core._collect_constants_ordered(b)]


# ------------------------------------------------------ tree interpreter

def test_interpreter_matches_compiled_code():
    """evaluate_vector interprets a tree until it has been evaluated a few
    times, then compiles it. Both must give the same values, bit for bit,
    for every operator, special constant and malformed leaf."""
    import random as pyrandom
    rng = pyrandom.Random(0)
    nr = np.random.RandomState(0)
    X2 = nr.uniform(-3, 3, (30, 3))
    X2[3] = 0.0
    X1 = nr.uniform(-3, 3, 30)
    specials = [0.0, -0.0, 1.0, -1.0, -0.5, 1e-9, 1e300, -1e300,
                float("inf"), float("nan"), 1e-320]
    un = _UN + ["is_even", "unknown_op"]

    def tree(d):
        if d == 0 or rng.random() < 0.3:
            u = rng.random()
            if u < 0.4:
                return core.Node(rng.uniform(-3, 3))
            if u < 0.5:
                return core.Node(float(rng.choice(specials)))
            if u < 0.53:
                return core.Node(rng.choice(["X[9]", "X[abc]", "x", 3]))
            return core.Node("X[%d]" % rng.randrange(3))
        if rng.random() < 0.6:
            right = tree(d - 1) if rng.random() > 0.03 else None
            return core.Node(rng.choice(_BIN), tree(d - 1), right)
        return core.Node(rng.choice(un), tree(d - 1))

    def compiled(t, x):
        h = t.exact_hash()
        core._COMPILE_CACHE[h] = core.compile_to_numpy(t)
        try:
            return core.evaluate_vector(t, x)
        finally:
            core._COMPILE_CACHE.pop(h, None)

    n = 0
    for _ in range(1500):
        t = tree(rng.randint(0, 6))
        for x in (X2, X1):
            core._EVAL_COUNTS.clear()
            core._COMPILE_CACHE.pop(t.exact_hash(), None)
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                assert _same(core.evaluate_vector(t, x), compiled(t, x)), \
                    core._to_np_code(t)
            n += 1
    deep = core.Node("X[0]")
    for _ in range(150):                       # beyond the interpreter's depth
        deep = core.Node("sin", deep)
    core._EVAL_COUNTS.clear()
    assert _same(core.evaluate_vector(deep, X2), compiled(deep, X2))
    assert n == 3000


# ------------------------------------------------------------ simplification
# The 0.7 simplifier (gp_elite/core.py), with its own cache.

from gp_elite.core import (Node, _is_float, _is_const, safe_tan, safe_exp,
                           safe_log, safe_sqrt, safe_div, safe_pow, BINARY_OPS)
import math

_REF_CACHE = {}

def _ref_simplify(node: Node) -> Node:
    if node is None:
        return node
    h = node.exact_hash()
    cached = _REF_CACHE.get(h)
    if cached is not None:
        return cached.copy()
    result = _ref_simplify_tree(_ref_simplify_tree(node))
    _REF_CACHE[h] = result
    return result.copy()

def _ref_simplify_tree(root: Node) -> Node:
    if root is None:
        return None
    out: dict = {}
    stack = [(root, False)]
    while stack:
        nd, processed = stack.pop()
        if processed:
            l = out.pop(id(nd.left)) if nd.left is not None else None
            r = out.pop(id(nd.right)) if nd.right is not None else None
            out[id(nd)] = _ref_simplify_node(nd.value, l, r)
        else:
            c = _REF_CACHE.get(nd.exact_hash())
            if c is not None:
                out[id(nd)] = c.copy()
                continue
            stack.append((nd, True))
            if nd.left is not None:
                stack.append((nd.left, False))
            if nd.right is not None:
                stack.append((nd.right, False))
    return out[id(root)]

def _ref_simplify_node(v, left, right) -> Node:
    if v in ('sin', 'cos', 'tan', 'tanh', 'exp', 'log', 'sqrt', 'abs', 'neg', 'sq', 'cube'):
        if _is_float(left):
            try:
                c = left.value
                if v == 'sin':
                    return Node(float(math.sin(c)))
                if v == 'cos':
                    return Node(float(math.cos(c)))
                if v == 'tan':
                    return Node(float(safe_tan(c)))
                if v == 'tanh':
                    return Node(float(math.tanh(c)))
                if v == 'exp':
                    return Node(float(safe_exp(c)))
                if v == 'log':
                    return Node(float(safe_log(c)))
                if v == 'sqrt':
                    return Node(float(safe_sqrt(c)))
                if v == 'abs':
                    return Node(float(abs(c)))
                if v == 'neg':
                    return Node(float(-c))
                if v == 'sq':
                    return Node(float(c * c))
                if v == 'cube':
                    return Node(float(c * c * c))
            except Exception:
                pass
    if v == '+':
        if _is_const(right, 0):
            return left
        if _is_const(left, 0):
            return right
        if left is not None and right is not None and (not _is_float(left)) and (not _is_float(right)) and (left.exact_hash() == right.exact_hash()):
            return Node('*', Node(2.0), left)
    if v == '-':
        if _is_const(right, 0):
            return left
        if _is_const(left, 0):
            return Node('neg', right)
        if left and right and (left.exact_hash() == right.exact_hash()):
            return Node(0.0)
    if v == '*':
        if _is_const(right, 1):
            return left
        if _is_const(left, 1):
            return right
        if _is_const(right, 0):
            return Node(0.0)
        if _is_const(left, 0):
            return Node(0.0)
        if _is_const(right, -1):
            return Node('neg', left)
        if _is_const(left, -1):
            return Node('neg', right)
        if _is_float(right) and abs(right.value) < 1e-06:
            return Node(0.0)
        if _is_float(left) and abs(left.value) < 1e-06:
            return Node(0.0)
    if v == '/':
        if _is_const(right, 1):
            return left
        if _is_const(left, 0):
            return Node(0.0)
        if left and right and (left.exact_hash() == right.exact_hash()):
            return Node(1.0)
        if left is not None and left.value == '*':
            lh = left.left.exact_hash() if left.left else None
            rh = left.right.exact_hash() if left.right else None
            dh = right.exact_hash() if right else None
            if lh and lh == dh:
                return left.right
            if rh and rh == dh:
                return left.left
    if v == 'pow':
        if _is_const(right, 0):
            return Node(1.0)
        if _is_const(right, 1):
            return left
        if _is_const(left, 0):
            return Node(0.0)
        if _is_const(left, 1):
            return Node(1.0)
    if v in BINARY_OPS and _is_float(left) and _is_float(right):
        a, b = (left.value, right.value)
        try:
            if v == '+':
                return Node(float(a + b))
            if v == '-':
                return Node(float(a - b))
            if v == '*':
                return Node(float(a * b))
            if v == '/':
                return Node(float(safe_div(a, b)))
            if v == 'pow':
                return Node(float(safe_pow(a, b)))
        except Exception:
            pass
    if v == 'neg' and left is not None and (left.value == 'neg'):
        return left.left
    return Node(v, left, right)


def test_simplify_matches_the_0_7_simplifier():
    """Same outputs, tree after tree, from the same empty cache: the cache
    contents then evolve identically, so a whole search simplifies alike."""
    import random as pyrandom
    rng = pyrandom.Random(5)
    specials = [0.0, -0.0, 1.0, -1.0, 2.0, 1e-7, float("inf"), float("nan")]
    ops_b = ["+", "-", "*", "/", "pow", "max2"]
    ops_u = ["sin", "cos", "tan", "tanh", "exp", "log", "sqrt", "abs", "neg",
             "sq", "cube", "step"]

    def tree(d):
        if d == 0 or rng.random() < 0.3:
            u = rng.random()
            if u < 0.35:
                return Node(rng.uniform(-3, 3))
            if u < 0.55:
                return Node(float(rng.choice(specials)))
            return Node("X[%d]" % rng.randrange(2))
        if rng.random() < 0.6:
            a = tree(d - 1)
            b = a.copy() if rng.random() < 0.15 else tree(d - 1)   # x+x, x-x...
            if rng.random() < 0.1:
                a = Node("*", b.copy(), tree(d - 2) if d > 1 else Node(2.0))
            return Node(rng.choice(ops_b), a, b)
        return Node(rng.choice(ops_u), tree(d - 1))

    def key(t):
        out, st = [], [t]
        while st:
            n = st.pop()
            if n is None:
                out.append("_")
                continue
            out.append(float(n.value).hex() if isinstance(n.value, float) else str(n.value))
            if n.left is not None or n.right is not None:
                st.append(n.right)
                st.append(n.left)
        return " ".join(out)

    trees = [tree(rng.randint(1, 6)) for _ in range(1500)]
    trees += [t.copy() for t in trees[:300]]          # repeats hit the cache
    saved = dict(core._SIMPLIFY_CACHE)
    try:
        core._SIMPLIFY_CACHE.clear()
        _REF_CACHE.clear()
        with np.errstate(all="ignore"):
            for t in trees:
                assert key(core.simplify(t)) == key(_ref_simplify(t)), key(t)
    finally:
        core._SIMPLIFY_CACHE.clear()
        core._SIMPLIFY_CACHE.update(saved)


# ------------------------------------------------- 0.9: the typed search
# Verbatim from gp_elite 0.8.0 (gp_elite/dimensions.py, gp_elite/dim_search.py),
# with the functions renamed _ref_*. The 0.9 builder keeps per set of units
# what 0.8.0 computed again at every call; it must build the same trees and
# leave the random generator in the same state.

import random as _random

from gp_elite import dim_search as DS
from gp_elite.core import Node
from gp_elite.dimensions import (_mul, _inv, _pow, _eq, _is_dimensionless,
                                 _DimError, DIMENSIONLESS, _fmt)

_TRANSCENDENTAL_DIM = {"exp", "log", "sin", "cos", "tan", "tanh", "sinh", "cosh"}
_TRANSCENDENTAL = ("exp", "log", "sin", "cos", "tanh")
_ok = DS._ok


def _ref_key(d):
    return tuple(sorted((k, round(float(v), 9))
                        for k, v in d.items() if abs(v) > 1e-9))


def _ref_infer(node, feat_dims):
    """Return the dimension dict of `node`, or raise _DimError on a violation.
    feat_dims maps 'X[i]' -> dimension dict."""
    # leaf
    if node.left is None and node.right is None:
        v = node.value
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            return dict(DIMENSIONLESS)          # a fitted constant is dimensionless*
        return dict(feat_dims.get(str(v), DIMENSIONLESS))

    op = node.value

    # unary
    if node.right is None:
        d = _ref_infer(node.left, feat_dims)
        if op in _TRANSCENDENTAL_DIM:
            if not _is_dimensionless(d):
                raise _DimError(f"{op}(...) needs a dimensionless argument, "
                                f"got {_fmt(d)}")
            return dict(DIMENSIONLESS)
        if op == "sqrt":
            return _pow(d, 0.5)
        if op == "sq":
            return _pow(d, 2)
        if op == "cube":
            return _pow(d, 3)
        if op in ("neg", "abs"):
            return d
        if op == "inv":
            return _inv(d)
        # unknown unary: pass through, but flag if it looks transcendental-ish
        return d

    # binary
    dl = _ref_infer(node.left, feat_dims)
    dr = _ref_infer(node.right, feat_dims)
    if op in ("+", "-"):
        if not _eq(dl, dr):
            raise _DimError(f"cannot add/subtract {_fmt(dl)} and {_fmt(dr)}")
        return dl
    if op == "*":
        return _mul(dl, dr)
    if op == "/":
        return _mul(dl, _inv(dr))
    if op == "pow":
        # exponent must be a dimensionless constant for the result to have
        # a well-defined dimension
        if not _is_dimensionless(dr):
            raise _DimError(f"exponent must be dimensionless, got {_fmt(dr)}")
        # only a constant exponent gives a clean power; approximate with the
        # right subtree's constant value if it is a leaf number
        rv = node.right.value
        if isinstance(rv, (int, float)) and not isinstance(rv, bool):
            return _pow(dl, float(rv))
        # [CORRECTIF] Exposant NON CONSTANT. `x ** z` n'a de dimension bien
        # definie que si la base est adimensionnee : m^z n'est pas une
        # dimension fixe quand z varie. L'ancienne version renvoyait `dl` dans
        # les deux branches, donc acceptait x^z comme des metres.
        if not _is_dimensionless(dl):
            raise _DimError(
                "pow with a non-constant exponent requires a dimensionless "
                "base, got %s" % _fmt(dl))
        return dict(DIMENSIONLESS)
    # unknown binary op: require dimensionless to be safe
    return _mul(dl, dr)



def _ref_reachable(target, feats, _cache):
    if _is_dimensionless(target):
        return True
    k = _ref_key(target)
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


# ── constructive generation ─────────────────────────────────────────────────

def _ref_build(target, depth, feats, rng, cache, budget, ops=None):
    """Return a tree of dimension exactly `target`, or None."""
    budget[0] -= 1
    if budget[0] <= 0 or not _ref_reachable(target, feats, cache):
        return None

    tk = _ref_key(target)
    terms = [name for name, d in feats if _ref_key(d) == tk]
    dimless = _is_dimensionless(target)

    if depth <= 0:
        if terms:
            return Node(rng.choice(terms))
        return Node(round(rng.uniform(-3, 3), 4)) if dimless else None

    if terms and rng.random() < 0.30:
        return Node(rng.choice(terms))
    if dimless and rng.random() < 0.12:
        return Node(round(rng.uniform(-3, 3), 4))

    prods = [("neg",), ("abs",), ("+",), ("-",), ("sqrt",), ("sq",), ("cube",)]
    if dimless:
        prods += [(f,) for f in _TRANSCENDENTAL]
    factors = [d for _, d in feats] + [dict(DIMENSIONLESS)]
    for A in factors:
        prods.append(("*", A))
        prods.append(("/", A))
    # cube n'etait pas produit historiquement : seulement si le pool le demande
    prods = [p for p in prods if _ok(p[0], ops) and
             (p[0] != "cube" or ops is not None)]
    rng.shuffle(prods)

    for p in prods:
        op = p[0]
        if op in ("neg", "abs"):
            c = _ref_build(target, depth - 1, feats, rng, cache, budget, ops)
            if c is not None:
                return Node(op, c)
        elif op in ("+", "-"):
            l = _ref_build(target, depth - 1, feats, rng, cache, budget, ops)
            if l is None:
                continue
            r = _ref_build(target, depth - 1, feats, rng, cache, budget, ops)
            if r is not None:
                return Node(op, l, r)
        elif op == "sqrt":
            c = _ref_build(_pow(target, 2), depth - 1, feats, rng, cache, budget, ops)
            if c is not None:
                return Node("sqrt", c)
        elif op == "sq":
            c = _ref_build(_pow(target, 0.5), depth - 1, feats, rng, cache, budget, ops)
            if c is not None:
                return Node("sq", c)
        elif op == "cube":
            c = _ref_build(_pow(target, 1.0 / 3.0), depth - 1, feats, rng, cache, budget, ops)
            if c is not None:
                return Node("cube", c)
        elif op in _TRANSCENDENTAL:
            c = _ref_build(dict(DIMENSIONLESS), depth - 1, feats, rng, cache, budget, ops)
            if c is not None:
                return Node(op, c)
        elif op == "*":
            A = p[1]
            l = _ref_build(A, depth - 1, feats, rng, cache, budget, ops)
            if l is None:
                continue
            r = _ref_build(_mul(target, _inv(A)), depth - 1, feats, rng, cache, budget, ops)
            if r is not None:
                return Node("*", l, r)
        elif op == "/":
            A = p[1]
            l = _ref_build(A, depth - 1, feats, rng, cache, budget, ops)
            if l is None:
                continue
            r = _ref_build(_mul(A, _inv(target)), depth - 1, feats, rng, cache, budget, ops)
            if r is not None:
                return Node("/", l, r)

    if terms:
        return Node(rng.choice(terms))
    return Node(round(rng.uniform(-3, 3), 4)) if dimless else None



def _ref_typed_mutate(tree, feat_dims, max_depth, rng=None, ops=None):
    fd = DS._norm_feat_dims(feat_dims)
    feats = DS._feat_list(fd)
    cache = {}
    nodes = DS._nodes(tree)
    rng.shuffle(nodes)
    for pick in nodes:
        try:
            d = _ref_infer(pick, fd)
        except _DimError:
            continue
        for _ in range(12):
            sub = _ref_build(d, rng.randint(1, max(2, max_depth)), feats, rng,
                             cache, [2000], ops)
            if sub is not None:
                return DS._graft(tree, pick, sub).copy()
    return tree


def _ref_typed_crossover(p1, p2, feat_dims, rng=None):
    fd = DS._norm_feat_dims(feat_dims)

    def annotated(t):
        out = []
        for n in DS._nodes(t):
            try:
                out.append((n, _ref_key(_ref_infer(n, fd))))
            except _DimError:
                pass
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
    return (DS._graft(p1, n1, n2.copy()).copy(),
            DS._graft(p2, n2, n1.copy()).copy())


def _tkey(t):
    out, st = [], [t]
    while st:
        n = st.pop()
        if n is None:
            out.append("_")
            continue
        out.append(float(n.value).hex() if isinstance(n.value, float) else str(n.value))
        if n.left is not None or n.right is not None:
            st.append(n.right)
            st.append(n.left)
    return " ".join(out)


# feature units: Feynman II.11.3 (ab_ood.py), I.12.2 with units (the D_units
# configuration), and a set with fractional and integer exponents mixed
_UNIT_SETS = [
    {0: {"A": 1, "s": 1}, 1: {"kg": 1, "m": 1, "s": -3, "A": -1}, 2: {"kg": 1},
     3: {"s": -1}, 4: {"s": -1}},
    {0: {"A": 1, "s": 1}, 1: {"A": 1, "s": 1}, 2: {"A": 2, "s": 4, "kg": -1, "m": -3},
     3: {"m": 1}},
    {0: {"m": 0.5}, 1: {"m": 1.0, "s": -2}, 2: {"s": 1}, 3: {}},
]
_POOLS = [None, frozenset({"+", "-", "*", "/", "neg", "sqrt", "sq", "cube"}),
          frozenset({"+", "-", "*", "/", "sin", "cos", "exp", "log", "neg", "abs"})]


def _targets(fd, rng, n):
    keys = sorted(fd)
    out = [{}]
    for _ in range(n):
        d = {}
        for k in keys:
            e = rng.choice((-2, -1, -1, 0, 0, 1, 1, 2, 0.5))
            for b, v in fd[k].items():
                d[b] = d.get(b, 0) + e * v
        out.append({b: v for b, v in d.items() if v != 0})
    return out


def test_typed_builder_and_mutation_draw_the_same():
    trees = 0
    for fd in _UNIT_SETS:
        feats = DS._feat_list(DS._norm_feat_dims(fd))
        for ops in _POOLS:
            DS._CTX.clear()
            for seed, target in enumerate(_targets(fd, _random.Random(1), 8)):
                r1, r2 = _random.Random(seed), _random.Random(seed)
                for depth in (1, 3, 5):
                    a = _ref_build(target, depth, feats, r1, {}, [4000], ops)
                    b = DS._build(target, depth, feats, r2, {}, [4000], ops)
                    assert (a is None) == (b is None)
                    if a is not None:
                        assert _tkey(a) == _tkey(b)
                        trees += 1
                        for _ in range(3):
                            a = _ref_typed_mutate(a, fd, 4, r1, ops)
                            b = DS.typed_mutate(b, fd, 4, r2, ops)
                            assert _tkey(a) == _tkey(b)
                    assert r1.getstate() == r2.getstate()
    assert trees > 60


def _any_tree(rng, d, n_feat):
    """Any tree, dimensionally sound or not, with every operator the
    inference rules of 0.8 know and one they do not, unary (foo) and binary
    (bar). [1.6-C6] The binary one was max2, which fell to the rule of an
    unknown operator until 1.5.1; it has its own rule since C6, so the
    unknown one is now named bar, drawn at the same place."""
    if d <= 0 or rng.random() < 0.25:
        return Node(rng.choice(["X[%d]" % i for i in range(n_feat)] + [1.5, 2.0, -0.25]))
    if rng.random() < 0.4:
        return Node(rng.choice(["neg", "abs", "sqrt", "sq", "cube", "inv", "exp",
                                "log", "sin", "cos", "tanh", "foo"]), _any_tree(rng, d - 1, n_feat))
    op = rng.choice(["+", "-", "*", "/", "pow", "bar"])
    return Node(op, _any_tree(rng, d - 1, n_feat), _any_tree(rng, d - 1, n_feat))


def test_infer_all_and_crossover_match_0_8():
    rng = _random.Random(3)
    for fd in _UNIT_SETS:
        n = len(fd)
        fdn = DS._norm_feat_dims(fd)
        for i in range(300):
            t = _any_tree(rng, rng.randint(0, 6), n)
            dims = DS._infer_all(t, fdn)
            for node in DS._nodes(t):
                try:
                    ref = _ref_infer(node, fdn)
                except _DimError:
                    ref = None
                got = dims[id(node)]
                assert (ref is None) == (got is None)
                if ref is not None:
                    assert ref == got
            u = _any_tree(rng, rng.randint(0, 6), n)
            r1, r2 = _random.Random(i), _random.Random(i)
            a = _ref_typed_crossover(t, u, fd, r1)
            b = DS.typed_crossover(t, u, fd, r2)
            assert [_tkey(x) for x in a] == [_tkey(x) for x in b]
            assert r1.getstate() == r2.getstate()
