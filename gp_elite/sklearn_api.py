"""[v0.3] scikit-learn compatible estimator.

Wraps symbolic_regression in the standard fit/predict API so GP_ELITE drops
into sklearn Pipelines, cross_val_score, GridSearchCV — and, importantly, into
SRBench, whose harness expects a scikit-learn regressor exposing the discovered
equation.

    from gp_elite import GPEliteRegressor
    est = GPEliteRegressor(operators="physical").fit(X, y)
    est.predict(X_new)
    est.sympy()          # the equation as a string

Design notes for sklearn conformance:
- __init__ only stores params, no logic and no validation (a hard sklearn rule).
- get_params/set_params come free from BaseEstimator because every __init__
  argument is stored on self under the same name.
- fitted attributes end with a trailing underscore (model_, n_features_in_).
"""
import numpy as np

try:
    from sklearn.base import BaseEstimator, RegressorMixin
    from sklearn.utils.validation import check_is_fitted
    try:
        from sklearn.utils.validation import validate_data
    except Exception:                   # older sklearn: no validate_data
        validate_data = None
    _HAS_SKLEARN = True
except Exception:                       # sklearn optional at import time
    BaseEstimator = object
    RegressorMixin = object
    validate_data = None
    _HAS_SKLEARN = False

from .api import symbolic_regression


