#!/bin/sh
# M5 review 1: read the logs of CI jobs through the GitHub REST API (GET only,
# read OUTSIDE the repository) and keep their pytest summary lines and the
# names of the failed tests. The logs themselves go to the scratchpad.
#   sh ci_logs.sh > ci_logs.txt
S=/tmp/claude-0/-home-user/bc0c332b-bd15-5108-8e98-a0d2a0e03650/scratchpad/ghlogs
mkdir -p $S
for j in 141741219723 141741220103 141741220139 141741220170 141741220191 141741220230 141741220251 141741220255 \
         141742436038 141742436313 141742436340 141742436344 141742436345 141742436347 141742436354 141742436446 \
         141744503239 141783195229 141821744258; do
  [ -s $S/j$j.log ] || gh api -X GET repos/ariel95500-create/gp-elite/actions/jobs/$j/logs > $S/j$j.log 2>/dev/null
  sum=$(grep -E "[0-9]+ (failed|passed)[ ,].*in [0-9.]+s" $S/j$j.log | tail -1 | cut -c30-)
  pyt=$(grep -oE "pytest-[0-9]+\.[0-9]+\.[0-9]+" $S/j$j.log | head -1)
  nf=$(grep -cE "^.{29}FAILED " $S/j$j.log)
  echo "job $j | $pyt | $sum | FAILED lines: $nf"
  grep -E "^.{29}FAILED " $S/j$j.log | cut -c30- | sed 's/ - .*//' | sort -u | sed 's/^/    /'
done
