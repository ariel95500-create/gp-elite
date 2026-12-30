"""The formula gp-elite returned for the radius of giant planets, checked. README.md
gives the results, RULES.fr.md the rules written before each test, output.txt what
this file prints; first_pass.py holds the first tests, which one star had misled,
light.py the test of the colour of the light.

    python benchmarks/results_shapes/planets/check.py [PART...]

    star         the star: its mass, or its temperature?
    temperature  the checks of the temperature of the star
    light        the lead that light.py tests: a part only of the light, by a black body
    metals       do the metals of the star delay the swelling?
    relations    the formula and the published relations, on planets kept apart
    forms        1,900 formulas of the same length
    method       the method on simulated planets, where the answer is known
    engine       gp-elite, given the temperature of the star (with the trial branch)

All the parts but the last two when none is named, with numpy and scipy: some
twenty minutes. planets.csv holds the values as the catalogues give them; what is
derived from them is computed here. M and R are in units of Jupiter, T is the
equilibrium temperature of the planet in thousands of kelvins, Z is 10 to the power
[Fe/H], S the mass of the star in units of the Sun, H its temperature over 5772 K.
"""
import csv
import itertools
import os
import sys

import numpy as np
from scipy.optimize import least_squares, minimize
from scipy.special import expit
from scipy.stats import t as student_t

MJ, RJ, SUN, AU = 317.83, 11.209, 9.7311, 0.00465047     # Earths, Earths; the Sun in Jupiters, in au
TEXT = ("planet", "star", "set", "seen_from")
L10 = np.log(10.0)


# --------------------------------------------------------------------- data

def read(name):
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), name), encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    return {k: np.array([r[k] for r in rows]) if k in TEXT else
            np.array([float(r[k]) if r[k] else np.nan for r in rows]) for k in rows[0]}


def pick(d, rows):
    return {k: v[rows] for k, v in d.items()}


def join(a, b):
    return {k: np.concatenate([a[k], b[k]]) for k in a}


def archive(d):
    """The values of the NASA archive."""
    return dict(d, M=d["mass"] / MJ, T=d["t_eq"] / 1000, R=d["radius"] / RJ, Z=10 ** d["feh"], S=d["star_mass"],
                H=d["star_teff"] / 5772)


def gaia(d, ratio=None):
    """Radius, temperature and mass again, from the star of Gaia DR4 and the
    ratio of the radii that the transit gives."""
    k = d["ratio"] if ratio is None else ratio
    s, rs = d["star_mass_gaia"], d["star_radius_gaia"]
    orbit = (s * (d["period"] / 365.25) ** 2) ** (1 / 3)
    return dict(d, R=k * rs * SUN, T=d["star_teff_gaia"] * np.sqrt(rs * AU / (2 * orbit)) / 1000,
                M=d["mass"] / MJ * (s / d["star_mass"]) ** (2 / 3), Z=10 ** d["feh"], S=s,
                H=d["star_teff_gaia"] / 5772)


def both(d):
    """The planets whose values can be made again: (archive, Gaia)."""
    g = gaia(d)
    ok = np.isfinite(g["R"] * g["T"] * g["M"]) & (g["R"] > 0.6) & (g["R"] < 2.4)
    return pick(archive(d), ok), pick(g, ok)


def well_measured(d):
    """The stars on which Gaia and the archive agree to four times their usual
    scatter, on the radius, the mass and the temperature."""
    ok, giants = np.ones(len(d["set"]), bool), d["set"] != "saturn"
    for k in ("star_radius", "star_mass", "star_teff"):
        x = np.log(d[k + "_gaia"] / d[k])
        x = x - np.nanmedian(x[giants])
        ok &= np.abs(x) < 4 * 1.4826 * np.nanmedian(np.abs(x[giants]))
    return ok


def parts_of(d):
    """Planets known at the end of 2018, found since, less well measured."""
    f = d["set"] == "fit"
    return pick(d, f & (d["year"] <= 2018)), pick(d, f & (d["year"] >= 2019)), pick(d, d["set"] == "other")


# ----------------------------------------------------------------- statistics

def rms(e):
    return np.sqrt(np.mean(e ** 2))


def median(e):
    return 100 * np.median(np.abs(10 ** e - 1))


def spread(x):
    return 1.4826 * np.median(np.abs(x - np.median(x)))


def limits(x):
    return tuple(np.percentile(x, [2.5, 97.5]))


def draws(d, f, n):
    """f on n samples drawn star by star."""
    u, i = np.unique(d["star"], return_inverse=True)
    rows, rng = [np.where(i == j)[0] for j in range(len(u))], np.random.default_rng(0)
    return np.array([f(pick(d, np.concatenate([rows[j] for j in rng.integers(0, len(u), len(u))]))) for _ in range(n)])


def against(d, e, f):
    """Limits of the difference of two root mean squares, star by star."""
    u, i = np.unique(d["star"], return_inverse=True)
    k = np.random.default_rng(1).integers(0, len(u), (4000, len(u)))
    a, b, n = (np.bincount(i, w)[k].sum(1) for w in (e ** 2, f ** 2, np.ones(len(e))))
    return limits(np.sqrt(a / n) - np.sqrt(b / n))


