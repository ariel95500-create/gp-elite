"""Review 1 of M5 (release 1.6.0): the times and dates the release README
gives, read from the dates of the raw records (each record's "date" is when
the fit was written, local time of the machine, which the logs show to be
UTC). Standard library only; nothing of gp_elite is imported.

    python3 -I timeline.py > timeline.txt      (from this folder)
"""
import json
import os
from collections import Counter
from datetime import datetime, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
REL = os.path.normpath(os.path.join(HERE, "..", ".."))


def load(path):
    return [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]


def dt(s):
    return datetime.fromisoformat(s)


def gaps(recs, label, min_gap=timedelta(minutes=10)):
    ds = sorted(dt(r["date"]) for r in recs)
    print("%s: %d records, first %s, last %s" % (label, len(ds), ds[0], ds[-1]))
    for a, b in zip(ds, ds[1:]):
        if b - a >= min_gap:
            n_before = sum(d <= a for d in ds)
            print("   gap of %s between %s and %s (%d records before it)" % (b - a, a, b, n_before))
    return ds


M2 = os.path.join(REL, "m2")
for v in ("1.5.1", "1.6.0"):
    print("== M2,", v)
    tp = gaps(load(os.path.join(M2, "tp_%s.jsonl" % v)), "TP")
    q = gaps(load(os.path.join(M2, "tpt10_%s.jsonl" % v)), "TPT10")
    c = gaps(load(os.path.join(M2, "campaignR_%s.jsonl" % v)), "benches of 1.4")
    var = gaps(load(os.path.join(M2, "var_%s.jsonl" % v)), "added variables")
    stop = datetime(2026, 12, 4, 13, 49)
    print("   benches of 1.4 written before 13:49 on 4 December: %d; last of them %s"
          % (sum(d < stop for d in c), max(d for d in c if d < stop)))
    print("   TP from %s to %s (%.1f min between the first and the last record)" % (
        tp[0], tp[-1], (tp[-1] - tp[0]).total_seconds() / 60))

a = load(os.path.join(M2, "campaignR_1.5.1.jsonl"))
b = load(os.path.join(M2, "campaignR_1.6.0.jsonl"))
stop = datetime(2026, 12, 4, 13, 49)
ka = {(r["kind"], r["problem"], r["split"], r["seed"]) for r in a if dt(r["date"]) < stop}
kb = {(r["kind"], r["problem"], r["split"], r["seed"]) for r in b if dt(r["date"]) < stop}
print("\nM2, the jobs of the benches of 1.4 written before the stop of 4 December: 1.5.1 %d, 1.6.0 %d, "
      "the same jobs %s" % (len(ka), len(kb), ka == kb))

print("\n== M3, the cell k20_10T")
t10 = load(os.path.join(REL, "m3", "var_k20_10T_1.6.0.jsonl"))
ds = gaps(t10, "k20_10T", timedelta(minutes=5))
print("   budget factor %s, time_limit %s, fits at the budget %d, longest fit %.1f s" % (
    sorted(Counter(r.get("budget_factor") for r in t10).items()),
    sorted(Counter(r.get("time_limit") for r in t10).items()),
    sum(bool(r.get("time_limit_reached")) for r in t10), max(r["time"] for r in t10)))
early = datetime(2026, 12, 5, 3, 54)
print("   records before 03:54: %d" % sum(d < early for d in ds))
