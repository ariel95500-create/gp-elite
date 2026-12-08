#!/bin/sh
# After another restart of the container while M2 runs (see
# ../rebuild/rebuild.sh): the machine rebuilt as on 4 December at 11:10 UTC
# (../rebuild/rebuild.sh, then ../rebuild/reproducible.sh, whose wheel must
# be 393d7f68...), the records saved in this folder by save_partial.py put
# back where the driver writes them, and the driver started again, detached:
# each bench resumes where its records stop. The outputs of the rebuild are
# kept beside the first ones, dated.
#   sh after_restart.sh
D=$(cd "$(dirname "$0")" && pwd)
R=$(dirname "$D")
T=$(date -u +%Y%m%dT%H%M)
# not on a machine where M2 still runs: the rebuild removes the environments
[ -d /home/user/rel16_m2_run ] && { echo "a copy of the benches is already there: no restart to recover from"; exit 1; }
(cd $R/rebuild && sh rebuild.sh > rebuild_$T.txt 2>&1 && sh reproducible.sh > reproducible_$T.txt 2>&1) \
  || { echo "the rebuild failed: see $R/rebuild/*_$T.txt"; exit 1; }
grep -q "^393d7f6833fac9c00f5f305fc791917822225565a5a4f634648308dac3202ae1  gp_elite-1.6.0-py3-none-any.whl" \
  $R/rebuild/reproducible_$T.txt || { echo "the wheel is not 393d7f68...: stop"; exit 1; }
python3 $D/save_partial.py restore
cd $D && nohup setsid sh driver.sh fdc4f9e >> driver.log 2>&1 < /dev/null &
echo "M2 started again at $(date -u +%H:%M) UTC"
