#!/bin/sh
# The tests of the corrections C6, C8 and C10 (tests/test_corrections_1_6.py
# at the commit given), run before any correction against 1.5.1 from PyPI
# (/venv151p): the file copied alone into an empty folder, so that the
# installed 1.5.1 is the engine imported. Each test of a correction must
# fail, each test named "unchanged" pass.
#   sh new_tests_on_1.5.1.sh <commit> > new_tests_on_1.5.1.txt 2>&1
c=$1
R=/home/user/gp-elite
T=/tmp/newtests16_$c; rm -rf $T && mkdir -p $T && (cd $R && git show $c:tests/test_corrections_1_6.py) > $T/test_corrections_1_6.py
echo "=== tests/test_corrections_1_6.py of $c against 1.5.1 from PyPI, $(date -u +%Y-%m-%dT%H:%MZ)"
echo "    gp_elite imported from: $(cd $T && /venv151p/bin/python -I -c 'import gp_elite; print(gp_elite.__version__, gp_elite.__file__)')"
(cd $T && PYTHONHASHSEED=0 PYTHONDONTWRITEBYTECODE=1 /venv151p/bin/python -I -m pytest -q -p no:cacheprovider -rA test_corrections_1_6.py 2>&1) \
  | grep -E '^(PASSED|FAILED)|^[0-9]+ (passed|failed)' | sed 's/ - .*//; s/^/    /'
rm -rf $T
