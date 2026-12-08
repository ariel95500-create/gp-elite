#!/bin/sh
# The report of C10 (../PLAN.md, "The corrections C6, C8 and C10": reported
# beside, deciding nothing): mode 5 of the console (Syracuse) with parallel
# islands, seeds 0 to 4, before and after C10. Before is 7766b1a (C6 and C8,
# not C10), after is d6111bd (C10): the two differ only by C10. The answers
# are the console's defaults (N_MAX 2000, the fast mode); this machine has 4
# cores, so the islands run in parallel (PARALLEL_ISLANDS = None, AUTO).
# Each run in its own empty folder (mode 5 exports its grammar there), in
# its own process, PYTHONHASHSEED=0, one BLAS thread, with the packages of
# /venv151p and the engine of the commit on PYTHONPATH. Then the seed 0 of
# after once more, to see whether a run is repeated identically. Written
# before it runs.
#   sh run.sh > run.log 2>&1
R=/home/user/gp-elite/benchmarks/results_1.6/c10
S=/tmp/claude-0/-home-user/bc0c332b-bd15-5108-8e98-a0d2a0e03650/scratchpad/c10
PY=/venv151p/bin/python
rm -rf $S && mkdir -p $S
cd /home/user/gp-elite || exit 1
for V in before:7766b1a after:d6111bd; do
  mkdir -p $S/${V%%:*} && git archive ${V##*:} gp_elite | tar -x -C $S/${V%%:*}
done
echo "c10/run.sh, $(date -u +%Y-%m-%dT%H:%M:%SZ), $(lscpu | grep 'Model name' | sed 's/  */ /g'), $(nproc) cores, load $(cut -d' ' -f1-3 /proc/loadavg)"
echo "before 7766b1a, after d6111bd; git diff of gp_elite/ between them: $(git diff --stat 7766b1a d6111bd -- gp_elite | tail -1)"
mkdir -p $R/runs
for RUN in before:0 before:1 before:2 before:3 before:4 after:0 after:1 after:2 after:3 after:4 after:0:again; do
  V=$(echo $RUN | cut -d: -f1); SD=$(echo $RUN | cut -d: -f2); TAG=$(echo $RUN | tr ':' '_')
  D=$S/runs/$TAG && mkdir -p $D && cd $D || exit 1
  T0=$(date +%s.%N)
  printf '5\n\n\n\n\n\n' | env PYTHONHASHSEED=0 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
    PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=$S/$V $PY $R/driver.py $SD > $R/runs/$TAG.txt 2>&1
  RC=$?
  T1=$(date +%s.%N)
  echo "$TAG: exit $RC, $(python3 -c "print('%.1f' % ($T1 - $T0))") s, files left: $(ls | tr '\n' ' ')"
done
echo "end $(date -u +%Y-%m-%dT%H:%M:%SZ)"