# ---------------------------------------------- the formula, by least squares

def law(q, d, names=()):
    """R = a + b M^(-1/3) exp(-c sqrt(Z) / T^3) times a power of each of names;
    q = a, b, ln c, the powers."""
    x = q[1] * d["M"] ** (-1 / 3) * np.exp(-np.exp(q[2]) * np.sqrt(d["Z"]) / d["T"] ** 3)
    for k, power in zip(names, q[3:]):
        x = x * d[k] ** power
    return q[0] + x


def fit(d, names=(), start=(1.01, 0.6, 1.18), power=0.8):
    return least_squares(lambda q: law(q, d, names) - d["R"], [*start, *[power] * len(names)], max_nfev=300).x


# ----------------------------- the model that resists a star badly measured
#
# ln R = e ln10 F + k X + ln(a M^q0 + b M^-p exp(s X + u Y) g(T exp(w Q) / 10^(d F))), F = [Fe/H]
#
# g rises from 0 to 1 with the temperature: the swelling. X and Y are logarithms of
# quantities of the star; Q serves in light.py only. The residuals follow Student's law with 4 degrees of
# freedom, their scale being the error of measurement and a scatter of the planets.
# A planet found from the ground had to be seen: with the probability
# 1 / (1 + exp(-(depth - half) / width)), its likelihood is divided by the mean of it.

SHAPE = ["a", "q0", "b", "p", "t0", "n", "scatter", "half", "width"]
START = dict(a=1.05, q0=0., b=.55, p=.35, t0=np.log(1.6), n=6., e=0., d=0., s=0., u=0., k=0., w=0.,
             scatter=np.log(.07), half=.6, width=np.log(.2))
STEP = dict(a=.05, q0=.05, b=.1, p=.1, t0=.1, n=2., e=.03, d=.05, s=.4, u=.4, k=.1, w=.3, scatter=.15, half=.15,
            width=.4)
LOW = dict(a=.6, q0=-.5, b=.02, p=-.5, t0=np.log(.8), n=1., e=-1, d=-1.5, s=-6, u=-6, k=-2, w=-4,
           scatter=np.log(.02), half=.05, width=np.log(.02))
HIGH = dict(a=1.5, q0=.5, b=3., p=1.5, t0=np.log(3.5), n=25., e=1, d=1.5, s=8, u=6, k=2, w=8,
            scatter=np.log(.4), half=2.5, width=np.log(1.5))
GIANTS = START, LOW, HIGH
SATURNS = (dict(START, a=1.2, q0=.33, b=1., p=-1., t0=np.log(1.2), n=8., scatter=np.log(.13), half=.4),
           dict(LOW, a=.3, p=-2), dict(HIGH, q0=1.5, p=2.))
KNOTS = np.array([.9, 1.15, 1.4, 1.7, 2., 2.4, 3.2])             # of the free curve: heights of the swelling
FREE = ["h%d" % i for i in range(1, 7)]
for _box, _v in (*zip(GIANTS, (None, 0., 3.)), *zip(SATURNS, (None, 0., 3.)), (STEP, .1)):
    _box.update(zip(FREE, (.1, .25, .4, .55, .65, .7) if _v is None else [_v] * 6))
_edges = np.r_[np.arange(39) / 39 * .97, 1 - .03 * 10. ** (-np.arange(0, 6.1, .5)), 1.]     # finer in the far tail
QUANTILES, WEIGHTS = student_t.ppf((_edges[1:] + _edges[:-1]) / 2, 4), np.diff(_edges)


def model(q, v, curve):
    """(ln R, its derivatives)."""
    colour = v.get("Q", 0.)
    m, t = np.log(v["M"]), np.log(v["T"]) - q["d"] * L10 * v["F"] + q["w"] * colour
    size = np.exp(-q["p"] * m + q["s"] * v["X"] + q["u"] * v["Y"])
    out, x = {}, t - q["t0"]
    if curve == "free":
        bumps = np.array([np.interp(np.exp(t), KNOTS, np.eye(7)[i]) for i in range(1, 7)])
        swelling = size * (np.array([q[h] for h in FREE]) @ bumps)
    else:
        if curve == "logistic":
            g = expit(q["n"] * x)
            rise, out["n"] = q["n"] * (1 - g), x * (1 - g)
        elif curve == "exp(-c/T^3)":
            z = np.log(2) * np.exp(-3 * x)
            g, rise = np.exp(-z), 3 * z
        else:                                                                   # 1-exp(-T^5/c)
            z = np.log(2) * np.exp(5 * x)
            g = -np.expm1(-z)
            rise = 5 * z * np.exp(-z) / np.maximum(g, 1e-300)
        swelling = q["b"] * size * g
    core = q["a"] * np.exp(q["q0"] * m)
    whole = np.maximum(core + swelling, 1e-3)
    f = swelling / whole
    if curve == "free":
        out = {h: size * bumps[i] / whole for i, h in enumerate(FREE)}
    else:
        out = {k: f * x for k, x in out.items()}
        out.update(b=f / q["b"], t0=-f * rise, d=-f * rise * L10 * v["F"], w=f * rise * colour)
    out.update(a=core / q["a"] / whole, q0=core * m / whole, p=-f * m, s=f * v["X"], u=f * v["Y"], e=L10 * v["F"],
               k=v["X"])
    return q["e"] * L10 * v["F"] + q["k"] * v["X"] + np.log(whole), out


