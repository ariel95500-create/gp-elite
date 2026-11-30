#!/bin/sh
# M1 of the release of 1.5.1 (../PLAN.md, "The release of 1.5.1"): C2 and C4
# on the wheel of the candidate, installed alone in /venv151r with the
# packages of /venv14p (build.sh), against 1.5.0 from PyPI; then the tests of
# the door and of the corrections against the installed wheel. One after the
# other, C4 alone on the machine.
# - C2: A1 of 1.5 in full (../../results_1.5/split/run_a1.sh), compared with
#   the run of the wheel of 1.5.0 (../../results_1.5/split/a1/runs/a1_rel2),
#   whose 29 files of gp_elite/ are those published on PyPI;
# - C4: A3 of 1.5, 1.5.0 from PyPI (/venv15p) as A, the wheel as B.
#   sh run_m1.sh <commit>
C=$1
R=/home/user/gp-elite/benchmarks/results_1.5.1/release
SPLIT=/home/user/gp-elite/benchmarks/results_1.5/split
echo "--- M1 starts $(date -u +%Y-%m-%dT%H:%M), $(lscpu | grep 'Model name' | sed 's/  */ /g'), $(nproc) cores, kernel $(uname -r), up since $(uptime -s)"
/venv151r/bin/python -I -c "import platform, gp_elite; print('B, the wheel:', gp_elite.__version__, gp_elite.__file__, 'python', platform.python_version())"
/venv15p/bin/python -I -c "import platform, gp_elite; print('A, 1.5.0 from PyPI:', gp_elite.__version__, gp_elite.__file__, 'python', platform.python_version())"
# C2
rm -rf /home/user/a1_151r
sh $SPLIT/run_a1.sh /venv151r/bin/python /home/user/a1_151r full
cd $SPLIT && /venv151r/bin/python compare_a1.py $SPLIT/a1/runs/a1_rel2 /home/user/a1_151r > $R/M1_C2.txt 2>&1
echo "--- C2: $(tail -1 $R/M1_C2.txt) $(date -u +%H:%M)"
# C4, alone
rm -f /home/user/a3_151r.jsonl
cd $SPLIT && /venv14p/bin/python time_a3.py /venv15p/bin/python /venv151r/bin/python /home/user/a3_151r.jsonl > $R/M1_C4.txt 2>&1
cp /home/user/a3_151r.jsonl $R/M1_C4_timing.jsonl
echo "--- C4: $(grep -E 'A3|ratio' $R/M1_C4.txt | tr '\n' ' ') $(date -u +%H:%M)"
# the tests of the door and of the corrections, against the installed wheel
T=/tmp/m1_tests151; rm -rf $T && mkdir -p $T && (cd /home/user/gp-elite && git archive $C tests) | tar -x -C $T
cd $T/tests && PYTHONHASHSEED=0 /venv151r/bin/python -I -m pytest -q -p no:cacheprovider test_door.py test_corrections_1_5_1.py > $R/M1_tests.txt 2>&1
echo "--- the door and the corrections: $(tail -1 $R/M1_tests.txt) $(date -u +%H:%M)"
echo "--- M1 ends $(date -u +%Y-%m-%dT%H:%M)"
