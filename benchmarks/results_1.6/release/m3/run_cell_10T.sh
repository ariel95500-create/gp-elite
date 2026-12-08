#!/bin/sh
# M3 of ../../PLAN_RELEASE_1.6.md: the cell of 20 added variables at ten
# times the time (k20_10T of var_bench.py: 300 s and 10,000 generations per
# fit, 205 fits), 1.6.0 alone (the wheel in /venv16r), four fits at a time as
# the size study ran it, from a copy of benchmarks/ of the commit given
# without the package beside it. Started detached, alone on the machine,
# after the list of the public figures is committed; the bench resumes where
# it stopped, so this can be started again.
#   sh run_cell_10T.sh <commit> >> run_cell_10T.log 2>&1
C=$1
D=$(cd "$(dirname "$0")" && pwd)
RUN=/home/user/rel16_m3_run
O=/home/user/rel16_m3_records
B=/venv16r/bin/python
if [ ! -d $RUN ]; then
  mkdir -p $RUN && (cd /home/user/gp-elite && git archive $C benchmarks) | tar -x -C $RUN
  mkdir -p $RUN/benchmarks/_pmlb_cache && cp /home/user/rel14_m2_run/benchmarks/_pmlb_cache/* $RUN/benchmarks/_pmlb_cache/
  echo "$C" > $RUN/COMMIT
fi
[ "$(cat $RUN/COMMIT)" = "$C" ] || { echo "the copy of the benches is of $(cat $RUN/COMMIT): stop"; exit 1; }
mkdir -p $O
cd $RUN || exit 1
[ -e gp_elite ] && { echo "a package beside the bench: stop"; exit 1; }
lscpu > $O/machine_$(date -u +%Y%m%dT%H%M).txt
echo "--- the cell k20_10T starts $(date -u +%Y-%m-%dT%H:%M), benches of $C, kernel $(uname -r), load $(cut -d' ' -f1-3 /proc/loadavg)"
(cd /tmp && $B -I -c "import gp_elite; print('1.6.0 from', gp_elite.__version__, gp_elite.__file__)")
$B benchmarks/results_1.6/var_bench.py run --python $B --out $O/var_k20_10T_1.6.0.jsonl --cells k20_10T --workers 4
echo "--- the cell ends $(date -u +%Y-%m-%dT%H:%M), load $(cut -d' ' -f1-3 /proc/loadavg); records: $(wc -l < $O/var_k20_10T_1.6.0.jsonl)"
cp $O/var_k20_10T_1.6.0.jsonl $O/machine_*.txt $D/