def cost(q, v, loss, curve):
    """(- ln likelihood, its derivatives)."""
    m, slopes = model(q, v, curve)
    own = np.exp(2 * q["scatter"])
    s = np.sqrt(own + v["err"] ** 2)
    z = (v["y"] - m) / s
    out, h = 2.5 * np.log1p(z ** 2 / 4) + np.log(s), 5 * z / (4 + z ** 2)
    by_m, by_s, grad = -h / s, (1 - h * z) / s, {}
    k = v["ground"]
    if loss and k.any():
        w, c = np.exp(q["width"]), 100 / v["size"][k] ** 2                      # depth of a transit in %: c R^2
        x = (c * np.exp(2 * v["y"][k]) - q["half"]) / w
        depth = c[:, None] * np.exp(2 * (m[k][:, None] + s[k][:, None] * QUANTILES))
        u = (depth - q["half"]) / w
        p = expit(u)
        mean = np.maximum(p @ WEIGHTS, 1e-300)
        r = p * (1 - p) * WEIGHTS / mean[:, None]
        out[k] += np.logaddexp(0, -x) + np.log(mean)
        by_m[k] += np.sum(r * 2 * depth / w, 1)
        by_s[k] += np.sum(r * 2 * depth * QUANTILES / w, 1)
        grad = dict(half=np.sum(expit(-x)) / w - np.sum(r) / w, width=np.sum(expit(-x) * x) - np.sum(r * u))
    grad.update({name: np.sum(by_m * x) for name, x in slopes.items()})
    grad["scatter"] = np.sum(by_s * own / s)
    return out.sum(), grad


def best(v, more=(), loss=True, start=None, curve="logistic", box=GIANTS):
    """(- 2 ln likelihood, parameters), those of more being free. From start alone
    where there is one, else from three curves."""
    first, low, high = box
    names = [k for k in SHAPE if (loss and v["ground"].any()) or k not in ("half", "width")]
    names = [k for k in names if (k != "n" or curve == "logistic") and (k not in ("b", "t0") or curve != "free")]
    names += list(more) + (FREE if curve == "free" else [])
    base = dict(start or first, **{k: 0. for k in "edsukw" if k not in names})
    step, found = np.array([STEP[k] for k in names]), None

    def f(x):
        c, g = cost(dict(base, **dict(zip(names, x * step))), v, loss, curve)
        return c, np.array([g[k] for k in names]) * step
    for change in ({},) if start else ({}, dict(t0=np.log(1.4), n=4.), dict(t0=np.log(1.8), n=9.)):
        at = dict(base, **change)
        r = minimize(f, np.array([at[k] for k in names]) / step, jac=True, method="L-BFGS-B", bounds=[
            (low[k] / STEP[k], high[k] / STEP[k]) for k in names], options=dict(maxiter=400, ftol=1e-10, gtol=1e-6))
        if found is None or r.fun < found[0]:
            found = r.fun, dict(base, **dict(zip(names, r.x * step)))
    return 2 * found[0], found[1]


def gain(v, more, **k):
    """What the last of more brings to 2 ln likelihood, and the parameters."""
    c0, q0 = best(v, more[:-1], **k)
    c, q = min(best(v, more, **k), best(v, more, start=q0, **k), key=lambda r: r[0])
    return c0 - c, q


def measure(name, v, more, n=300, **k):
    g, q = gain(v, more, **k)
    B = draws(v, lambda x: [best(x, more, start=q, **k)[1][j] for j in more], n)
    print("  %-38s n=%d  %s  gain %.1f" % (name, len(v["y"]), "  ".join("%s %.3f [%.3f ; %.3f]" % (
        j, q[j], *limits(B[:, i])) for i, j in enumerate(more)), g), flush=True)
    return q, B


def simulate(q, v, rng, curve="logistic"):
    """Other radii for the same planets, drawn from the model, seen from the
    ground or drawn again."""
    m, y, left = model(q, v, curve)[0], np.zeros(len(v["y"])), np.arange(len(v["y"]))
    for _ in range(400):
        x = m[left] + np.exp(q["scatter"]) * rng.standard_t(4, len(left)) + rng.normal(0, v["err"][left])
        p = expit((100 * (np.exp(x) / v["size"][left]) ** 2 - q["half"]) / np.exp(q["width"]))
        seen = ~v["ground"][left] | (rng.random(len(left)) < p)
        y[left[seen]] = x[seen]
        left = left[~seen]
    y[left] = m[left]
    return dict(v, y=y)


# ---------------------------------------------------------------- the samples