class GPEliteRegressor(RegressorMixin, BaseEstimator):
    """Symbolic regression as a scikit-learn estimator.

    Parameters mirror symbolic_regression. After fit, the discovered model is
    in `model_` (an SRResult) and the equation string in `equation_`.
    """

    def __init__(self, operators="physical", normalize="auto",
                 generations=None, speed="fast", validation_split=0.20,
                 restarts=1, robust=False, parallel=None, random_state=0,
                 units=None, target_units=None, unknown_constant=False,
                 time_limit=None, shape_seeds=False):
        # store-only: no logic here (sklearn requirement)
        self.operators = operators
        self.normalize = normalize
        # None = choisi selon `speed` au moment du fit (voir _resolve_generations).
        self.generations = generations
        self.speed = speed
        self.validation_split = validation_split
        self.restarts = restarts
        self.robust = robust
        self.parallel = parallel
        self.random_state = random_state
        # [v0.4] Unités physiques (opt-in). None = comportement v0.3.
        self.units = units
        self.target_units = target_units
        # [v0.5] La constante multiplicative de tete peut porter une dimension,
        # deduite par homogeneite. Requiert units= et target_units=.
        self.unknown_constant = unknown_constant
        # [v0.7] Budget de temps total en secondes (None = illimite). A
        # l'echeance, la recherche s'arrete proprement et rend le meilleur
        # modele trouve au lieu d'etre tuee sans resultat.
        self.time_limit = time_limit
        # [essai] Formes a exposants reels placees avant la recherche (voir
        # symbolic_regression).
        self.shape_seeds = shape_seeds

    # sklearn tags. The API changed in 1.6: new versions call __sklearn_tags__,
    # older ones call _more_tags. Support both so SRBench works on any version.
    def _more_tags(self):
        return {"requires_y": True, "poor_score": True,
                "non_deterministic": False}

    def __sklearn_tags__(self):
        tags = super().__sklearn_tags__()
        # regressor that may score poorly on adversarial sklearn test sets
        try:
            tags.regressor_tags.poor_score = True
        except Exception:
            pass
        return tags

    _GENS_BY_SPEED = {"ultrafast": 30, "fast": 40, "normal": 60, "thorough": 200}

    def _resolve_generations(self):
        """generations=None -> valeur adaptee au preset `speed`.

        'thorough' vise la DECOUVERTE de lois : 200 generations contre 40 en
        mode rapide (et population 400 sur 4 iles). Un entier explicite
        l'emporte toujours.
        """
        if self.generations is not None:
            return int(self.generations)
        return self._GENS_BY_SPEED.get(self.speed, 40)

    def fit(self, X, y):
        if validate_data is not None:
            X, y = validate_data(self, X, y, y_numeric=True,
                                 ensure_min_samples=2, dtype="numeric")
        else:
            X = np.asarray(X, dtype=float); y = np.asarray(y, dtype=float)
            if X.ndim == 1:
                X = X.reshape(-1, 1)
            if X.shape[0] != y.shape[0]:
                raise ValueError("X and y have inconsistent lengths")
            if not np.all(np.isfinite(X)) or not np.all(np.isfinite(y)):
                raise ValueError("X and y must be finite")
            self.n_features_in_ = X.shape[1]
        if y.ndim != 1:
            y = y.ravel()

        names = [f"X{i}" for i in range(self.n_features_in_)]
        self.model_ = symbolic_regression(
            X, y, feature_names=names,
            operators=self.operators, normalize=self.normalize,
            generations=self._resolve_generations(), speed=self.speed,
            validation_split=self.validation_split, restarts=self.restarts,
            robust=self.robust, parallel=self.parallel,
            units=self.units, target_units=self.target_units,
            unknown_constant=self.unknown_constant,
            time_limit=self.time_limit, shape_seeds=self.shape_seeds,
            seed=self.random_state)
        self.equation_ = self.model_.expression
        self.is_fitted_ = True
        if self.unknown_constant:
            self._deduce_constant(X)
        return self

    # ── [v0.5] constante mystere ────────────────────────────────────────────
    def _deduce_constant(self, X=None):
        """Deduit dimension et valeur de la constante multiplicative de tete.

        L'arbre livre a la forme  b * f(x)  (mise a l'echelle par l'origine,
        v0.4.1). Sa dimension physique est celle de f ; pour que le tout ait
        la dimension cible, b doit porter  cible / dim(f).  On expose :
            constant_units_  dict de dimensions, ex. {"kg": 1, "s": -2}
            constant_value_  float, la valeur ajustee de b
        Les deux valent None si la deduction echoue.
        """
        from . import dim_search as DS
        from . import core as C
        self.constant_units_ = None
        self.constant_value_ = None
        node = getattr(self.model_, "node", None)
        if node is None:
            return
        fd, tgt = DS.normalize_units_arg(
            self.units, self.target_units, self.n_features_in_,
            [f"X{i}" for i in range(self.n_features_in_)])

        # b = constante en tete si l'arbre est bien  (const * reste)
        inner, b = node, None
        if (node.value == "*" and node.left is not None
                and isinstance(node.left.value, float)):
            b, inner = float(node.left.value), node.right
        dim_inner = DS.infer_dim(inner, fd)
        if dim_inner is None:
            return
        # cible / dim(f)
        d = dict(tgt)
        for k, v in dim_inner.items():
            d[k] = d.get(k, 0.0) - float(v)
        self.constant_units_ = {k: v for k, v in d.items() if abs(v) > 1e-9}

        if b is None:
            return
        # ── Repliage de la normalisation ────────────────────────────────────
        # L'arbre voit des colonnes normalisees X/s, donc b est exprime dans
        # cet espace. Pour rendre la constante PHYSIQUE il faut le facteur
        # rho = prod(s_i ^ -e_i), ou e_i est l'exposant de la colonne i dans
        # l'expression. On obtient ces exposants en refaisant une inference
        # dimensionnelle ou chaque colonne porte sa PROPRE pseudo-dimension :
        # le resultat est directement le vecteur des exposants.
        scaler = getattr(self.model_, "scaler", None)
        sc = getattr(scaler, "scale_", None)
        if sc is None:
            self.constant_value_ = float(b)
            return
        # [v0.7] Le repliage ci-dessous suppose une normalisation SANS
        # decalage (x_s = x / s). Avec min-max ou z-score (colonnes signees
        # sous normalize='auto'), chaque variable devient a*(x - x0) : la
        # formule brute n'est plus un monome et aucune constante brute unique
        # n'existe. On rend None plutot qu'un nombre faux (scale_ d'un
        # MinMaxScaler est un MULTIPLICATEUR, pas un diviseur).
        if type(scaler).__name__ not in ("_ShiftFreeScaler", "_IdentityScaler"):
            return
        pseudo = {i: {f"__s{i}": 1} for i in range(self.n_features_in_)}
        expo = DS.infer_dim(inner, pseudo)
        if expo is None:
            # Expression non monomiale en les colonnes (ex. m1 + m2) : aucune
            # constante brute unique n'existe. On laisse None plutot que de
            # rendre un nombre faux.
            return
        rho = 1.0
        for i in range(self.n_features_in_):
            e = float(expo.get(f"__s{i}", 0.0))
            if e:
                rho *= float(sc[i]) ** (-e)
        val = float(b) * rho
        # [0.10] Une constante peut se cacher a l'interieur de f (sqrt de
        # (k*x)^2, que la formule imprimee replie) : b * rho ne tient alors
        # pas compte de k, et la valeur rendue s'ecartait du coefficient de la
        # formule (vu sur la loi de Kepler en unites SI : 4.34e-10 annonce pour
        # 5.45e-10 * sqrt(X0 * sqrt(X0^2)^2)). Quand le modele est bien
        # c * prod x_i^e_i sur les donnees, c se lit sur ses predictions.
        if X is not None:
            try:
                Xa = np.asarray(X, dtype=float)
                mono = np.ones(Xa.shape[0])
                for i in range(self.n_features_in_):
                    e = float(expo.get(f"__s{i}", 0.0))
                    if e:
                        mono = mono * Xa[:, i] ** e
                with np.errstate(all="ignore"):
                    ratio = np.asarray(self.model_.predict(Xa), dtype=float) / mono
                if ratio.size and np.all(np.isfinite(ratio)):
                    c = float(np.median(ratio))
                    if c != 0.0 and np.max(np.abs(ratio / c - 1.0)) < 1e-6:
                        val = c
            except Exception:
                pass
        self.constant_value_ = val if C.math.isfinite(val) else None

    def constant_units_string(self):
        """Les unites deduites, en texte lisible (ex. '[kg / s^2]')."""
        from .dimensions import _fmt
        d = getattr(self, "constant_units_", None)
        return None if d is None else _fmt(d)

    def predict(self, X):
        if _HAS_SKLEARN:
            check_is_fitted(self, "model_")
        elif not getattr(self, "is_fitted_", False):
            raise RuntimeError("call fit before predict")
        if validate_data is not None:
            X = validate_data(self, X, reset=False, dtype="numeric")
        else:
            X = np.asarray(X, dtype=float)
            if X.ndim == 1:
                X = X.reshape(-1, 1)
            if X.shape[1] != self.n_features_in_:
                raise ValueError(
                    f"X has {X.shape[1]} features, expected "
                    f"{self.n_features_in_}")
        return self.model_.predict(X)

    # SRBench convention: expose the symbolic model
    def sympy(self, feature_names=None, raw=True):
        """Return the discovered equation as a **sympy-parsable** string,
        expressed in the RAW input variables.

        The string can be read back with ``sympy.sympify(...)`` and, evaluated
        on the raw features, reproduces ``predict`` exactly.

        The engine searches on internally rescaled inputs (each column goes
        through an affine map: ``x / max|x|`` by default, min-max or z-score
        on request), so the evolved tree lives in scaled space. Returning it
        with raw variable names would be WRONG: on
        ``y = 3x`` with ``x`` in [1, 5] it yields ``14.86 * X0`` instead of
        ``3 * X0``. Since 0.7 the formula is rewritten in the raw variables for
        EVERY normalisation, and checked against ``predict`` on the training
        data at fit time (``model_.formula_exact``).

        Parameters
        ----------
        feature_names : list of str, optional
            Names to use for the raw columns. Defaults to ``X0, X1, ...``.
        raw : bool, default True
            ``True`` -> expression in the raw variables (correct, recommended).
            ``False`` -> expression in the internally scaled variables, useful
            only for inspecting the search space.

        Protected operators are written as the engine computes them where it
        matters: ``sqrt(Abs(u))`` / ``log(Abs(u))`` unless ``u`` is positive
        on all training rows, ``sign(u)*Abs(u)**2`` for an even power of a
        base that changes sign. For the human-readable form, use
        :meth:`pretty`.
        """
        check_is_fitted(self, "model_") if _HAS_SKLEARN else None
        from .core import node_to_sympy
        node = getattr(self.model_, "node", None)
        if node is None:                     # fallback: legacy display string
            return self.equation_

        n = int(getattr(self, "n_features_in_", 0) or 0)
        names = list(feature_names) if feature_names else \
            ["X%d" % i for i in range(n)]
        if raw:
            return self.model_.sympy(names)
        return node_to_sympy(node, names or None)

    def pretty(self):
        """Return the equation in human-readable form (uses ² and ³).

        This is the display string; it is **not** guaranteed to be
        sympy-parsable. For a parsable form use :meth:`sympy`.
        """
        check_is_fitted(self, "model_") if _HAS_SKLEARN else None
        return self.equation_

    @property
    def pareto_(self):
        """The Pareto front of the fitted model (list of ParetoEntry)."""
        return getattr(self.model_, "pareto", None) if hasattr(self, "model_") else None
