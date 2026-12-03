#!/bin/bash
# M5, review 2: tests/test_corrections_1_5_1.py (as at 00f6209, unchanged
# since 2ce686a) on 1.5.0 from PyPI (/venv15p) and on the wheel of the
# candidate (/venv151r), each test with the line of its failure.
# The test file is copied out of the repository and run from there, so that
# the environment's gp_elite is the one imported.
set -u
REPO=/home/user/gp-elite
W=/tmp/m5r2/s02
rm -rf "$W"; mkdir -p "$W/t"
git -C $REPO show 00f6209:tests/test_corrections_1_5_1.py > "$W/t/test_corrections_1_5_1.py"
cd "$W"
export PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=0 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
for v in /venv15p /venv151r; do
  echo "== $v: $($v/bin/python -c 'import gp_elite; print(gp_elite.__version__, gp_elite.__file__)')"
  $v/bin/python -m pytest -p no:cacheprovider -q --tb=line -rfE "$W/t/test_corrections_1_5_1.py" 2>&1 \
    | grep -E "^(E |FAILED|ERROR|[0-9]+ (passed|failed)|/tmp)" | sed "s#$W/t/##"
  echo
done