def metallicity(d, scale=None):
    """[Fe/H] of each star on the scale of the homogeneous part of SWEET-Cat:
    that value where there is one, else the mean of the archive and of Gaia, by
    their noise; then its expected value given the noise. Only stars are looked
    at. Returns (F, noise, scale), the scale of the giants serving for the Saturns."""
    hot = (np.where(np.isfinite(d["star_teff_gaia"]), d["star_teff_gaia"], d["star_teff"]) - 5800) / 500
    known = d["feh_sweet"]
    group = np.digitize(np.where(np.isfinite(d["vmag"]), d["vmag"], 13), [11.1, 12.1, 13.1], right=True)

    def shifted(x, o):
        return x - o[0] - o[1] * np.clip(hot, -2, 2)

    def offset(x):
        k = np.isfinite(known) & np.isfinite(x) & (np.abs(x - known) < .6)
        A, y = np.column_stack([np.ones(k.sum()), hot[k]]), (x - known)[k]
        w = 1 / (1 + ((y - np.median(y)) / .1) ** 2)
        o = np.linalg.lstsq(A * w[:, None], y * w, rcond=None)[0]
        return o, spread((shifted(x, o) - known)[k])
    if scale is None:
        (oa, sa), (og, _) = offset(d["feh"]), offset(d["feh_gaia"])
        gap = shifted(d["feh_gaia"], og) - shifted(d["feh"], oa)
        scale = oa, sa, og, [spread(gap[(group == g) & np.isfinite(gap)]) for g in range(4)]
    oa, sa, og, wide = scale
    ya, yg = shifted(d["feh"], oa), shifted(d["feh_gaia"], og)
    sg = np.sqrt(np.maximum(np.array(wide)[group] ** 2 - sa ** 2, .12 ** 2))
    use = np.isfinite(yg) & (np.abs(yg - ya) < .6)
    wa, wg = 1 / sa ** 2, np.where(use, 1 / sg ** 2, 0.)
    F = np.where(np.isfinite(known), known, (ya * wa + np.where(use, yg, 0.) * wg) / (wa + wg))
    noise = np.where(np.isfinite(known), .04, np.sqrt(1 / (wa + wg)))
    true = max(np.var(F, ddof=1) - np.mean(noise ** 2), .01)
    return np.mean(F) + (F - np.mean(F)) * true / (true + noise ** 2), noise, scale


def views(d, saturns=False):
    """The same planets four times: radius and star from Gaia or from the archive,
    crossed or not. The ratio of the radii is deduced from the archive where its
    radius and that of the star come from one paper."""
    scale = metallicity(pick(d, d["set"] != "saturn"))[2]
    d = pick(d, (d["set"] == "saturn") == saturns)
    F, noise, _ = metallicity(d, scale if saturns else None)
    ratio = np.where(np.isfinite(d["ratio"]), d["ratio"], np.where(
        d["same_source"] == 1, d["radius"] / (d["star_radius"] * SUN * RJ), np.nan))
    d = dict(d, F=F, noise=noise, err=np.clip(d["radius_err"], .01, .25), ground=d["seen_from"] != "space")
    g, a = gaia(d, ratio), archive(d)
    ok = np.isfinite(g["R"] * g["T"] * g["M"]) & (g["R"] > (.3 if saturns else .6)) & (g["R"] < 2.4)
    out = {}
    for name, r, s in (("radius Gaia, star archive", g, a), ("radius archive, star Gaia", a, g), ("all Gaia", g, g),
                       ("all archive", a, a)):
        size = (d["star_radius_gaia"] if r is g else d["star_radius"]) * SUN
        end = "_gaia" if s is g else ""
        out[name] = pick(dict(r, y=np.log(r["R"]), size=size, S=s["S"], H=s["H"], age=d["star_age" + end],
                              X=np.log(s["H"]), Y=np.zeros(len(size)), Rs=d["star_radius" + end]), ok)
    return out


CROSSED = "radius Gaia, star archive", "radius archive, star Gaia"


# ------------------------------------------------------------------- the parts

def star(d):
    print("power of the mass (S), of the temperature (H) of the star in the swelling; gain in 2 ln(likelihood)")
    for name, v in views(d).items():
        print(name)
        for where, e in (("all", v), ("found from space", pick(v, ~v["ground"]))):
            for k in "SH":
                measure("%s, %s" % (k, where), dict(e, X=np.log(e[k])), ("e", "s"), 500)


def slope(v, by):
    """Of ln R along by, at equal temperature, mass and metals, and its draws."""
    s, m = np.sqrt(.065 ** 2 + v["err"] ** 2), len(v["y"])
    A, rng = np.column_stack([np.ones(m), by, np.log(v["M"]), np.log(v["T"]), v["F"]]), np.random.default_rng(0)

    def loss(z):
        return np.vstack([5 * np.log1p(z / 4), 5 / (4 + z), -5 / (4 + z) ** 2])

    def one(j):
        return least_squares(lambda x: (v["y"][j] - A[j] @ x) / s[j], np.linalg.lstsq(A[j], v["y"][j], rcond=None)[0],
                             loss=loss).x[1]
    return one(np.arange(m)), np.array([one(rng.integers(0, m, m)) for _ in range(1000)])


