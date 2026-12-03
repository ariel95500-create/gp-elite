#!/bin/sh
# M1 of the second candidate of 1.5.1 (../../PLAN.md, "After M5"), as the
# first (../run_m1.sh), on the wheel installed alone in /venv151r2, one step
# after the other, C4 alone on the machine:
# - C2 now against a run of A1 made with 1.5.0 installed from PyPI (/venv15p),
#   as the plan writes it, and also against the run of the wheel of 1.5.0 of
#   24 November (../../../results_1.5/split/a1/runs/a1_rel2) that the
#   criteria and the first M1 used; the two runs of 1.5.0 compared with each
#   other; and the lines of the result of the console compared whole
#   (console_lines.py), since compare_a1.py compares their labels;
# - C4: A3 of 1.5, 1.5.0 from PyPI (/venv15p) as A, the wheel as B;
# - the tests of the door and of the corrections against the installed wheel;
# - the texts of units (../../checks/units_text.py) read by the wheel.
#   sh run_m1.sh <commit>
C=$1
R=/home/user/gp-elite/benchmarks/results_1.5.1/release/candidate2
SPLIT=/home/user/gp-elite/benchmarks/results_1.5/split
A1=/home/user/a1m1b
echo "--- M1 of the second candidate starts $(date -u +%Y-%m-%dT%H:%M), $(lscpu | grep 'Model name' | sed 's/  */ /g'), $(nproc) cores, kernel $(uname -r), up since $(uptime -s)"
/venv151r2/bin/python -I -c "import platform, gp_elite; print('B, the wheel:', gp_elite.__version__, gp_elite.__file__, 'python', platform.python_version())"
/venv15p/bin/python -I -c "import platform, gp_elite; print('A, 1.5.0 from PyPI:', gp_elite.__version__, gp_elite.__file__, 'python', platform.python_version())"
# C2: A1 with 1.5.0 from PyPI, then with the wheel
rm -rf $A1 && mkdir -p $A1
sh $SPLIT/run_a1.sh /venv15p/bin/python $A1/a1_150p full
echo "--- A1 of 1.5.0 from PyPI done $(date -u +%H:%M)"
sh $SPLIT/run_a1.sh /venv151r2/bin/python $A1/a1_151r2 full
echo "--- A1 of the wheel done $(date -u +%H:%M)"
cd $SPLIT && /venv151r2/bin/python compare_a1.py $A1/a1_150p $A1/a1_151r2 > $R/M1_C2.txt 2>&1
cd $SPLIT && /venv151r2/bin/python compare_a1.py a1/runs/a1_rel2 $A1/a1_151r2 > $R/M1_C2_against_a1_rel2.txt 2>&1
cd $SPLIT && /venv151r2/bin/python compare_a1.py a1/runs/a1_rel2 $A1/a1_150p > $R/M1_C2_two_runs_of_1.5.0.txt 2>&1
python3 -I $R/console_lines.py $SPLIT/a1/runs/a1_rel2 $A1/a1_150p $A1/a1_151r2 > $R/M1_C2_console_lines.txt 2>&1
echo "--- C2: $(tail -1 $R/M1_C2.txt) | against a1_rel2: $(tail -1 $R/M1_C2_against_a1_rel2.txt) | 1.5.0 twice: $(tail -1 $R/M1_C2_two_runs_of_1.5.0.txt) | console: $(tail -1 $R/M1_C2_console_lines.txt) $(date -u +%H:%M)"
mkdir -p $R/a1_runs && cp -a $A1/a1_150p $A1/a1_151r2 $R/a1_runs/ && cp /home/user/gp-elite/benchmarks/results_1.5.1/a1_runs/.gitattributes $R/a1_runs/
# C4, alone: the load and the other Python processes before and after, as its record
echo "--- before C4: load $(cut -d' ' -f1-3 /proc/loadavg), Python processes running: $(pgrep -c -f 'python' || true) ($(pgrep -a -f 'python' | cut -c1-80 | tr '\n' ';'))"
rm -f /home/user/a3_151r2.jsonl
cd $SPLIT && /venv14p/bin/python time_a3.py /venv15p/bin/python /venv151r2/bin/python /home/user/a3_151r2.jsonl > $R/M1_C4.txt 2>&1
cp /home/user/a3_151r2.jsonl $R/M1_C4_timing.jsonl
echo "--- C4: $(grep -E 'A3|ratio' $R/M1_C4.txt | tr '\n' ' ') $(date -u +%H:%M)"
echo "--- after C4: load $(cut -d' ' -f1-3 /proc/loadavg)"
# the tests of the door and of the corrections, against the installed wheel
T=/tmp/m1_tests151b; rm -rf $T && mkdir -p $T && (cd /home/user/gp-elite && git archive $C tests) | tar -x -C $T
cd $T/tests && PYTHONHASHSEED=0 /venv151r2/bin/python -I -m pytest -q -p no:cacheprovider test_door.py test_corrections_1_5_1.py test_corrections_1_5_1_unchanged.py > $R/M1_tests.txt 2>&1
echo "--- the door and the corrections: $(tail -1 $R/M1_tests.txt) $(date -u +%H:%M)"
# the texts of units, read by the wheel
cd /tmp && PYTHONDONTWRITEBYTECODE=1 /venv151r2/bin/python -I /home/user/gp-elite/benchmarks/results_1.5.1/checks/units_text.py $R/units_wheel.json > /dev/null 2>&1
python3 -I /home/user/gp-elite/benchmarks/results_1.5.1/release/m5/after/units_round.py $R/units_wheel.json > $R/units_wheel.txt 2>&1
echo "--- units: $(sed -n '3,4p' $R/units_wheel.txt | tr -s ' ' | tr '\n' ' ')"
echo "--- M1 ends $(date -u +%Y-%m-%dT%H:%M)"
