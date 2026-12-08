#!/bin/sh
# The tests of V1 (tests/test_v1_columns.py at the commit given), run before
# the change against 1.5.1 from PyPI (/venv151p), the file copied alone into
# an empty folder. The tests of V1 must fail, those named "unchanged" pass.
#   sh new_tests_on_1.5.1.sh <commit> > new_tests_on_1.5.1.txt 2>&1
c=$1
R=/home/user/gp-elite
T=/tmp/v1tests_$c; rm -rf $T && mkdir -p $T && (cd $R && git show $c:tests/test_v1_columns.py) > $T/test_v1_columns.py
echo "=== tests/test_v1_columns.py of $c against 1.5.1 from PyPI, $(date -u +%Y-%m-%dT%H:%MZ)"
echo "    gp_elite imported from: $(cd $T && /venv151p/bin/python -I -c 'import gp_elite; print(gp_elite.__version__, gp_elite.__file__)')"
(cd $T && PYTHONHASHSEED=0 PYTHONDONTWRITEBYTECODE=1 /venv151p/bin/python -I -m pytest -q -p no:cacheprovider -rA --tb=line test_v1_columns.py 2>&1) \
  | grep -E '^(PASSED|FAILED)|^E |^[0-9]+ (passed|failed)' | sed "s#$T/##; s/ - .*//; s/^/    /"
rm -rf $T
