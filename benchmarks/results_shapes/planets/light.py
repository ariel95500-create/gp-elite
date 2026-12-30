"""Does the light of one colour swell the giant planets, rather than all the heat they
receive? The results are in README.md, the rules in RULES.fr.md (fourth sheet), what
this file prints in output.txt.

    python benchmarks/results_shapes/planets/light.py [PART...]

    shares     the share of each colour in the light of a star, from its magnitudes
    simulated  what the data can tell: planets simulated under each reading
    test       the light at 0.36 micron against the temperature of the star
    colours    from the ultraviolet to the infrared
    measured   the light measured star by star, that owes nothing to a temperature
    checks     other curves, planets found since 2019, age, metals
    middle     not planned: the age in both, stars from 4800 to 6600 K, the hottest
    engine     not planned: gp-elite, given the light colour by colour (trial branch)

Two readings of what check.py found, that at equal heat the planets of hotter stars
are more swollen. LIGHT: the swelling follows the light received in one colour, of
which a hot star gives a larger share; the temperature T of the planet is multiplied
by the share to the power 1/4, with no constant more. SIZE: the swelling follows all
the heat, and its size a power of the temperature of the star, one constant more.
E is the gain of LIGHT less that of SIZE, in 2 ln(likelihood).

light.csv holds the magnitudes: near ultraviolet of GALEX, U to I of Gaia, J to K of
2MASS; the absorption by dust and the bolometric correction are those of Gaia DR4.
"""
import sys

import numpy as np
from check import (CROSSED, L10, against, best, gain, limits, measure, median, model, pick, read, rms, simulate, spread,
                   views, well_measured)

COLOURS = dict(nuv=.23, u=.36, b=.44, v=.55, r=.65, i=.80, j=1.24, h=1.65, k=2.16)                  # in microns
DUST = dict(nuv=2.6, u=1.55, b=1.32, v=1., r=.82, i=.60)          # of the absorption in V (Fitzpatrick 1999)
ERROR = dict(zip(CROSSED, (.071, .030)))                          # scatter of the share at 0.36 micron


# ----------------------------------------------------------------- the light

def shares(v):
    """ln of the light in each colour over all the light, dust removed, measured star
    by star; to a constant by colour."""
    table = read("light.csv")
    where = {s: i for i, s in enumerate(table["star"])}
    m = pick(table, np.array([where[s] for s in v["star"]]))
    whole = m["g"] - m["a_g"] + m["bc"]
    return {c: -.4 * L10 * (m[c] - (m["a_" + c] if c in "jhk" else DUST[c] * m["a_v"]) - whole) for c in COLOURS}


def terms(v):
    """Of the smooth relation: temperature, metals and gravity of the star."""
    t, g = 5040 / (5772 * v["H"]) - .87, np.log10(v["S"] / v["Rs"] ** 2)
    return np.column_stack([np.ones(len(t)), t, t ** 2, t ** 3, v["F"], v["F"] ** 2, v["F"] * t, g, g * t])


def smooth(v, c, show=False):
    """The share of the colour c by a smooth relation, fitted on the magnitudes of the
    stars, each counted once. No planet's radius comes in."""
    y, A, first = shares(v)[c], terms(v), np.unique(v["star"], return_index=True)[1]
    k = first[np.isfinite(y[first]) & np.isfinite(A[first]).all(1)]
    w = np.ones(len(k))
    for _ in range(30):
        q = np.linalg.lstsq(A[k] * w[:, None], y[k] * w, rcond=None)[0]
        r = y[k] - A[k] @ q
        w = np.sqrt(1 / (1 + (r / (2 * spread(r))) ** 2))
    if show:
        def at(T, F):
            return float((terms(dict(H=np.array([T / 5772]), F=np.array([F]), S=np.ones(1), Rs=np.ones(1))) @ q)[0])
        print("  %.2f micron  %d stars, scatter %.3f; from a star of 5200 K to one of 6500 K x %.2f; from [Fe/H] 0.1 to"
              " 0.4 x %.2f" % (COLOURS[c], len(k), spread(r), np.exp(at(6500, .1) - at(5200, .1)), np.exp(
                  at(5800, .4) - at(5800, .1))))
    return A @ q


