#!/bin/bash
# The publication of 1.5.1 "Grout", read back after the author published it on 3 December
# 2026, as for 1.5.0 (../../../../results_1.5/release/publish/after/): what PyPI, GitHub and a
# fresh environment show. GET requests only, to the PyPI JSON API and, through `gh api`, to
# the GitHub REST API; git reads only. The environment /venv151p is made here, as /venv15p was
# for 1.5.0: gp-elite 1.5.1 installed from PyPI by uv, alone (--no-deps), with the packages of
# /venv14p.
#   bash read_publication.sh > publication.txt
R=repos/ariel95500-create/gp-elite
S=/tmp/claude-0/-home-user/bc0c332b-bd15-5108-8e98-a0d2a0e03650/scratchpad/pub151
MERGE=837120891852f2d12ed6f6db04eaed2907b3089b
HEAD14=0ef1d28a4f7226234c675b3eaebfb47e443a6ae0
cd /home/user/gp-elite || exit 1
rm -rf $S && mkdir -p $S
echo "Read on $(date -u +%Y-%m-%dT%H:%M:%SZ)"
echo
echo "== PyPI, gp-elite 1.5.1 (https://pypi.org/pypi/gp-elite/1.5.1/json)"
curl -sS https://pypi.org/pypi/gp-elite/1.5.1/json > $S/pypi_151.json
git show e407627:README.md > $S/readme_e407627.md
python3 -I - $S/pypi_151.json $S/readme_e407627.md benchmarks/results_1.5.1/release/publish/files.txt <<'PY'
import json, sys
d = json.load(open(sys.argv[1]))
print("  version %s" % d["info"]["version"])
for f in d["urls"]:
    print("  %-36s uploaded %s  size %d  sha256 %s" % (f["filename"], f["upload_time_iso_8601"], f["size"], f["digests"]["sha256"]))
readme = open(sys.argv[2], encoding="utf-8").read()
desc = d["info"]["description"]
print("  description of the page identical to README.md of e407627: %s (%d and %d characters, content type %s)"
      % (desc == readme, len(desc), len(readme), d["info"]["description_content_type"]))
files = open(sys.argv[3]).read()
for f in d["urls"]:
    print("  %s: its sha256 is the one in publish/files.txt: %s" % (f["filename"], f["digests"]["sha256"] in files))
PY
echo
echo "== GitHub, the release on the tag v1.5.1"
gh api $R/releases/tags/v1.5.1 --jq '"  name: \(.name)\n  tag: \(.tag_name), target \(.target_commitish), draft \(.draft), prerelease \(.prerelease)\n  created_at \(.created_at), published_at \(.published_at)\n" + ([.assets[] | "  asset \(.name) size \(.size) \(.digest) uploaded \(.created_at)"] | join("\n"))'
echo
echo "== GitHub, the releases (newest first, 5)"
gh api "$R/releases?per_page=5" --jq '.[] | "  \(.tag_name)  \(.name)  published_at \(.published_at)"'
echo
echo "== GitHub, the tags of 1.5 (git/matching-refs, case as stored)"
gh api $R/git/matching-refs/tags/v1.5 --jq '.[] | "  \(.ref) -> \(.object.sha[0:7]) (\(.object.type))"'
gh api $R/git/matching-refs/tags/V1.5 --jq '.[] | "  \(.ref) -> \(.object.sha[0:7]) (\(.object.type))"'
echo
echo "== GitHub, the pull request #14, and its merge commit in git"
gh api $R/pulls/14 --jq '"  merged \(.merged) at \(.merged_at) by \(.merged_by.login); merge commit \(.merge_commit_sha[0:7]); head \(.head.sha[0:7]); base \(.base.ref)"'
git fetch -q origin
echo "  origin/main: $(git rev-parse --short origin/main); the parents of $(git rev-parse --short $MERGE): $(git log -1 --format=%p $MERGE)"
echo "  its tree is the tree of 0ef1d28: $( [ "$(git rev-parse $MERGE^{tree})" = "$(git rev-parse $HEAD14^{tree})" ] && echo yes || echo NO)"
echo
echo "== GitHub Actions, the runs on the merge commit 8371208 (main and the tag)"
gh api "$R/actions/runs?head_sha=$MERGE&per_page=20" --jq '.workflow_runs[] | "  \(.id) \(.name) \(.head_branch) \(.event) \(.status) \(.conclusion) created \(.created_at) updated \(.updated_at)"'
echo
echo "== GitHub Actions, the runs on the head of the pull request #14 (0ef1d28)"
gh api "$R/actions/runs?head_sha=$HEAD14&per_page=20" --jq '.workflow_runs[] | "  \(.id) \(.name) \(.head_branch) \(.event) \(.status) \(.conclusion) created \(.created_at) updated \(.updated_at)"'
echo
echo "== /venv151p: gp-elite 1.5.1 installed from PyPI by uv, its gp_elite/ against git show 8371208"
/venv14p/bin/python -m pip freeze 2>/dev/null | grep -v "^gp-elite" > $S/req14p.txt
rm -rf /venv151p && uv venv -q --python /usr/bin/python3.11 /venv151p
uv pip install -q --python /venv151p/bin/python -r $S/req14p.txt
uv pip install -q --refresh --python /venv151p/bin/python --no-deps gp-elite==1.5.1
(cd $S && /venv151p/bin/python -I -c "import gp_elite, sys; print('  imports', gp_elite.__version__, 'from', gp_elite.__file__, 'python', sys.version.split()[0])")
SITE=/venv151p/lib/python3.11/site-packages/gp_elite
n=0; same=0
for f in $(git ls-tree -r --name-only $MERGE gp_elite/); do
  n=$((n+1)); a=$(git show $MERGE:$f | sha256sum | cut -c1-64); b=$(sha256sum $SITE/${f#gp_elite/} | cut -c1-64)
  [ "$a" = "$b" ] && same=$((same+1)) || echo "  differs: $f"
done
echo "  $same of the $n files of gp_elite/ at 8371208 are identical in /venv151p"
echo "  files in /venv151p/gp_elite, __pycache__ aside: $(ls $SITE | grep -v __pycache__ | wc -l)"
DI=$(ls -d /venv151p/lib/python3.11/site-packages/gp_elite-1.5.1.dist-info)
echo "  $(basename $DI): INSTALLER $(cat $DI/INSTALLER 2>/dev/null), direct_url.json $( [ -e $DI/direct_url.json ] && echo present || echo 'absent (installed from an index, not from a file or a URL)')"
echo "  index settings of uv in this environment: UV_INDEX_URL=${UV_INDEX_URL:-unset}, UV_DEFAULT_INDEX=${UV_DEFAULT_INDEX:-unset}, UV_EXTRA_INDEX_URL=${UV_EXTRA_INDEX_URL:-unset} (unset: uv uses pypi.org)"
