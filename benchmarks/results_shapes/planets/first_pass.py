"""The first tests of the formula, by least squares, as the first rules of RULES.fr.md
say (A to H). With the values of Gaia they said that the mass of the star had no part
in the radius of a planet; one star that Gaia measures badly was the cause. check.py
holds the tests that replace them; these stay so that the mistake can be seen.

    python benchmarks/results_shapes/planets/first_pass.py [PART...]

    star    the power of the mass of the star: the archive, Gaia, and that one star
    rivals  another quantity of the star in place of its mass
    fakes   what shared errors and a search from the ground make up by themselves
    ahead   planets found since 2019 from those known before
    metals  the first test of the delay
"""
import sys

import numpy as np
from check import (AU, RJ, SUN, against, archive, both, draws, fit, join, law, limits, median, parts_of, pick, read,
                   rms, sestovic, well_measured)
from scipy.optimize import least_squares, minimize
from scipy.stats import norm


def held_out(d, names, power=0.8, repeats=5):
    """Error in log10 R of each planet predicted without its star: ten folds,
    five times."""
    p, (u, i) = np.zeros(len(d["R"])), np.unique(d["star"], return_inverse=True)
    for r in range(repeats):
        k = (np.random.default_rng(r).permutation(len(u)) % 10)[i]
        for j in range(10):
            p[k == j] += law(fit(pick(d, k != j), names, power=power), pick(d, k == j), names) / repeats
    return np.log10(np.maximum(p, 0.3)) - np.log10(d["R"])


def star(d):
    everything = pick(d, d["set"] == "fit")
    old, new = both(everything)

    def line(name, v):
        q, q0, n = fit(v, ("S",)), fit(v), len(v["R"])
        sse, sse0 = np.sum((law(q, v, ("S",)) - v["R"]) ** 2), np.sum((law(q0, v) - v["R"]) ** 2)
        e, e0 = held_out(v, ("S",)), held_out(v, ())
        print("  %-40s n=%d  %.2f [%.2f ; %.2f]  BIC %+.1f  new planets, with it %.4f without %.4f [%+.4f ; %+.4f]" % (
            name, n, q[3], *limits(draws(v, lambda x: fit(x, ("S",)), 1000)[:, 3]), n * np.log(sse0 / sse) - np.log(n),
            rms(e), rms(e0), *against(v, e, e0)), flush=True)

    def three(name, v):
        line(name + ", all", v)
        for w, label in (("space", "found from space"), ("ground", "found from the ground")):
            line("%s, %s" % (name, label), pick(v, v["seen_from"] == w))
    print("A. the power of the mass of the star; BIC in its favour; root mean square error of log10 R")
    whole = archive(everything)
    three("archive", whole)
    print("D. the temperature of the planets made again, from their star and their orbit")
    orbit = (whole["S"] * (whole["period"] / 365.25) ** 2) ** (1 / 3)
    line("archive, all", dict(whole, T=5.772 * whole["H"] * np.sqrt(whole["star_radius"] * AU / (2 * orbit))))
    print("H. on the planets whose values can be made again")
    three("archive", old)
    three("Gaia DR4", new)
    line("archive, but the star's mass from Gaia", dict(old, S=new["S"]))
    line("archive, but the radius from Gaia", dict(old, R=new["R"]))
    print("what had gone wrong")
    q = fit(new, ("S",))
    move = np.array([fit(pick(new, np.arange(len(new["R"])) != i), ("S",), q[:3], q[3])[3] for i in range(len(
        new["R"]))]) - q[3]
    for i in np.argsort(-np.abs(move))[:4]:
        print("  without %-14s alone the power moves by %+.2f; its star: radius %.2f in Gaia, %.2f in the archive; mass"
              " %.2f, %.2f" % (new["planet"][i], move[i], new["star_radius_gaia"][i], new["star_radius"][i],
                               new["star_mass_gaia"][i], new["star_mass"][i]))
    line("Gaia DR4, without OGLE-TR-56 b", pick(new, new["planet"] != "OGLE-TR-56 b"))
    three("Gaia DR4, good stars", both(pick(d, well_measured(d) & (d["set"] == "fit")))[1])


