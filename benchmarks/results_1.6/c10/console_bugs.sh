#!/bin/sh
# Two faults of mode 5 of the console (Syracuse), found while running the
# report of C10, outside the plan of 1.6. Both are in 1.5.1 as published
# (/venv151p), and gp_elite/console.py and gp_elite/datasets.py have not
# changed since v1.5.1.
#  1. The verification on a few famous values, after the final result,
#     builds 4 features for each value of n while the dataset has 10
#     (SYRACUSE_N_FEATURES): IndexError, the console ends on "ERREUR
#     FATALE", and the grammar of the run is not exported. Every run of
#     run.sh shows it (runs/*.txt); here once more with 1.5.1.
#  2. With a file grammar_shared_base.json in the folder (mode 4 writes one),
#     mode 5 stops before its search: it reads nd_key, a name only mode 4
#     sets (UnboundLocalError).
#   sh console_bugs.sh > console_bugs.txt 2>&1
S=/tmp/claude-0/-home-user/bc0c332b-bd15-5108-8e98-a0d2a0e03650/scratchpad/console_bugs
PY=/venv151p/bin/python
echo "console_bugs.sh, $(date -u +%Y-%m-%dT%H:%M:%SZ), $($PY -I -c 'import gp_elite; print(gp_elite.__file__, gp_elite.__version__)')"
CH=$(git -C /home/user/gp-elite diff --stat v1.5.1 HEAD -- gp_elite/console.py gp_elite/datasets.py | tail -1)
echo "console.py and datasets.py changed between v1.5.1 and HEAD ($(git -C /home/user/gp-elite rev-parse --short HEAD)): ${CH:-no}"
for CASE in 1:empty 2:grammar; do
  rm -rf $S && mkdir -p $S && cd $S || exit 1
  [ "${CASE##*:}" = grammar ] && echo '{}' > grammar_shared_base.json
  printf '5\n\n\n\n\n\n' | env PYTHONHASHSEED=0 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
    PYTHONDONTWRITEBYTECODE=1 $PY -I -c "from gp_elite.cli import main; main()" > out.txt 2>&1
  RC=$?
  echo
  echo "== ${CASE%%:*}. a folder $( [ "${CASE##*:}" = grammar ] && echo 'with a file grammar_shared_base.json' || echo 'empty' ): exit $RC"
  echo "   final result printed: $(grep -c '^FINAL RESULT' out.txt); 'Verification on a few famous values' reached: $(grep -c 'Verification on a few famous values' out.txt); grammar exported: $(grep -c 'Grammars exported' out.txt)"
  awk '/Traceback \(most recent call last\)/ {p = 1; sub(/.*Traceback/, "Traceback")}
       p {print "   " $0}
       p && /^[A-Za-z]*Error:/ {exit}' out.txt
  echo "   files left: $(ls | tr '\n' ' ')"
done
