#!/bin/sh
# The comparison of M2 and its criteria (../../../release_claims/
# compare_m2_1.6.py, committed in d4f62df before any record of M2 was read),
# on the records the driver copies into this folder at its end, and the
# baseline of TF78 with added variables of step 1 of the plan of 1.6; run
# with the Python of 1.5.1 from PyPI (/venv151p), isolated, from /tmp.
#   sh compare.sh > compare.txt 2>&1
D=$(cd "$(dirname "$0")" && pwd)
G=$(cd "$D/../../../.." && pwd)
cd /tmp && /venv151p/bin/python -I $G/benchmarks/release_claims/compare_m2_1.6.py \
  $D/campaignR_1.5.1.jsonl $D/campaignR_1.6.0.jsonl \
  $D/tp_1.5.1.jsonl $D/tp_1.6.0.jsonl \
  $D/tpt10_1.5.1.jsonl $D/tpt10_1.6.0.jsonl \
  $D/var_1.5.1.jsonl $D/var_1.6.0.jsonl \
  $D/table_columns.jsonl $G/benchmarks/results_1.6/baseline_tf78.jsonl
