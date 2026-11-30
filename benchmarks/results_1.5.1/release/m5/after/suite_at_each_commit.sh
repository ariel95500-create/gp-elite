#!/bin/sh
# After M5, review 1, finding 7: step 2 of ../../../PLAN.md asks that after each correction its
# tests pass and the whole suite passes; no record showed a run of the suite after each of the
# seven commits of the corrections. This runs it now, after the fact, on each of them and on
# the commit of the tests before them: the tree of the commit exported alone (git archive), the
# suite under Python 3.11.18 (/venvt15_3.11.18, the tree first on the path, as C3 did), one
# commit after the other. What is expected at each commit: every test passes but the tests of
# the corrections not yet made.
#   sh suite_at_each_commit.sh > suite_at_each_commit.txt 2>&1
R=/home/user/gp-elite
for c in 2ce686a 1dc3886 792e24e 0cad0c4 2c258f2 cedd715 6a34791 3cae5f7; do
  T=/tmp/suite_$c; rm -rf $T && mkdir -p $T && (cd $R && git archive $c) | tar -x -C $T
  echo "=== $c $(cd $R && git log -1 --format=%s $c)"
  echo "    gp_elite imported from: $(cd $T && PYTHONPATH=$T /venvt15_3.11.18/bin/python -c 'import gp_elite; print(gp_elite.__file__)')"
  (cd $T && PYTHONHASHSEED=0 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=$T /venvt15_3.11.18/bin/python -m pytest -q -p no:cacheprovider -rf tests/ 2>&1) \
    | grep -E '^FAILED|passed|failed|error' | sed 's/ - .*//; s/^/    /'
  rm -rf $T
done
echo "=== ended $(date -u +%Y-%m-%dT%H:%M:%SZ)"