def coloured(v, c="u", measured=False):
    """v with Q, the logarithm of what the colour changes in the temperature."""
    y = shares(v)[c] if measured else smooth(v, c)
    ok = np.isfinite(y)
    return pick(dict(v, Q=(y - np.median(y[ok])) / 4), ok)


def lit(v):
    """The planets, their temperature being that of the light of one colour."""
    return dict(v, T=v["T"] * np.exp(v["Q"]))


def compare(v, starts=None, more=(), **k):
    """Gains of LIGHT and of SIZE over all the heat, more being free in the three.
    From starts, two fits: less, - 2 ln(likelihood)."""
    names = ("e", *more)
    if starts:
        light, size = starts
        return (-min(best(lit(v), names, start=q, **k)[0] for q in (light, dict(size, s=0.))),
                -min(best(v, (*names, "s"), start=q, **k)[0] for q in (size, dict(light, s=1.))))
    none, q = best(v, names, **k)
    size = best(v, (*names, "s"), **k)
    light = min(best(lit(v), names, **k)[0], best(lit(v), names, start=size[1], **k)[0])
    return none - light, none - min(size[0], best(v, (*names, "s"), start=q, **k)[0])


def samples(v):
    return (("all", v), ("from space", pick(v, ~v["ground"])))


# ------------------------------------------------------------------ the parts

def part_shares(d):
    for name in CROSSED:
        print(name)
        for c in COLOURS:
            smooth(views(d)[name], c, True)


def ranges(v, error, more=(), n=200):
    """E on planets simulated with LIGHT true, then with SIZE true; error is that on
    the share, the temperature of the star having 1.6 %."""
    size, light, out = gain(v, ("e", *more, "s"))[1], best(lit(v), ("e", *more))[1], []
    for reading in ("light", "size"):
        x = []
        for seed in range(n):
            rng = np.random.default_rng(seed)
            noise = rng.normal(0, 1, len(v["y"])) if error else 0.
            if reading == "light":
                y = simulate(light, lit(dict(v, Q=v["Q"] + noise * error / 4)), rng)["y"]
            else:
                y = simulate(size, dict(v, X=v["X"] + noise * .016), rng)["y"]
            a, b = compare(dict(v, y=y), (light, size), more)
            x.append(a - b)
        out.append(np.array(x))
    return out


def show_ranges(name, v, error, more=()):
    a, b = compare(v, more=more)
    light, size = ranges(v, error, more)
    print("  %-37s n=%d  E %+.1f  LIGHT true %.0f [%.1f ; %.1f] rank %.1f %%  SIZE true %.0f [%.1f ; %.1f] rank %.1f %%"
          % (name, len(v["y"]), a - b, *(x for y in (light, size) for x in (np.median(y), *limits(y), 100 * np.mean(
              y < a - b)))), flush=True)


def simulated(d):
    for error in (False, True):
        print("E measured, then simulated%s; the rank is the part of the simulations below" % (
            ", with the errors on the star (not planned)" if error else ""))
        for name in CROSSED:
            for where, v in samples(coloured(views(d)[name])):
                show_ranges("%s, %s" % (name, where), v, ERROR[name] if error else 0.)


def test(d):
    for name, v in views(d).items():
        for where, e in samples(coloured(v)):
            a, b = compare(e)
            print("  %-26s %-10s n=%d  LIGHT %.1f  SIZE %.1f  E %+.1f" % (name, where, len(e["y"]), a, b, a - b))
    print("both at once: w goes from 0, all the heat, to 1, the light at 0.36 micron; s is the power of the"
          " temperature of the star")
    for name, v in views(d).items():
        for where, e in samples(coloured(v)):
            measure("%s, %s" % (name, where), e, ("e", "w", "s"), 400)