def rivals(d):
    v = archive(pick(d, d["set"] == "fit"))
    m, r, t = v["S"], v["star_radius"], v["H"]
    V = {"temperature": t, "luminosity": r ** 2 * t ** 4, "radius": r, "density": m / r ** 3, "gravity": m / r ** 2,
         "age": np.maximum(v["star_age"], .05), "period of the planet": v["period"]}
    for w in ("all", "space"):
        print("C. archive, %s; root mean square error of log10 R, new planets" % w)
        for k, x in V.items():
            e = pick(dict(v, V=x), np.isfinite(x) & (x > 0) & ((w == "all") | (v["seen_from"] == w)))
            none, S, one, two = (held_out(e, n, 0.05) for n in ((), ("S",), ("V",), ("V", "S")))
            print("  %-20s n=%d  neither %.4f  the mass %.4f  it %.4f  the two %.4f  it for the mass [%+.4f ; %+.4f]"
                  "  the mass added to it [%+.4f ; %+.4f]" % (k, len(e["V"]), rms(none), rms(S), rms(one), rms(
                      two), *against(e, one, S), *against(e, two, one)), flush=True)


def fakes(d):
    v, rng = archive(pick(d, d["set"] == "fit")), np.random.default_rng(0)
    p = read("publications.csv")
    u, i = np.unique(p["planet"], return_inverse=True)

    def off(x):
        ok = np.isfinite(x)
        return x - (np.bincount(i, np.where(ok, x, 0)) / np.maximum(np.bincount(i, ok), 1))[i]
    s, r, m = (off(np.log(p[k])) for k in ("star_mass", "radius", "mass"))
    print("B. %d publications of %d planets: the mass of the star changes by %.1f %%, the radius of the planet by its"
          " power %.2f" % (len(i), len(u), 100 * np.sqrt(np.sum(s ** 2) / (len(i) - len(u))), np.sum(s * r) / np.sum(
              s ** 2)))
    w = np.sqrt(np.bincount(i) / (np.bincount(i) - 1))[i]
    s, r, m = s * w, r * w, np.where(np.isfinite(m), m * w, 2 / 3 * s * w)
    mean = law(fit(v), v)
    own = np.sqrt(np.var(np.log(v["R"]) - np.log(mean)) - np.var(r))
    x = []
    for _ in range(400):
        k = rng.integers(0, len(s), len(mean))
        R = mean * np.exp(rng.normal(0, own, len(mean)) + r[k])
        e = dict(v, R=R, S=v["S"] * np.exp(s[k]), M=v["M"] * np.exp(m[k]))
        x.append(fit(pick(e, (R > 0.5) & (R < 2.6)), ("S",), (1.01, 0.8, 1.4), 0.1)[3])
    print("  a formula WITHOUT the mass of the star, and these errors: power %.2f [%.2f ; %.2f]" % (
        np.mean(x), *limits(x)))

    g = pick(v, v["seen_from"] == "ground")
    size = g["star_radius"] * SUN
    depth = (g["R"] / size) ** 2

    def unseen(q, e, floor):
        """- ln likelihood, given that shallower transits than floor are lost."""
        mean, scale = law(q[:4], e, ("S",)), np.exp(q[4])
        if not np.all(mean > 0.2):
            return 1e6
        out = -np.sum(norm.logpdf((np.log(e["R"]) - np.log(mean)) / scale) - q[4])
        if floor:
            seen = norm.sf((np.log(np.minimum(e["size"] * np.sqrt(floor), e["R"] * .9999)) - np.log(mean)) / scale)
            out += np.sum(np.log(np.maximum(seen, 1e-9)))
        return out
    print("A. found from the ground, the power by likelihood")
    for floor in (None, *np.percentile(depth, [1, 5])):
        e = pick(dict(g, size=size), depth >= (floor or 0))
        q = np.r_[fit(e, ("S",)), np.log(.1)]
        for _ in range(3):
            q = minimize(unseen, q, (e, floor), "Nelder-Mead", options=dict(maxiter=4000, maxfev=6000, xatol=1e-4,
                                                                           fatol=1e-4)).x
        print("  %-52s n=%d  %.2f" % ("no floor" if floor is None else "transits under %.2f %% are lost" % (
            100 * floor), len(e["R"]), q[3]))

    e, rng = pick(v, v["seen_from"] == "space"), np.random.default_rng(0)
    n, mean = len(e["R"]), law(fit(e), e)
    left, size = np.log(e["R"]) - np.log(mean), e["star_radius"] * SUN
    print("not planned: %d planets found from space, a formula WITHOUT the mass of the star, a search that loses"
          " shallow transits" % n)
    for half, width in ((None, 0), (0.6, 0.1), (0.9, 0.15), (1.2, 0.2)):
        out, kept = [], []
        for _ in range(200):
            k = rng.integers(0, n, 3 * n)
            R = mean[k] * np.exp(rng.choice(left, len(k)))
            depth = 100 * (R / size[k]) ** 2
            seen = 1. if half is None else 1 / (1 + np.exp((half - depth) / width))
            ok = np.ones(len(k), bool) if half is None else rng.random(len(k)) < seen
            out.append(fit(dict(pick(e, k[ok]), R=R[ok]), ("S",), (1.01, 0.8, 1.4), 0.1)[3])
            kept.append(ok.mean())
        print("  half of the planets lost at a depth of %s: power %.2f [%.2f ; %.2f], %.0f %% kept" % (
            "(none lost)" if half is None else "%.1f %%" % half, np.mean(out), *limits(out), 100 * np.mean(kept)))