def temperature(d):
    V, more, good = views(d), ("e", "s"), d["planet"][well_measured(d)]

    def radius(q, H):
        e = dict(M=np.ones(1), T=np.array([1.75]), F=np.zeros(1), X=np.log([H / 5772]), Y=np.zeros(1))
        return np.exp(model(q, e, "logistic")[0][0])
    print("s: power of the temperature of the star in the swelling; u: of another quantity; k: on the whole radius")
    for name in CROSSED:
        v = V[name]
        print(name)
        measure("reference", v, more, 500)
        measure("found from space", pick(v, ~v["ground"]), more, 500)
        for curve in ("exp(-c/T^3)", "1-exp(-T^5/c)", "free"):
            measure("swelling: " + curve, v, more, curve=curve)
        measure("star's radii wrong with temperature", v, ("e", "k", "s"))
        for what, x in (("orbital period", v["period"] / 3.5), ("mass of the star", v["S"]), (
                "age, not planned", np.maximum(v["age"], .05) / 4), ("radius of the star, not planned", v["Rs"])):
            k = np.isfinite(x)
            measure("with the " + what, pick(dict(v, Y=np.log(np.where(k, x, 1))), k), ("e", "u", "s"))
        measure("found by 2018", pick(v, v["year"] <= 2018), more)
        measure("found since 2019", pick(v, v["year"] >= 2019), more)
        measure("stars well measured, not planned", pick(v, np.isin(v["planet"], good)), more)
        q = gain(v, more)[1]
        B = draws(v, lambda x: [radius(p, H) for p in [best(x, more, start=q)[1]] for H in (5200, 6500)], 200)
        print("  one Jupiter mass at 1750 K: R %.2f [%.2f ; %.2f] around a star of 5200 K, %.2f [%.2f ; %.2f] around"
              " one of 6500 K" % (radius(q, 5200), *limits(B[:, 0]), radius(q, 6500), *limits(B[:, 1])))
        k, H = (v["T"] > 1.6) & (v["T"] < 1.9) & (v["M"] > .6) & (v["M"] < 1.8), 5772 * v["H"]
        print("  the planets of 0.6 to 1.8 Jupiter masses between 1600 and 1900 K, median R: %s" % ", ".join(
            "%.2f around the %d stars %s" % (np.median(v["R"][k & j]), np.sum(k & j), w) for w, j in (
                ("under 5700 K", H < 5700), ("over 6300 K", H > 6300))))
        print("  slope of ln R along ln H, at equal temperature, mass and metals (not planned)")
        for lo, hi in ((0, 1), (1, 1.3), (1.3, 1.6), (1.6, 2), (2, 9)):
            e = pick(v, (v["T"] >= lo) & (v["T"] < hi))
            x, B = slope(e, e["X"])
            print("    %.1f to %.1f thousand kelvins  n=%d  %+.2f [%+.2f ; %+.2f]" % (
                lo, hi, len(e["y"]), x, *limits(B)))
        a, b = pick(v, v["year"] <= 2018), pick(v, v["year"] >= 2019)
        print("  fitted on the %d found by 2018, judged on the %d found since" % (len(a["y"]), len(b["y"])))
        errors, base = {}, None
        for what, k, names in (("nothing of the star", "H", ("e",)), ("its mass", "S", more), (
                "its temperature", "H", more)):
            q = best(dict(a, X=np.log(a[k])), names)[1]
            m = model(q, dict(b, X=np.log(b[k])), "logistic")[0]
            s = np.sqrt(np.exp(2 * q["scatter"]) + b["err"] ** 2)
            fair = np.sum(-2.5 * np.log1p(((b["y"] - m) / s) ** 2 / 4) - np.log(s))
            base, errors[what] = fair if base is None else base, (m - b["y"]) / L10
            print("    %-20s root mean square %.4f  median error %.1f %%  gain %.1f" % (
                what, rms(errors[what]), median(errors[what]), 2 * (fair - base)))
        print("    its temperature against nothing [%+.4f ; %+.4f]" % against(b, errors["its temperature"], errors[
            "nothing of the star"]))
    print("planets of 0.1 to 0.36 Jupiter masses")
    for name, v in list(views(d, True).items())[:2]:
        q, rng, x = best(v, ("e",), box=SATURNS)[1], np.random.default_rng(0), []
        for _ in range(100):
            e = simulate(dict(q, s=1.8, b=q["b"] / np.exp(1.8 * np.mean(v["X"]))), v, rng)
            x.append(best(e, ("e", "s"), start=q, box=SATURNS)[1]["s"])
        print("  %s: by simulation, 1.8 would come out at %.1f +- %.1f" % (name, np.median(x), spread(np.array(x))))
        measure("measured", v, more, box=SATURNS)


def light(d):
    """Not planned: the heat received in the light under a wavelength only, from a
    star that shines as a black body, in place of all the heat."""
    def share(nm, T):
        x, n = 1.438777e7 / (nm * T), np.arange(1, 40)[:, None]
        return np.sum(np.exp(-n * x) * (x ** 3 / n + 3 * x ** 2 / n ** 2 + 6 * x / n ** 3 + 6 / n ** 4), 0)
    for name, v in views(d).items():
        for where, v in (("all", v), ("found from space", pick(v, ~v["ground"]))):
            none, out = best(v, ("e",))[0], []
            for nm in (300, 350, 400, 500, 700, 1000, 2000):
                part = share(nm, 5772 * v["H"]) / share(nm, np.array([5772.]))
                out.append("%d nm %.1f" % (nm, none - best(dict(v, T=v["T"] * part ** .25), ("e",))[0]))
            print("  %-25s %-16s a power of the temperature %.1f; the light under %s" % (name, where, gain(
                v, ("e", "s"))[0], ", ".join(out)), flush=True)


