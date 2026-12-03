#!/bin/sh
# A1 of 1.5 in full (../../results_1.5/split/run_a1.sh: the 13 reference
# configurations, F41, U41 and F41N1 under the defaults, the TP diagnostic
# and the example of the console) on the commit given, which holds C6, C8
# and C10 (the working tree, in /venv15s), compared with the run of 1.5.1:
# that of the wheel of fddf51b, whose gp_elite/ is that of 1.5.1 on PyPI
# (../../results_1.5.1/release/candidate2/a1_runs/a1_151r2). ../PLAN.md: none
# of the three changes a model of the API, so A1 must be identical.
#   sh run_a1.sh <commit>
C=$1
OUT=/home/user/a1_16c
SPLIT=/home/user/gp-elite/benchmarks/results_1.5/split
REF=/home/user/gp-elite/benchmarks/results_1.5.1/release/candidate2/a1_runs/a1_151r2
R=/home/user/gp-elite/benchmarks/results_1.6/corrections
cd /home/user/gp-elite || exit 1
if [ "$(git rev-parse --short HEAD)" != "$C" ] || ! git diff --quiet HEAD -- gp_elite; then
  echo "the working tree is not $C"; exit 1
fi
echo "A1 of $C starts $(date -u +%Y-%m-%dT%H:%M:%SZ), load $(cut -d' ' -f1-3 /proc/loadavg)" > $R/a1.log
rm -rf $OUT && sh $SPLIT/run_a1.sh /venv15s/bin/python $OUT full
echo "A1 of $C ends $(date -u +%Y-%m-%dT%H:%M:%SZ)" >> $R/a1.log
cd $SPLIT && /venv15s/bin/python compare_a1.py $REF $OUT > $R/a1_against_1.5.1.txt 2>&1
python3 -I /home/user/gp-elite/benchmarks/results_1.5.1/release/candidate2/console_lines.py $REF $OUT > $R/a1_console_lines.txt 2>&1
mkdir -p $R/a1_runs && rm -rf $R/a1_runs/a1_16c && cp -a $OUT $R/a1_runs/a1_16c \
  && cp /home/user/gp-elite/benchmarks/results_1.5.1/a1_runs/.gitattributes $R/a1_runs/
echo "compare: $(tail -1 $R/a1_against_1.5.1.txt) | console: $(tail -1 $R/a1_console_lines.txt)" >> $R/a1.log
