"""M5, review 2, correction 4: what parse_unit_string gives for a corpus of
unit texts, with one engine. s06_units_compare.py compares two runs.

The corpus: every string of 1 to 5 tokens over the alphabet below, written
without spaces (so that 'k' 'g' or '1' '0' also make 'kg' and '10'), and
the hand-written texts of HAND. Also the units= argument of a fit
(normalize_units_arg) and the unit values the console's option 6 shows.

    python s06_units_eval.py OUT.json
"""
import itertools
import json
import sys

ALPHABET = ["m", "s", "kg", "N", "1", "2", "10", "0.5", "-1", "*", "/", "^", "(", ")"]
HAND = ["m*2", "10*m", "()", "(m/s)^2", "kg*(m/s)^2", "kg*m^2/s^2", "m/s", "1/s", "1", "2", "1.0", "1.0/s",
        "0", "-1", "s^-1", "s^(-1)", "(1/s)^2", "1^2", "m/1", "1*m", "(1)", "((m/s))^2", "(m/s)^2^2",
        "m^2^3", "m/(s)^2", "(kg*m)^-1", "(m/)", "m*()", "kg*()", "10^3*m", "1e3*m", "m^0.5", "(m^2)^0.5",
        "N*m", "J/(kg*K)", "W/(m^2*K)", "m^3/(kg*s^2)", " m / s ", "kg m", "m**2", "m^-2", "(m)", "(s)^-1",
        "rad", "sr", "rad/s", "1/(s*m)", "1/1", "-", "none", "dimensionless", "", "metre", "meter^2",
        "01/s", "2/2", "m*2/2", "(2)", "(m*2)", "m^(2)", "1/s^2", "Hz^2", "(Hz)^2", "ohm*A", "(V/A)^2"]


def corpus():
    texts = set(HAND)
    for n in range(1, 6):
        for toks in itertools.product(ALPHABET, repeat=n):
            texts.add("".join(toks))
    return sorted(texts)


def main(out):
    import gp_elite
    from gp_elite.dim_search import parse_unit_string, normalize_units_arg
    res = {"engine": gp_elite.__version__, "parse": {}, "units_arg": {}}
    for t in corpus():
        try:
            res["parse"][t] = {k: float(v) for k, v in sorted(parse_unit_string(t).items())}
        except Exception as e:
            res["parse"][t] = "%s: %s" % (type(e).__name__, e)
    # the units= argument of a fit, with values that are numbers or texts
    for label, units, target in [("[1, 'm'], 'm'", [1, "m"], "m"), ("[1.0, 'm'], 'm'", [1.0, "m"], "m"),
                                 ("[0, 'm'], 'm'", [0, "m"], "m"), ("['1', 'm/s'], '(m/s)^2'", ["1", "m/s"], "(m/s)^2"),
                                 ("{'X0': 'kg', 'X1': 'm/s'}, 'kg*m/s'", {"X0": "kg", "X1": "m/s"}, "kg*m/s"),
                                 ("['kg', '10*m'], 'kg*m'", ["kg", "10*m"], "kg*m"),
                                 ("[None, 'm'], 'm'", [None, "m"], "m"),
                                 ("[{'m': 1}, 's'], 1", [{"m": 1}, "s"], 1)]:
        try:
            fd, td = normalize_units_arg(units, target, 2, ["X0", "X1"])
            res["units_arg"][label] = "%s | target %s" % ({k: {a: float(b) for a, b in v.items()} for k, v in fd.items()},
                                                           {a: float(b) for a, b in td.items()})
        except Exception as e:
            res["units_arg"][label] = "%s: %s" % (type(e).__name__, e)
    json.dump(res, open(out, "w"), indent=0, sort_keys=True)
    print("engine %s: %d texts" % (gp_elite.__version__, len(res["parse"])))


if __name__ == "__main__":
    main(sys.argv[1])