def metals(d):
    V, O = views(d), views(d, True)
    v, rng = V["all Gaia"], np.random.default_rng(0)
    print("e: the same change of every radius; d: delay of the swelling, both in dex by dex of [Fe/H]")
    q = best(v, loss=False)[1]
    everywhere, delay, mixed = dict(e=-.05, d=0.), dict(e=0., d=.09), dict(e=-.033, d=.05)

    def simulated(v, q, truth, n, times=1, box=GIANTS):
        x = []
        for _ in range(n):
            w = pick(v, rng.integers(0, len(v["y"]), times * len(v["y"]))) if times > 1 else v
            doubt = np.sqrt(.03 * w["noise"] ** 2 / (.03 + w["noise"] ** 2))
            true = dict(w, F=w["F"] + doubt * rng.normal(0, 1, len(doubt)), ground=np.zeros(len(doubt), bool))
            e = simulate(dict(q, **truth), true, rng)
            x.append(best(dict(e, F=w["F"]), ("e", "d"), False, q, box=box)[1]["d"])
        return np.array(x)
    print("%d planets, values of Gaia; what they can tell, by simulation" % len(v["y"]))
    for name, truth in (("the same decrease everywhere", everywhere), ("a delay alone, 0.09", delay)):
        x = simulated(v, q, truth, 300)
        print("  %-30s d comes out at %.3f +- %.3f, seen in %.0f %% of the draws" % (
            name, np.median(x), spread(x), 100 * np.mean(x > 1.96 * spread(x))), flush=True)
    print("gain in 2 ln(likelihood) over a model without the metals")
    none = best(v, loss=False)[0]
    w = dict(v, Y=L10 * v["F"])
    for name, more in (("the same decrease everywhere", "e"), ("a delay", "d"), ("a smaller swelling", "u"), (
            "everywhere and a delay", "ed"), ("everywhere and a smaller swelling", "eu")):
        c, r = best(w, tuple(more), False)
        print("  %-34s %5.1f  %s" % (name, none - c, "  ".join("%s %.3f" % (k, r[k]) for k in more)))
    print("the test, both free, and its checks")
    k, main = dict(loss=False), ("e", "d")
    r, B = measure("the test", v, main, 1000, **k)
    for curve in ("exp(-c/T^3)", "1-exp(-T^5/c)"):
        measure("swelling: " + curve, v, main, curve=curve, **k)
    measure("metals of SWEET-Cat only", pick(v, np.isfinite(v["feh_sweet"])), main, **k)
    a = archive(pick(d, d["set"] != "saturn"))
    a = dict(a, F=a["feh"], err=np.clip(a["radius_err"], .01, .25), y=np.log(a["R"]), X=0 * a["R"], Y=0 * a["R"],
             ground=a["R"] < 0)
    measure("values of the archive only", pick(a, (a["R"] > .6) & (a["R"] < 2.4)), main, **k)
    for name, j in (("found from space", ~v["ground"]), ("found from the ground", v["seen_from"] == "ground"),
                    ("below 2200 K", v["T"] < 2.2), ("below 4 Jupiter masses", v["M"] < 4)):
        measure(name, pick(v, j), main, **k)
    measure("with the mass of the star", dict(v, X=np.log(v["S"])), ("e", "s", "d"), **k)
    print("the repeat, on planets of 0.1 to 0.36 Jupiter masses")
    o = O["all Gaia"]
    x = simulated(o, best(o, loss=False, box=SATURNS)[1], delay, 100, box=SATURNS)
    print("  by simulation, a delay of 0.09 would come out at %.2f +- %.2f" % (np.median(x), spread(x)))
    ro, Bo = measure("Saturns", o, main, box=SATURNS, **k)
    w = 1 / np.array([np.var(B[:, 1]), np.var(Bo[:, 1])])
    c, h = np.sum(w * [r["d"], ro["d"]]) / w.sum(), 1.96 / np.sqrt(w.sum())
    print("  the two together: d %.3f [%.3f ; %.3f]" % (c, c - h, c + h))
    print("with the temperature of the star in the swelling, and the loss of the ground (not planned)")
    for name in (*CROSSED, "all Gaia"):
        measure(name, V[name], ("e", "s", "d"), 600)
    print("slope of ln R along [Fe/H], at equal temperature and mass, below and above 1000 K (not planned)")
    for name, e in (("radius Gaia", v), ("radius archive", V["all archive"]), ("Saturns, radius Gaia", o)):
        cold = e["T"] < 1
        (c, bc), (h, bh) = (slope(dict(pick(e, j), F=np.zeros(j.sum())), e["F"][j]) for j in (cold, ~cold))
        print("  %-22s cold n=%d %+.2f [%+.2f ; %+.2f]  hot n=%d %+.2f [%+.2f ; %+.2f]  gap [%+.2f ; %+.2f]" % (
            name, cold.sum(), c, *limits(bc), (~cold).sum(), h, *limits(bh), *limits(bh - bc)), flush=True)
    print("how many planets of this quality it would take, by simulation")
    for times in (1, 2, 4, 6):
        for name, truth in (("a delay of 0.05 and a decrease", mixed), ("a delay alone, 0.09", delay)):
            x = simulated(v, q, truth, 200, times)
            print("  %5d planets, %-31s +- %.3f, seen in %.0f %% of the draws" % (
                times * len(v["y"]), name, spread(x), 100 * np.mean(x > 1.96 * spread(x))), flush=True)