def colours(d):
    for name in CROSSED:
        v = views(d)[name]
        for where, e in samples(v):
            none, k = best(e, ("e",))[0], np.isin(v["planet"], e["planet"])
            out = {c: none - best(lit(pick(coloured(v, c), k)), ("e",))[0] for c in COLOURS}
            print("  %-26s %-10s n=%d  SIZE %.1f  LIGHT at %s" % (name, where, len(e["y"]), gain(e, ("e", "s"))[
                0], ", ".join("%.2f %.1f" % (COLOURS[c], x) for c, x in out.items())), flush=True)


def measured(d):
    print("the magnitudes themselves; U to K on the stars that have them all, then with the near ultraviolet")
    for name in CROSSED:
        v = views(d)[name]
        m = shares(v)
        every = np.all([np.isfinite(m[c]) for c in COLOURS if c != "nuv"], 0)
        for k, names in ((every, list(COLOURS)[1:]), (every & np.isfinite(m["nuv"]), list(COLOURS))):
            e = pick(v, k)
            none = best(e, ("e",))[0]
            print("  %-26s n=%d  SIZE %.1f  LIGHT at %s" % (name, k.sum(), gain(e, ("e", "s"))[0], ", ".join(
                "%.2f %.1f" % (COLOURS[c], none - best(lit(dict(e, Q=(m[c][k] - np.median(m[c][k])) / 4)), ("e",))[0])
                for c in names)), flush=True)
    for name, v in views(d).items():
        for where, e in samples(coloured(v, measured=True)):
            a, b = compare(e)
            print("  %-26s %-10s n=%d  LIGHT %.1f  SIZE %.1f  E %+.1f" % (name, where, len(e["y"]), a, b, a - b))


def checks(d):
    print("other curves for the swelling")
    for name in CROSSED:
        v = coloured(views(d)[name])
        for curve in ("exp(-c/T^3)", "1-exp(-T^5/c)", "free"):
            a, b = compare(v, curve=curve)
            print("  %-26s %-14s LIGHT %.1f  SIZE %.1f  E %+.1f" % (name, curve, a, b, a - b), flush=True)
    print("fitted on the planets found by 2018, judged on those found since: root mean square error of log10 R, gain")
    for name in CROSSED:
        for direct in (False, True):
            v = coloured(views(d)[name], measured=direct)
            a, b, out = pick(v, v["year"] <= 2018), pick(v, v["year"] >= 2019), {}
            for what, f, more in (("all the heat", dict, ("e",)), ("SIZE", dict, ("e", "s")), (
                    "LIGHT", lit, ("e",))):
                q, e = gain(f(a), more)[1] if len(more) > 1 else best(f(a), more)[1], f(b)
                m, s = model(q, e, "logistic")[0], np.sqrt(np.exp(2 * q["scatter"]) + e["err"] ** 2)
                out[what] = (m - e["y"]) / L10, np.sum(-2.5 * np.log1p(((e["y"] - m) / s) ** 2 / 4) - np.log(s))
            text = "  ".join("%s %.4f (%.1f %%), %.1f" % (k, rms(e), median(e), 2 * (
                g - out["all the heat"][1])) for k, (e, g) in out.items())
            print("  %-26s %-8s n=%d then %d  %s  LIGHT against SIZE [%+.4f ; %+.4f]" % (
                name, "measured" if direct else "smooth", len(a["y"]), len(b["y"]), text, *against(
                    b, out["LIGHT"][0], out["SIZE"][0])), flush=True)
    print("with the age of the star: u is its power in the swelling, s that of the temperature")
    for name in CROSSED:
        v = aged(coloured(views(d)[name]))
        print(name)
        measure("all the heat, age, temperature", v, ("e", "u", "s"))
        measure("LIGHT, age", lit(v), ("e", "u"))
        measure("LIGHT, age, temperature", lit(v), ("e", "u", "s"))
    print("the metals: e, a decrease of every radius, and d, the delay")
    for name in CROSSED:
        v = coloured(views(d)[name])
        print(name)
        measure("all the heat", v, ("e", "d"), 400)
        measure("SIZE", v, ("e", "s", "d"), 400)
        measure("LIGHT", lit(v), ("e", "d"), 400)


