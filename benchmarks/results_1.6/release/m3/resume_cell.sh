#!/bin/sh
# Starts run_cell_10T.sh again when the container stopped it (as
# ../m2/resume.sh does for M2): the machine rebuilt first if its
# environments or its data cache are gone (../rebuild/rebuild.sh, then
# reproducible.sh), the records put back cut to whole lines
# (save_partial.py restore), and the cell started again, detached; the bench
# resumes where its records stop. Does nothing while the cell runs or once
# it has ended.
#   sh resume_cell.sh
D=$(cd "$(dirname "$0")" && pwd)
R=$(dirname "$D")
if grep -q "^--- the cell ends" $D/run_cell_10T.log 2>/dev/null; then echo "the cell has ended"; exit 0; fi
if pgrep -f "run_cell_10T.sh 286b59f" > /dev/null; then echo "the cell runs"; exit 0; fi
if [ ! -x /venv16r/bin/python ] || [ ! -d /home/user/rel14_m2_run/benchmarks/_pmlb_cache ]; then
  T=$(date -u +%Y%m%dT%H%M)
  (cd $R/rebuild && sh rebuild.sh > rebuild_$T.txt 2>&1 && sh reproducible.sh > reproducible_$T.txt 2>&1) \
    || { echo "the rebuild failed: see $R/rebuild/*_$T.txt"; exit 1; }
  grep -q "^393d7f6833fac9c00f5f305fc791917822225565a5a4f634648308dac3202ae1  gp_elite-1.6.0-py3-none-any.whl" \
    $R/rebuild/reproducible_$T.txt || { echo "the wheel is not 393d7f68...: stop"; exit 1; }
fi
python3 $D/save_partial.py restore
cd $D && nohup setsid sh run_cell_10T.sh 286b59f >> run_cell_10T.log 2>&1 < /dev/null &
echo "the cell started again at $(date -u +%H:%M) UTC"