def sestovic(M, F):
    """Sestovic, Demory & Queloz 2018 (A&A 616, A76); F in W/m2."""
    k = np.digitize(M, [0.37, 0.98, 2.5])
    rise, floor, start = np.array([[-.33, .70, .52, .22], [.95, .98, 1.06, .99], [6.1, 5.52, 5.82, 5.2]])[:, k]
    return floor + rise * np.maximum(0, np.log10(F) - start)


def relations(d):
    known, later, other = (both(x)[1] for x in parts_of(pick(d, well_measured(d))))
    everything, b = both(pick(d, well_measured(d) & (d["set"] == "fit")))[1], join(later, other)
    print("values of Gaia, without the stars badly measured; constants a, b, c, then the power of H")
    for name, a in (("all the well measured planets", everything), ("those known at the end of 2018", known)):
        for names in ((), ("H",)):
            q, B = fit(a, names), draws(a, lambda x: fit(x, names), 500)
            q[2], B[:, 2] = np.exp(q[2]), np.exp(B[:, 2])
            print("  %-31s n=%d  " % (name, len(a["R"])) + "  ".join("%.2f [%.2f ; %.2f]" % (
                x, *limits(y)) for x, y in zip(q, B.T)))

    def heat(v):
        return 4 * 5.670374e-8 * (1000 * v["T"]) ** 4                                                   # in W/m2

    def terms(v):
        m, f = np.log10(v["M"]), np.log10(heat(v) / 1e6)                       # 1e6 W/m2 = 1e9 erg/s/cm2
        return np.column_stack([np.ones(len(m)), m, f, m * f, v["feh"], np.log10(v["H"])])
    F, y, inside = heat(b), np.log10(b["R"]), pick(known, (heat(known) > 2e5) & (known["M"] > .5))
    refit = [np.linalg.lstsq(terms(inside)[:, :n], np.log10(inside["R"]), rcond=None)[0] for n in (5, 6)]
    p = {"the formula": np.log10(law(fit(known), b)),
         "the same with the star's temperature": np.log10(law(fit(known, ("H",)), b, ("H",))),
         "Thorngren et al. 2021, eq. 4": terms(b)[:, :5] @ [.092, -.047, .1445, -.0779, -.0621],
         "Thorngren, constants fitted likewise": terms(b)[:, :5] @ refit[0],
         "Thorngren, with the star's temperature": terms(b) @ refit[1],
         "Sestovic et al. 2018": np.log10(sestovic(b["M"], F)),
         "Edmondson et al. 2023": np.log10(1.10 * (1000 * b["T"]) ** .35 / RJ),
         "a straight line in T": np.log10(np.polyval(np.polyfit(known["T"], known["R"], 1), b["T"]))}
    for where, k in (("all", F > 0), ("where Thorngren et al. applies", (F > 2e5) & (b["M"] > 0.5))):
        print("%d planets kept apart, %s; constants of those known at the end of 2018" % (k.sum(), where))
        e = {r: (x - y)[k] for r, x in p.items()}
        for r, x in e.items():
            if not (r.startswith("Thorngren") and where == "all"):
                print("  %-38s median error %.1f %%  root mean square %.4f  against it, the formula [%+.4f ; %+.4f],"
                      " with the star's temperature [%+.4f ; %+.4f]" % (r, median(x), rms(x), *against(
                          pick(b, k), e["the formula"], x), *against(pick(b, k), e[
                              "the same with the star's temperature"], x)))
        if where != "all":
            print("  Thorngren with the star's temperature, against the same without [%+.4f ; %+.4f]" % against(
                pick(b, k), e["Thorngren, with the star's temperature"], e["Thorngren, constants fitted likewise"]))


