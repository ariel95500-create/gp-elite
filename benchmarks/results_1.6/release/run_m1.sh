#!/bin/sh
# M1 of ../PLAN_RELEASE_1.6.md, identity where 1.6 does not act: A1 of 1.5
# in full (../../results_1.5/split/run_a1.sh: the 13 reference
# configurations, F41, U41 and F41N1 under the defaults, the TP diagnostic
# and the example of the console) on the wheel installed alone in /venv16r,
# against the run of 1.5.1 (../../results_1.5.1/release/candidate2/a1_runs/
# a1_151r2); all must be identical, or the release stops. Then the tests of
# 1.6 against the installed wheel.
#   sh run_m1.sh <commit>
C=$1
R=/home/user/gp-elite/benchmarks/results_1.6/release
SPLIT=/home/user/gp-elite/benchmarks/results_1.5/split
REF=/home/user/gp-elite/benchmarks/results_1.5.1/release/candidate2/a1_runs/a1_151r2
OUT=/home/user/a1_16r
echo "--- M1 of the release candidate $C starts $(date -u +%Y-%m-%dT%H:%M:%SZ), $(lscpu | grep 'Model name' | sed 's/  */ /g'), $(nproc) cores, kernel $(uname -r), load $(cut -d' ' -f1-3 /proc/loadavg)"
(cd /tmp && /venv16r/bin/python -I -c "import platform, gp_elite; print('the wheel:', gp_elite.__version__, gp_elite.__file__, 'python', platform.python_version())")
rm -rf $OUT && sh $SPLIT/run_a1.sh /venv16r/bin/python $OUT full
echo "--- A1 of the wheel done $(date -u +%H:%M)"
cd $SPLIT && /venv16r/bin/python compare_a1.py $REF $OUT > $R/M1_A1.txt 2>&1
python3 -I /home/user/gp-elite/benchmarks/results_1.5.1/release/candidate2/console_lines.py $REF $OUT > $R/M1_console_lines.txt 2>&1
mkdir -p $R/a1_runs && rm -rf $R/a1_runs/a1_16r && cp -a $OUT $R/a1_runs/a1_16r \
  && cp /home/user/gp-elite/benchmarks/results_1.5.1/a1_runs/.gitattributes $R/a1_runs/
echo "--- A1: $(tail -1 $R/M1_A1.txt) | console: $(tail -1 $R/M1_console_lines.txt)"
T=/tmp/m1_tests16; rm -rf $T && mkdir -p $T && (cd /home/user/gp-elite && git archive $C tests) | tar -x -C $T
cd $T/tests && PYTHONHASHSEED=0 PYTHONDONTWRITEBYTECODE=1 /venv16r/bin/python -I -m pytest -q -p no:cacheprovider \
  test_v1_columns.py test_corrections_1_6.py test_corrections_1_6_console.py > $R/M1_tests.txt 2>&1
echo "--- the tests of 1.6 against the wheel: $(tail -1 $R/M1_tests.txt)"
rm -rf $T
echo "--- M1 ends $(date -u +%Y-%m-%dT%H:%M:%SZ)"
