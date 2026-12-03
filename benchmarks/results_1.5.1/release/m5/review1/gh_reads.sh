#!/bin/sh
# M5 review 1: the reads of GitHub behind gh_runs_branch.tsv, gh_jobs.tsv,
# gh_runs_all.tsv and gh_tags_release.txt, as they were run (REST API, GET
# only, read OUTSIDE the repository). The outputs in this folder are those of
# 30 November 2026: gh_runs_branch.tsv at 11:52 UTC (the run of 7a33c4e was
# then in progress), gh_jobs.tsv at 11:53, gh_runs_all.tsv at 11:55,
# gh_tags_release.txt at 12:36. Rerun later, the listings grow.
#   sh gh_reads.sh            (writes the four files again, *.new)
R=repos/ariel95500-create/gp-elite
gh api -X GET "$R/actions/runs?branch=claude/peaceful-knuth-4q7m4p&per_page=50" \
  --jq '.workflow_runs[] | [.id, .name, .head_sha[0:7], .event, .status, .conclusion, .created_at, .updated_at, .run_started_at, .display_title] | @tsv' > gh_runs_branch.tsv.new
for r in 46387441740 46387804476 46388423227 46399860257 46411052357; do
  echo "== run $r"
  gh api -X GET "$R/actions/runs/$r/jobs?per_page=20" --jq '.jobs[] | [.id, .name, .conclusion, .started_at, .completed_at] | @tsv'
done > gh_jobs.tsv.new
gh api -X GET "$R/actions/runs?created=2026-11-24T18:00:00Z..2026-11-30T11:45:00Z&per_page=100" \
  --jq '.workflow_runs[] | [.id, .name, .head_branch, .head_sha[0:7], .event, .conclusion, .created_at, .updated_at] | @tsv' > gh_runs_all.tsv.new
{
  echo "== GET $R/tags?per_page=100 (name, commit)"
  gh api -X GET "$R/tags?per_page=100" --jq '.[] | [.name, .commit.sha[0:7]] | @tsv'
  echo "== GET $R/git/refs/tags (ref, object)"
  gh api -X GET "$R/git/refs/tags" --jq '.[] | [.ref, .object.sha[0:7]] | @tsv'
  echo "== GET $R/releases/tags/v1.5.0 (published_at; assets: name, size, digest)"
  gh api -X GET "$R/releases/tags/v1.5.0" --jq '.published_at, (.assets[] | [.name, .size, .digest] | @tsv)'
  echo "== the publication runs"
  for r in 46378472116 46385176273 46385176224 46386903922 46386903846; do
    gh api -X GET "$R/actions/runs/$r" --jq '[.id, .name, .head_branch, .head_sha[0:7], .event, .conclusion, .created_at, .updated_at] | @tsv'
  done
  echo "== the job conclusions of three runs"
  for r in 46378472116 46385176273 46386903922; do
    echo "$r: $(gh api -X GET "$R/actions/runs/$r/jobs?per_page=20" --jq '[.jobs[] | .conclusion] | group_by(.) | map("\(.[0]) \(length)") | join(", ")')"
  done
} > gh_tags_release.txt.new
# the logs of the jobs: ci_logs.sh
