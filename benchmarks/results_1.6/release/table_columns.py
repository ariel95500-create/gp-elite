"""The columns of every table of the benches of 1.4 that M2 of
../PLAN_RELEASE_1.6.md runs (phase1_bench.py), and how many of them keep one
sign. V1 acts only on a table with more than six columns of one sign (the
binomial finder) or more than eight columns (the elementary finder); the
plan expects the models of 1.5.1 wherever a table has at most six columns.
It reads the data of each job, never a record of a fit.

    python table_columns.py <benchmarks folder> > table_columns.jsonl
"""
import json
import sys

import numpy as np

sys.path.insert(0, sys.argv[1])
import phase1_bench as P  # noqa: E402

KINDS = ("feyn,real,realraw,tf,ts,tr,trraw,feyn_n1,feyn_n10,ufeyn,ufeyn_n1,"
         "ufeyn_n10,utf,tf_n1,tf_n10,utf_n1,utf_n10").split(",")


def main():
    seen = {}
    n_jobs = 0
    for j in P.all_jobs(with_units=True, with_testn=True):
        if j["kind"] not in KINDS:
            continue
        t = (j["kind"], j["problem"], j["split"])
        if t not in seen:
            Xtr = np.asarray(P._data(j)[0], dtype=float)
            n = int(Xtr.shape[1])
            s = int(sum(bool(np.all(Xtr[:, c] > 0) or np.all(Xtr[:, c] < 0)) for c in range(n)))
            seen[t] = (n, s)
        n, s = seen[t]
        n_jobs += 1
        print(json.dumps(dict(kind=j["kind"], problem=j["problem"], split=j["split"],
                              seed=j["seed"], n_columns=n, n_one_sign=s,
                              at_most_six=n <= 6, v1_can_act=s > 6 or n > 8)))
    sys.stderr.write("%d jobs, %d tables\n" % (n_jobs, len(seen)))


if __name__ == "__main__":
    main()
