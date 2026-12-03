#!/bin/sh
# The mechanics of V1 (../../PLAN.md, "Mechanics of V1"), one step after the
# other, on the commit given (the working tree, in /venv15s, as B), before any
# fit of the campaign: items 3 and 4 (the seeds of a fit of one generation
# with each engine), item 2 (the screen), then item 1 (A1, run_a1.sh). Item 5,
# the suite, is suite_at_v1.txt.
#   sh mechanics.sh <commit>
C=$1
M=/home/user/gp-elite/benchmarks/results_1.6/v1/mechanics
V=/home/user/gp-elite/benchmarks/results_1.6/v1
cd /home/user/gp-elite || exit 1
if ! git diff --quiet $C -- gp_elite; then echo "the gp_elite/ of the working tree is not that of $C"; exit 1; fi
echo "mechanics of V1 on $C, start $(date -u +%Y-%m-%dT%H:%M:%SZ), load $(cut -d' ' -f1-3 /proc/loadavg)" > $M/mechanics.log
rm -f $M/seeds.jsonl
/venv151p/bin/python -I $V/mechanics.py seeds --a /venv151p/bin/python --b /venv15s/bin/python --out $M/seeds.jsonl
/venv151p/bin/python -I $V/mechanics.py report $M/seeds.jsonl > $M/seeds.txt 2>&1
echo "items 3 and 4 done $(date -u +%H:%M:%S)" >> $M/mechanics.log
/venv151p/bin/python -I $V/mechanics.py screen --python /venv15s/bin/python > $M/screen.txt 2>&1
echo "item 2 done $(date -u +%H:%M:%S)" >> $M/mechanics.log
sh $M/run_a1.sh $C
echo "item 1 done, end $(date -u +%Y-%m-%dT%H:%M:%SZ)" >> $M/mechanics.log
