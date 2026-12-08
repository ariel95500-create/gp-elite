#!/bin/sh
# M2 of ../../PLAN_RELEASE_1.6.md, campaign R: 1.5.1 from PyPI (/venv151p)
# against 1.6.0 (the wheel of 22cfebd, /venv16r), every job with both at the
# same time, two jobs at a time, from a copy of benchmarks/ of the commit
# given, without the package beside it, with the data cache of the
# campaigns of 1.3 and 1.4 (124 files, each checked against its SHA-256 at
# every load). In this order: TP and TPT10 (800 fits); the benches of 1.4
# (3,092); Dvar and k20u, then TF78 with added variables (976). Then the
# columns of the tables of the benches (table_columns.py, from the data
# alone). Started detached; each bench resumes where it stopped, so the
# driver can be started again. The records are written outside the
# repository and copied in at the end.
#   sh driver.sh <commit> >> driver.log 2>&1
C=$1
RUN=/home/user/rel16_m2_run
O=/home/user/rel16_m2_records
R=/home/user/gp-elite/benchmarks/results_1.6/release/m2
A=/venv151p/bin/python
B=/venv16r/bin/python
if [ ! -d $RUN ]; then
  mkdir -p $RUN && (cd /home/user/gp-elite && git archive $C benchmarks) | tar -x -C $RUN
  cp -r /home/user/rel14_m2_run/benchmarks/_pmlb_cache $RUN/benchmarks/
  echo "$C" > $RUN/COMMIT
fi
[ "$(cat $RUN/COMMIT)" = "$C" ] || { echo "the copy of the benches is of $(cat $RUN/COMMIT): stop"; exit 1; }
mkdir -p $O
cd $RUN || exit 1
[ -e gp_elite ] && { echo "a package beside the bench: stop"; exit 1; }
[ "$(ls benchmarks/_pmlb_cache | wc -l)" -ge 124 ] || { echo "data cache incomplete: stop"; exit 1; }
lscpu > $O/machine_$(date -u +%Y%m%dT%H%M).txt
echo "--- M2 starts $(date -u +%Y-%m-%dT%H:%M), benches of $C, kernel $(uname -r), up since $(uptime -s), load $(cut -d' ' -f1-3 /proc/loadavg)"
(cd /tmp && $A -I -c "import gp_elite; print('A', gp_elite.__version__, gp_elite.__file__)"; $B -I -c "import gp_elite; print('B', gp_elite.__version__, gp_elite.__file__)")
echo "--- TP and TPT10 $(date -u +%Y-%m-%dT%H:%M)"
$A benchmarks/tp_diagnostic.py run-paired --python $A --out $O/tp_1.5.1.jsonl \
  --python $B --out $O/tp_1.6.0.jsonl --workers 2 --draws 0,1,2,3,4
$A benchmarks/tp_diagnostic.py run-paired --python $A --out $O/tpt10_1.5.1.jsonl \
  --python $B --out $O/tpt10_1.6.0.jsonl --workers 2 --draws 0,1,2,3,4 --set tpt10
echo "--- the benches of 1.4 $(date -u +%Y-%m-%dT%H:%M)"
K=feyn,real,realraw,tf,ts,tr,trraw,feyn_n1,feyn_n10,ufeyn,ufeyn_n1,ufeyn_n10,utf,tf_n1,tf_n10,utf_n1,utf_n10
$A benchmarks/phase1_bench.py run-paired --python $A --out $O/campaignR_1.5.1.jsonl \
  --python $B --out $O/campaignR_1.6.0.jsonl --pairs 2 --kinds $K
echo "--- Dvar, k20u and TF78 with added variables $(date -u +%Y-%m-%dT%H:%M)"
$A benchmarks/results_1.6/var_bench.py run-paired --python $A --out $O/var_1.5.1.jsonl \
  --python $B --out $O/var_1.6.0.jsonl --cells k5,k10,k20,k20u,tfk10,tfk20 --pairs 2
echo "--- the columns of the tables $(date -u +%Y-%m-%dT%H:%M)"
(cd /tmp && PYTHONDONTWRITEBYTECODE=1 $A $RUN/benchmarks/results_1.6/release/table_columns.py $RUN/benchmarks \
  > $O/table_columns.jsonl 2> $O/table_columns.log)
echo "--- M2 ends $(date -u +%Y-%m-%dT%H:%M), load $(cut -d' ' -f1-3 /proc/loadavg); records: $(wc -l $O/*.jsonl | tail -1)"
mkdir -p $R && cp $O/*.jsonl $O/table_columns.log $O/machine_*.txt $R/
