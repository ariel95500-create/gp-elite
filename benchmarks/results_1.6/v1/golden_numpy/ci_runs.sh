#!/bin/sh
# The CI ("Tests") of the work branch since the start of 1.6, read back from
# GitHub: for each run, its commit and conclusion, and for each job its NumPy,
# the summary line of pytest and the tests that failed. Read only.
#   sh ci_runs.sh > ci_runs.txt 2>&1
REPO=ariel95500-create/gp-elite
BR=claude/peaceful-knuth-4q7m4p
T=$(mktemp -d)
echo "ci_runs.sh, $(date -u +%Y-%m-%dT%H:%M:%SZ), branch $BR"
gh api "repos/$REPO/actions/runs?branch=$BR&per_page=40" \
  --jq '.workflow_runs[] | select(.name == "Tests" and .run_number >= 505) | [.id, .run_number, .head_sha[0:7], .conclusion] | @tsv' \
  | sort -k2 -n > $T/runs.tsv
while IFS="$(printf '\t')" read -r ID NUM SHA CONC; do
  echo
  echo "run $NUM, $SHA ($(git -C /home/user/gp-elite log -1 --format=%s $SHA | cut -c1-90)): $CONC"
  gh api "repos/$REPO/actions/runs/$ID/jobs?per_page=50" --jq '.jobs[] | [.id, .name, .conclusion] | @tsv' \
    | sort -k2 > $T/jobs.tsv
  while IFS="$(printf '\t')" read -r JID JNAME JCONC; do
    gh api "repos/$REPO/actions/jobs/$JID/logs" > $T/log.txt 2>/dev/null
    NP=$(grep -o "Successfully installed.*" $T/log.txt | grep -o "numpy-[0-9.]*" | head -1)
    SUM=$(grep -E "[0-9]+ (passed|failed)" $T/log.txt | grep -E " in [0-9.]+s" | tail -1 | sed 's/^[0-9TZ:.-]* //; s/=//g; s/^ *//; s/ *$//')
    echo "   $JNAME: $JCONC, $NP, $SUM"
    grep "^[0-9TZ:.-]* FAILED " $T/log.txt | sed 's/^[0-9TZ:.-]* FAILED /      FAILED /; s/ - .*//'
  done < $T/jobs.tsv
done < $T/runs.tsv
rm -rf $T