def ahead(d):
    known, later, _ = (archive(x) for x in parts_of(d))
    print("E. archive: constants fitted on the %d planets known at the end of 2018, judged on the %d found since" % (
        len(known["R"]), len(later["R"])))
    F, y = 4 * 5.670374e-8 * (1000 * later["T"]) ** 4, np.log10(later["R"])
    for name, x in (("the formula", law(fit(known, ("S",)), later, ("S",))),
                    ("without the star", law(fit(known), later)),
                    ("a straight line in T", np.polyval(np.polyfit(known["T"], known["R"], 1), later["T"])),
                    ("Sestovic et al. 2018", sestovic(later["M"], F)),
                    ("Edmondson et al. 2023", 1.10 * (1000 * later["T"]) ** .35 / RJ)):
        e = np.log10(x) - y
        print("  %-22s median error %.1f %%  root mean square %.4f" % (name, median(e), rms(e)))


def metals(d):
    """One more constant to R = a + b M^(-1/3) exp(-c/T^3)."""
    def value(q, v, k):
        swelling = q[1] * v["M"] ** (-1 / 3) * np.exp(-np.exp(q[2]) * (10 ** (q[3] * v["feh"]) if k == "delay" else 1)
                                                      / v["T"] ** 3)
        if k == "size":
            swelling = swelling * 10 ** (q[3] * v["feh"])
        return (q[0] + swelling) * (10 ** (q[3] * v["feh"]) if k == "everywhere" else 1)

    def best(v, k):
        return least_squares(lambda q: value(q, v, k) - v["R"], (1., .9, 1.4, 0.), max_nfev=300)
    known, later, other = (archive(x) for x in parts_of(d))
    v, later = archive(pick(d, d["set"] == "fit")), join(later, other)
    c = {k: best(v, k).cost for k in ("everywhere", "size", "delay")}
    n = len(v["R"])
    print("G. %d planets of the archive: the delay ahead of the same decrease everywhere by %.1f (BIC), of a smaller"
          " swelling by %.1f (6 were asked)" % (n, *(n * np.log(c[k] / c["delay"]) for k in ("everywhere", "size"))))
    print("  %d planets kept apart, root mean square:" % len(later["R"]), {k: "%.4f" % rms(np.log10(
        value(best(known, k).x, later, k)) - np.log10(later["R"])) for k in c})


PARTS = dict(star=star, rivals=rivals, fakes=fakes, ahead=ahead, metals=metals)
if __name__ == "__main__":
    asked = sys.argv[1:] or list(PARTS)
    if set(asked) - set(PARTS):
        sys.exit(__doc__)
    table = read("planets.csv")
    for part in asked:
        print("\n== " + part, flush=True)
        PARTS[part](table)