def forms(d):
    G = {}
    for n in (1, 2, 3, 4, 5):
        G["exp(-c/T^%d)" % n] = lambda T, c, w, n=n: np.exp(-c * w / T ** n)
        G["tanh(T^%d/c)" % n] = lambda T, c, w, n=n: np.tanh(T ** n / (c * w))
        G["1-exp(-T^%d/c)" % n] = lambda T, c, w, n=n: 1 - np.exp(-T ** n / (c * w))
    for n in (3, 4, 6, 8):
        G["1/(1+c/T^%d)" % n] = lambda T, c, w, n=n: 1 / (1 + c * w / T ** n)
    P = {"0": 0, "1/4": .25, "1/3": 1 / 3, "1/2": .5}
    Z = {"no metals": (0, 0), "c Z^1/2": (.5, 0), "c Z": (1, 0), "b Z^-1/4": (0, -.25), "b Z^-1/2": (0, -.5)}
    X = {"no star": (0, 0), "S^1/2": (.5, 0), "S": (1, 0), "H": (0, 1), "H^2": (0, 2)}

    def value(q, e, g, p, z, x):
        return q[0] + q[1] * e["M"] ** -p * e["S"] ** x[0] * e["H"] ** x[1] * e["Z"] ** z[1] * G[g](
            e["T"], np.exp(q[2]), e["Z"] ** z[0])

    def closest(e, *k):
        tries = [least_squares(lambda q: value(q, e, *k) - e["R"], [1., .7, c], max_nfev=200) for c in (-1., 1., 3.)]
        return min(tries, key=lambda r: r.cost)
    d = pick(d, well_measured(d))
    known, later, other = (both(x)[1] for x in parts_of(d))
    v, later, out = both(pick(d, d["set"] == "fit"))[1], join(later, other), []
    n = len(v["R"])
    for g, p, z, x in itertools.product(G, P, Z, X):
        k = (g, P[p], Z[z], X[x])
        e = np.log10(np.maximum(value(closest(known, *k).x, later, *k), .3)) - np.log10(later["R"])
        out.append((n * np.log(2 * closest(v, *k).cost / n), rms(e), g, p, z, x))
    out.sort()
    gap = [float(o[0] - out[0][0]) for o in out]
    print("%d formulas of three constants on %d planets; %d within 6 of the best (BIC)" % (len(out), n, sum(
        g < 6 for g in gap)))
    for g, o in list(zip(gap, out))[:12]:
        print("  %4.1f  %-14s M^-%-4s %-9s %-7s  planets kept apart %.4f" % (g, *o[2:], o[1]))
    names = [o[2:] for o in out]
    for x in X:
        r = names.index(("exp(-c/T^3)", "1/3", "c Z^1/2", x))
        print("  the formula, %-7s number %d, %.1f behind, planets kept apart %.4f" % (x, r + 1, gap[r], out[r][1]))
    for k, name, choices in ((3, "power of the mass", P), (4, "place of the metals", Z), (5, "star", X)):
        print("  best gap by %s:" % name, {x: round(min(g for g, o in zip(gap, out) if o[k] == x), 1) for x in choices})


def method(d):
    """Planets simulated with a known power of the mass of the star, and lost as
    they are from the ground: does the method return it?"""
    v = views(d)["all Gaia"]
    v = dict(v, X=np.log(v["S"]))
    q = best(v, ("e",))[1]
    n, more = len(v["y"]), ("e", "s")
    for half, width in ((.9, .15), (.46, .14)):
        for truth in (0., .5):
            out, inside = [], []
            for seed in range(200):
                rng = np.random.default_rng(seed)
                w = pick(v, rng.integers(0, n, n))
                w = dict(w, star=np.arange(n))
                b = q["b"] / np.exp(truth * np.mean(v["X"]))
                e = simulate(dict(q, s=truth, b=b, half=half, width=np.log(width)), w, rng)
                r = best(e, more, start=q)[1]
                out.append((r["s"], best(e, more, False, q)[1]["s"]))
                if seed < 60:
                    lo, hi = limits(draws(e, lambda x: best(x, more, start=r)[1]["s"], 100))
                    inside.append(lo <= truth <= hi)
            out = np.array(out)
            print("  true power %.1f, half lost at a depth of %.2f %%: %.2f +- %.2f with the loss in the model, %.2f"
                  " without; the interval holds the truth %d times of %d" % (truth, half, np.median(out[:, 0]), spread(
                      out[:, 0]), np.median(out[:, 1]), sum(inside), len(inside)), flush=True)


def engine(d):
    import contextlib
    import io
    import warnings
    from gp_elite import symbolic_regression
    new = both(pick(d, well_measured(d)))[1]
    for name, v in (("archive", archive(pick(d, d["set"] != "saturn"))), ("Gaia DR4", new)):
        k, o = v["set"] == "fit", v["set"] == "other"
        for names, seed in itertools.product(("MTZS", "MTZH", "MTZSH"), (0, 1, 2)):
            X = np.column_stack([v[c] for c in names])
            with contextlib.redirect_stdout(io.StringIO()), warnings.catch_warnings():
                warnings.simplefilter("ignore")
                r = symbolic_regression(X[k], v["R"][k], feature_names=list(names), seed=seed, time_limit=60,
                                        parallel=False, verbose=False, shape_seeds=True)
                e = np.log10(np.maximum(r.predict(X[o]), .3)) - np.log10(v["R"][o])
            print("  %-8s given %-5s seed %d: R = %s   (%d planets less well measured: median error %.1f %%)" % (
                name, names, seed, r.expression, o.sum(), median(e)), flush=True)


PARTS = dict(star=star, temperature=temperature, light=light, metals=metals, relations=relations, forms=forms,
             method=method, engine=engine)
if __name__ == "__main__":
    asked = sys.argv[1:] or [p for p in PARTS if p not in ("method", "engine")]
    if set(asked) - set(PARTS):
        sys.exit(__doc__)
    table = read("planets.csv")
    for part in asked:
        print("\n== " + part, flush=True)
        PARTS[part](table)
