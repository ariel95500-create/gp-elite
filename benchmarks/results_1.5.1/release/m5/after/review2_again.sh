#!/bin/bash
# After M5: the scripts of review 2 that probe the behaviour of the corrections (s03 to s10, in
# ../review2/) run again, unchanged but for the engine: the wheel of the second candidate
# (/venv151r2) in place of the first (/venv151r), against 1.5.0 from PyPI (/venv15p) as the
# review ran them. Copies of the scripts, with that one substitution, and their outputs go to
# review2_again/; ../review2/ is left as the review wrote it. s01 (identities at 00f6209) and
# s02 (its tests and mutants) are not run again: tests and mutants are in this folder.
#   bash review2_again.sh
set -u
SRC=/home/user/gp-elite/benchmarks/results_1.5.1/release/m5/review2
R=/home/user/gp-elite/benchmarks/results_1.5.1/release/m5/after/review2_again
rm -rf $R && mkdir -p $R
for f in $SRC/s0[3-9]*.py $SRC/s10*.py $SRC/s04_c2_random_state.sh; do
  sed -e 's#/venv151r\b#/venv151r2#g; s#/venv151r/#/venv151r2/#g; s#151r\b#151r2#g' "$f" > $R/$(basename $f)
done
sed -n '/^(for v in 15p 151r; do echo/,$p' $SRC/run_all.sh \
  | sed -e 's#/venv151r\b#/venv151r2#g; s#\b151r\b#151r2#g; s#_151r\.json#_151r2.json#g' > $R/run_again_body.sh
mkdir -p /tmp/m5r2 && cd /tmp/m5r2
export PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=0 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export R
source $R/run_again_body.sh
echo "done $(date -u +%H:%M:%S)"