def aged(v):
    """The stars whose age is given, Y being its logarithm."""
    ok = np.isfinite(v["age"])
    return pick(dict(v, Y=np.log(np.where(ok, np.maximum(v["age"], .05), 1) / 4)), ok)


def middle(d):
    print("the age of the star in both readings")
    for name in CROSSED:
        for where, v in samples(aged(coloured(views(d)[name]))):
            show_ranges("%s, %s" % (name, where), v, ERROR[name], ("u",))
    print("stars from 4800 to 6600 K")
    for name in CROSSED:
        for where, v in samples(coloured(views(d)[name])):
            show_ranges("%s, %s" % (name, where), pick(v, (5772 * v["H"] > 4800) & (5772 * v["H"] < 6600)), ERROR[name])
    print("a bend: s is the power of the temperature of the star below, s + u above")
    for name in CROSSED:
        v = views(d)[name]
        H = 5772 * v["H"]
        for bend in (6250, 6600):
            measure("%s, at %d K" % (name, bend), dict(v, Y=np.maximum(0, np.log(H / bend))), ("e", "s", "u"))
        q = best(v, ("e",))[1]
        left, hot, rng = v["y"] - model(q, v, "logistic")[0], (v["T"] > 1.3) & (v["T"] < 2.4), np.random.default_rng(0)
        print("  median excess of radius over a model without the star, planets of 1300 to 2400 K")
        for lo, hi in zip(*[(4000, 5200, 5600, 5900, 6200, 6600, 7200, 11000)[i:] for i in (0, 1)]):
            x = left[hot & (H >= lo) & (H < hi)]
            print("    stars from %d to %d K  n=%d  %+.1f %% [%+.1f ; %+.1f]" % (lo, hi, len(x), 100 * np.median(
                x), *limits([100 * np.median(rng.choice(x, len(x))) for _ in range(2000)])), flush=True)


def engine(d):
    import contextlib
    import io
    import warnings
    from gp_elite import symbolic_regression
    good = d["planet"][well_measured(d)]
    for more in ([], ["H"]):
        for name in CROSSED:
            v = views(d)[name]
            R, known = np.exp(v["y"]), np.isin(v["planet"], good)
            X = dict(M=v["M"], Z=10 ** v["F"], H=v["H"], T=v["T"])
            X.update({"T" + c: lit(coloured(v, c))["T"] for c in "ubvik"})
            names = ["M", "Z", "T", "Tu", "Tb", "Tv", "Ti", "Tk"] + more
            X = np.column_stack([X[k] for k in names])
            k, o = known & (v["set"] == "fit"), known & (v["set"] == "other")
            for seed in (0, 1, 2):
                with contextlib.redirect_stdout(io.StringIO()), warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    r = symbolic_regression(X[k], R[k], feature_names=names, seed=seed, time_limit=60, parallel=False,
                                            verbose=False, shape_seeds=True)
                    e = np.log10(np.maximum(r.predict(X[o]), .3)) - np.log10(R[o])
                print("  %-26s%s seed %d: R = %s   (%d planets less well measured: median error %.1f %%)" % (
                    name, " and H," if more else ",", seed, r.expression, o.sum(), median(e)), flush=True)


PARTS = dict(shares=part_shares, simulated=simulated, test=test, colours=colours, measured=measured, checks=checks,
             middle=middle, engine=engine)
if __name__ == "__main__":
    asked = sys.argv[1:] or [p for p in PARTS if p != "engine"]
    if set(asked) - set(PARTS):
        sys.exit(__doc__)
    planets = read("planets.csv")
    for part in asked:
        print("\n== " + part, flush=True)
        PARTS[part](planets)
