#!/bin/sh
# Mode 5 of the console (Syracuse) run to its end on the wheel of 1.6.0
# (/venv16r), as a user runs it from the menu with the defaults, in an empty
# folder and in a folder with a file grammar_shared_base.json: the script
# that recorded its two faults in 1.5.1 (../../../c10/console_bugs.sh), the
# engine changed to /venv16r (M5 of the release, review 1, finding 10).
#   sh mode5_run.sh > mode5_run.txt 2>&1
S=/tmp/claude-0/-home-user/bc0c332b-bd15-5108-8e98-a0d2a0e03650/scratchpad/mode5_run
PY=/venv16r/bin/python
echo "mode5_run.sh, $(date -u +%Y-%m-%dT%H:%M:%SZ), $($PY -I -c 'import gp_elite; print(gp_elite.__file__, gp_elite.__version__)')"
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
