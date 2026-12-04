#!/bin/sh
# M3 of ../../PLAN_RELEASE_1.6.md, before any figure is measured again.
# Started after M2, alone on the machine:
# 1. the cell k20_10T checked against var_bench.py before it
#    (check_cell_10T.py), from a copy of the commit given;
# 2. the tables of the commands of the public figures (record_tables.sh);
# 3. the list of the public figures (public_figures.py), from the documents
#    of the commit given, the columns of M2 (../m2/table_columns.jsonl) and
#    the record of 2.
# The list is committed before run_cell_10T.sh measures anything.
#   sh prepare.sh <commit> <commit of var_bench.py before the cell>
C=$1
B0=$2
D=$(cd "$(dirname "$0")" && pwd)
L=$D/prepare.log
echo "--- M3 prepared from $C, $(date -u +%Y-%m-%dT%H:%M), load $(cut -d' ' -f1-3 /proc/loadavg)" > $L
W=/home/user/rel16_m3_check
rm -rf $W && mkdir -p $W && (cd /home/user/gp-elite && git archive $C benchmarks) | tar -x -C $W
mkdir -p $W/benchmarks/_pmlb_cache && cp /home/user/rel14_m2_run/benchmarks/_pmlb_cache/* $W/benchmarks/_pmlb_cache/
(cd /tmp && PYTHONHASHSEED=0 PYTHONDONTWRITEBYTECODE=1 /venv16r/bin/python $D/check_cell_10T.py $B0 $W/benchmarks) \
  > $D/check_cell_10T.txt 2>&1
echo "--- the cell: $(tail -1 $D/check_cell_10T.txt), $(date -u +%H:%M)" >> $L
sh $D/record_tables.sh $C >> $L 2>&1
echo "--- the tables: $(tail -1 $D/tables_record/record_tables.log), $(date -u +%H:%M)" >> $L
(cd /tmp && PYTHONHASHSEED=0 PYTHONDONTWRITEBYTECODE=1 /venv16rx/bin/python $D/public_figures.py $C \
   /home/user/rel16_m3_tables/work/benchmarks $D/../m2/table_columns.jsonl $D/tables_record/tables.jsonl) \
  > $D/public_figures.txt 2> $D/public_figures.err
echo "--- the list: $(tail -1 $D/public_figures.txt), $(date -u +%H:%M)" >> $L
