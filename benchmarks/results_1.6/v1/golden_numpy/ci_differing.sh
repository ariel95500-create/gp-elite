#!/bin/sh
# Downloads the logs of every job of the runs 514 to 522 of "Tests" on the
# work branch and gives the items that differed to ci_differing.py. Read only.
#   sh ci_differing.sh > ci_differing.txt 2>&1
REPO=ariel95500-create/gp-elite
BR=claude/peaceful-knuth-4q7m4p
R=/home/user/gp-elite/benchmarks/results_1.6/v1/golden_numpy
T=$(mktemp -d)
echo "ci_differing.sh, $(date -u +%Y-%m-%dT%H:%M:%SZ), the test file $(sha256sum /home/user/gp-elite/tests/test_v1_columns.py | cut -c1-16)"
gh api "repos/$REPO/actions/runs?branch=$BR&per_page=40" \
  --jq '.workflow_runs[] | select(.name == "Tests" and .run_number >= 514) | [.id, .run_number] | @tsv' > $T/runs.tsv
while IFS="$(printf '\t')" read -r ID NUM; do
  gh api "repos/$REPO/actions/runs/$ID/jobs?per_page=50" --jq '.jobs[] | [.id, .name] | @tsv' \
  | while IFS="$(printf '\t')" read -r JID JNAME; do
      N=$(echo "$JNAME" | sed 's/ \/ /_/; s/-latest//; s/ubuntu-24.04/ubuntu/')
      gh api "repos/$REPO/actions/jobs/$JID/logs" > "$T/run${NUM}_$N.log" 2>/dev/null
    done
done < $T/runs.tsv
echo "job logs: $(ls $T/*.log | wc -l)"
mkdir -p $T/tests && cp /home/user/gp-elite/tests/test_v1_columns.py $T/tests/
cd $T && PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/home/user/gp-elite /venv151p/bin/python $R/ci_differing.py $T/tests $T
rm -rf $T
