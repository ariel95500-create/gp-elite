#!/bin/bash
# The publication of 1.6.0 "Sieve", read back after the author published it on 8 December
# 2026, as for 1.5.1 (../../../../results_1.5.1/release/publish/after/): what PyPI, GitHub and a
# fresh environment show. GET requests only, to the PyPI JSON API and, through `gh api`, to
# the GitHub REST API; git reads only. The environment /venv160p is made here, as /venv151p was
# for 1.5.1: gp-elite 1.6.0 installed from PyPI by uv, alone (--no-deps), with the packages of
# /venv16r (../../rebuild/req_venv16r.txt).
#   bash read_publication.sh > publication.txt
R=repos/ariel95500-create/gp-elite
S=/tmp/claude-0/-home-user/bc0c332b-bd15-5108-8e98-a0d2a0e03650/scratchpad/pub160
MERGE=0632c761cddcafcc1469c44b5eb8c50b3db31f87
HEAD16=f512e448da63979ad656e16b4daec2d7f907a595
BUILT=303860d
cd /home/user/gp-elite || exit 1
rm -rf $S && mkdir -p $S
echo "Read on $(date -u +%Y-%m-%dT%H:%M:%SZ)"
echo
echo "== PyPI, gp-elite 1.6.0 (https://pypi.org/pypi/gp-elite/1.6.0/json)"
curl -sS https://pypi.org/pypi/gp-elite/1.6.0/json > $S/pypi_160.json
git show $BUILT:README.md > $S/readme_$BUILT.md
python3 -I - $S/pypi_160.json $S/readme_$BUILT.md benchmarks/results_1.6/release/publish/files.txt $BUILT <<'PY'
import json, sys
d = json.load(open(sys.argv[1]))
print("  version %s" % d["info"]["version"])
for f in d["urls"]:
    print("  %-36s uploaded %s  size %d  sha256 %s" % (f["filename"], f["upload_time_iso_8601"], f["size"], f["digests"]["sha256"]))
readme = open(sys.argv[2], encoding="utf-8").read()
desc = d["info"]["description"]
print("  description of the page identical to README.md of %s, the commit the files were built from: %s (%d and %d characters, content type %s)"
      % (sys.argv[4], desc == readme, len(desc), len(readme), d["info"]["description_content_type"]))
files = open(sys.argv[3]).read()
for f in d["urls"]:
    print("  %s: its sha256 is the one in publish/files.txt: %s" % (f["filename"], f["digests"]["sha256"] in files))
PY
echo
echo "== GitHub, the release on the tag v1.6.0"
gh api $R/releases/tags/v1.6.0 --jq '"  name: \(.name)\n  tag: \(.tag_name), target \(.target_commitish), draft \(.draft), prerelease \(.prerelease)\n  created_at \(.created_at), published_at \(.published_at)\n  description: \(.body | length) characters, first line: \(.body | split("\n") | .[0] | .[0:72])...\n" + ([.assets[] | "  asset \(.name) size \(.size) \(.digest) uploaded \(.created_at)"] | join("\n"))'
echo "  the latest release, as GitHub marks it: $(gh api $R/releases/latest --jq .tag_name)"
echo
echo "== GitHub, the releases (newest first, 5)"
gh api "$R/releases?per_page=5" --jq '.[] | "  \(.tag_name)  \(.name)  published_at \(.published_at)"'
echo
echo "== GitHub, the tags of 1.6 (git/matching-refs, case as stored)"
gh api $R/git/matching-refs/tags/v1.6 --jq '.[] | "  \(.ref) -> \(.object.sha[0:7]) (\(.object.type))"'
gh api $R/git/matching-refs/tags/V1.6 --jq '.[] | "  \(.ref) -> \(.object.sha[0:7]) (\(.object.type))"'
echo
echo "== GitHub, the pull request #15, and its merge commit in git"
gh api $R/pulls/15 --jq '"  merged \(.merged) at \(.merged_at) by \(.merged_by.login); merge commit \(.merge_commit_sha[0:7]); head \(.head.sha[0:7]); base \(.base.ref)"'
git fetch -q origin
echo "  origin/main: $(git rev-parse --short origin/main); the parents of $(git rev-parse --short $MERGE): $(git log -1 --format=%p $MERGE)"
echo "  its tree is the tree of f512e44: $( [ "$(git rev-parse $MERGE^{tree})" = "$(git rev-parse $HEAD16^{tree})" ] && echo yes || echo NO)"
echo
echo "== GitHub Actions, the runs on the merge commit 0632c76 (main and the tag)"
gh api "$R/actions/runs?head_sha=$MERGE&per_page=20" --jq '.workflow_runs[] | "  \(.id) \(.name) \(.head_branch) \(.event) \(.status) \(.conclusion) created \(.created_at) updated \(.updated_at)"'
echo
echo "== GitHub Actions, the runs on the head of the pull request #15 (f512e44)"
gh api "$R/actions/runs?head_sha=$HEAD16&per_page=20" --jq '.workflow_runs[] | "  \(.id) \(.name) \(.head_branch) \(.event) \(.status) \(.conclusion) created \(.created_at) updated \(.updated_at)"'
echo
echo "== /venv160p: gp-elite 1.6.0 installed from PyPI by uv, its gp_elite/ against git show 0632c76"
rm -rf /venv160p && uv venv -q --python /usr/bin/python3.11 /venv160p
uv pip install -q --python /venv160p/bin/python -r benchmarks/results_1.6/release/rebuild/req_venv16r.txt
uv pip install -q --refresh --python /venv160p/bin/python --no-deps gp-elite==1.6.0
(cd $S && /venv160p/bin/python -I -c "import gp_elite, sys; print('  imports', gp_elite.__version__, 'from', gp_elite.__file__, 'python', sys.version.split()[0])")
SITE=/venv160p/lib/python3.11/site-packages/gp_elite
n=0; same=0
for f in $(git ls-tree -r --name-only $MERGE gp_elite/); do
  n=$((n+1)); a=$(git show $MERGE:$f | sha256sum | cut -c1-64); b=$(sha256sum $SITE/${f#gp_elite/} | cut -c1-64)
  [ "$a" = "$b" ] && same=$((same+1)) || echo "  differs: $f"
done
echo "  $same of the $n files of gp_elite/ at 0632c76 are identical in /venv160p"
echo "  files in /venv160p/gp_elite, __pycache__ aside: $(ls $SITE | grep -v __pycache__ | wc -l)"
DI=$(ls -d /venv160p/lib/python3.11/site-packages/gp_elite-1.6.0.dist-info)
echo "  $(basename $DI): INSTALLER $(cat $DI/INSTALLER 2>/dev/null), direct_url.json $( [ -e $DI/direct_url.json ] && echo present || echo 'absent (installed from an index, not from a file or a URL)')"
echo "  index settings of uv in this environment: UV_INDEX_URL=${UV_INDEX_URL:-unset}, UV_DEFAULT_INDEX=${UV_DEFAULT_INDEX:-unset}, UV_EXTRA_INDEX_URL=${UV_EXTRA_INDEX_URL:-unset} (unset: uv uses pypi.org)"
