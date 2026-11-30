#!/bin/bash
# M5, review 2, correction 2: runs every probe of s04_c2_random_state.py in
# a fresh process, with 1.5.0 (/venv15p) and with the candidate (/venv151r2),
# from a folder outside the repository.
R=/home/user/gp-elite/benchmarks/results_1.5.1/release/m5/review2
mkdir -p /tmp/m5r2/s04 && cd /tmp/m5r2/s04
export PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=0 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
for p in audit_C restore caller_state_and_model interleaved unseeded unseeded warning_location introspection parallel; do
  for v in /venv15p /venv151r2; do
    $v/bin/python $R/s04_c2_random_state.py $p 2>&1
  done
  echo
done
