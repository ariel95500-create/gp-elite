#!/bin/sh
# Step 2 of "After M5" in ../../../PLAN.md: the whole suite after each correction of the round,
# run on the commit itself, exported alone (git archive), under Python 3.11.18
# (/venvt15_3.11.18, the tree first on the path, as C3 did). Appends to the record.
#   sh suite_at.sh <commit> >> suite_after_each_m5_correction.txt 2>&1
c=$1
R=/home/user/gp-elite
T=/tmp/suite_m5_$c; rm -rf $T && mkdir -p $T && (cd $R && git archive $c) | tar -x -C $T
echo "=== $c $(cd $R && git log -1 --format=%s $c)   (run from $(date -u +%H:%M:%S)Z)"
echo "    gp_elite imported from: $(cd $T && PYTHONPATH=$T /venvt15_3.11.18/bin/python -c 'import gp_elite; print(gp_elite.__file__)')"
(cd $T && PYTHONHASHSEED=0 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=$T /venvt15_3.11.18/bin/python -m pytest -q -p no:cacheprovider -rf tests/ 2>&1) \
  | grep -E '^FAILED|^[0-9]+ (passed|failed)' | sed 's/ - .*//; s/^/    /'
rm -rf $T
