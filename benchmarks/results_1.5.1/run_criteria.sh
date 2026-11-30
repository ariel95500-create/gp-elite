#!/bin/sh
# The criteria C2, C4 and C3 of PLAN.md, measured on the commit of the last
# correction (the working tree, imported by /venv15s), against 1.5.0 from
# PyPI. One after the other, C4 alone on the machine.
# - C2: A1 in full of 1.5 (../results_1.5/split/run_a1.sh), compared with the
#   run of the wheel of 1.5.0 (../results_1.5/split/a1/runs/a1_rel2), whose
#   29 files of gp_elite/ are those published on PyPI
#   (../results_1.5/release/publish/files.txt);
# - C4: A3 of 1.5 (../results_1.5/split/time_a3.py), 1.5.0 from PyPI
#   (/venv15p) as A against the working tree as B;
# - C3: the test suite under Python 3.9.25, 3.11.18 and 3.14.6 on the
#   machine, the working tree first on the path.
#   sh run_criteria.sh <commit>
C=$1
R=/home/user/gp-elite/benchmarks/results_1.5.1
SPLIT=/home/user/gp-elite/benchmarks/results_1.5/split
echo "--- criteria of 1.5.1 on $C, start $(date -u +%Y-%m-%dT%H:%M), $(lscpu | grep 'Model name' | sed 's/  */ /g'), $(nproc) cores, kernel $(uname -r), up since $(uptime -s)"
/venv15s/bin/python -I -c "import platform, gp_elite; print('B, the working tree:', gp_elite.__file__, 'python', platform.python_version())"
/venv15p/bin/python -I -c "import platform, gp_elite; print('A, 1.5.0 from PyPI:', gp_elite.__version__, gp_elite.__file__, 'python', platform.python_version())"
# C2
rm -rf /home/user/a1_151
sh $SPLIT/run_a1.sh /venv15s/bin/python /home/user/a1_151 full
cd $SPLIT && /venv15s/bin/python compare_a1.py $SPLIT/a1/runs/a1_rel2 /home/user/a1_151 > $R/c2_a1.txt 2>&1
echo "--- C2: $(tail -1 $R/c2_a1.txt) $(date -u +%H:%M)"
# C4, alone
rm -f /home/user/a3_151.jsonl
cd $SPLIT && /venv14p/bin/python time_a3.py /venv15p/bin/python /venv15s/bin/python /home/user/a3_151.jsonl > $R/c4_a3.txt 2>&1
cp /home/user/a3_151.jsonl $R/c4_a3_timing.jsonl
echo "--- C4: $(grep -E 'A3|ratio' $R/c4_a3.txt | tr '\n' ' ') $(date -u +%H:%M)"
# C3
for v in 3.9.25 3.11.18 3.14.6; do
  cd /home/user/gp-elite && PYTHONHASHSEED=0 PYTHONPATH=/home/user/gp-elite /venvt15_$v/bin/python -m pytest -q -p no:cacheprovider tests/ > $R/c3_pytest_$v.txt 2>&1
  echo "[$v] $(cd /home/user/gp-elite && PYTHONPATH=/home/user/gp-elite /venvt15_$v/bin/python -c 'import gp_elite, platform; print(platform.python_version(), gp_elite.__file__)') $(grep -E 'passed|failed' $R/c3_pytest_$v.txt | tail -1)"
done
echo "--- criteria end $(date -u +%Y-%m-%dT%H:%M)"
