#!/bin/bash
# The publication of 1.5.0, read back after the fact for the first review of M5 of 1.5.1
# (finding 5): what PyPI, GitHub and the environment /venv15p show. Read-only: GET requests
# to the PyPI JSON API and, through `gh api`, to the GitHub REST API; git reads only.
#   bash read_publication.sh > publication.txt
R=repos/ariel95500-create/gp-elite
cd /home/user/gp-elite || exit 1
echo "Read on $(date -u +%Y-%m-%dT%H:%M:%SZ)"
echo
echo "== PyPI, gp-elite 1.5.0 (https://pypi.org/pypi/gp-elite/1.5.0/json)"
curl -sS https://pypi.org/pypi/gp-elite/1.5.0/json > /tmp/pypi_150.json
git show 327b8c7:README.md > /tmp/readme_327b8c7.md
python3 -I - /tmp/pypi_150.json /tmp/readme_327b8c7.md benchmarks/results_1.5/release/publish/files.txt <<'PY'
import json, sys
d = json.load(open(sys.argv[1]))
for f in d["urls"]:
    print("  %-36s uploaded %s  size %d  sha256 %s" % (f["filename"], f["upload_time_iso_8601"], f["size"], f["digests"]["sha256"]))
readme = open(sys.argv[2], encoding="utf-8").read()
desc = d["info"]["description"]
print("  description of the page identical to README.md of 327b8c7: %s (%d and %d characters, content type %s)"
      % (desc == readme, len(desc), len(readme), d["info"]["description_content_type"]))
files = open(sys.argv[3]).read()
for f in d["urls"]:
    print("  %s: its sha256 is the one in publish/files.txt: %s" % (f["filename"], f["digests"]["sha256"] in files))
PY
echo
echo "== GitHub, the release on the tag v1.5.0"
gh api $R/releases/tags/v1.5.0 --jq '"  name: \(.name)\n  tag: \(.tag_name), draft \(.draft), prerelease \(.prerelease)\n  created_at \(.created_at), published_at \(.published_at)\n" + ([.assets[] | "  asset \(.name) size \(.size) \(.digest) uploaded \(.created_at)"] | join("\n"))'
echo
echo "== GitHub, the releases (newest first, 5)"
gh api "$R/releases?per_page=5" --jq '.[] | "  \(.tag_name)  \(.name)  published_at \(.published_at)"'
echo
echo "== GitHub, the tags of 1.5.0 (git/matching-refs, case as stored)"
gh api $R/git/matching-refs/tags/v1.5 --jq '.[] | "  \(.ref) -> \(.object.sha[0:7]) (\(.object.type))"'
gh api $R/git/matching-refs/tags/V1.5 --jq '.[] | "  \(.ref) -> \(.object.sha[0:7]) (\(.object.type))"'
echo "== GitHub, every tag (the list API, in the order it gives)"
gh api "$R/tags?per_page=100" --jq '.[] | "  \(.name) \(.commit.sha[0:7])"'
echo
echo "== GitHub Actions, the runs on the merge commit 1771664 (main and the two tags)"
gh api "$R/actions/runs?head_sha=17716641e8bde45fea1ca297c8ec5b9403a138ee&per_page=20" --jq '.workflow_runs[] | "  \(.id) \(.name) \(.head_branch) \(.event) \(.status) \(.conclusion) created \(.created_at) updated \(.updated_at)"'
echo
echo "== GitHub Actions, the runs on the pull request #13 (head ed32d2c)"
gh api "$R/actions/runs?head_sha=ed32d2cb227da19e7eeafb582c980e180d07f575&per_page=20" --jq '.workflow_runs[] | "  \(.id) \(.name) \(.head_branch) \(.event) \(.status) \(.conclusion) created \(.created_at) updated \(.updated_at)"'
echo
echo "== /venv15p: gp-elite 1.5.0 installed from PyPI, its gp_elite/ against git show 1771664"
/venv15p/bin/python -I -c "import gp_elite, sys; print('  imports', gp_elite.__version__, 'from', gp_elite.__file__, 'python', sys.version.split()[0])"
SITE=/venv15p/lib/python3.11/site-packages/gp_elite
n=0; same=0
for f in $(git ls-tree -r --name-only 1771664 gp_elite/); do
  n=$((n+1)); a=$(git show 1771664:$f | sha256sum | cut -c1-64); b=$(sha256sum $SITE/${f#gp_elite/} | cut -c1-64)
  [ "$a" = "$b" ] && same=$((same+1)) || echo "  differs: $f"
done
echo "  $same of the $n files of gp_elite/ at 1771664 are identical in /venv15p"
echo "  files in /venv15p/gp_elite, __pycache__ aside: $(ls $SITE | grep -v __pycache__ | wc -l)"
DI=$(ls -d /venv15p/lib/python3.11/site-packages/gp_elite-1.5.0.dist-info)
echo "  $(basename $DI): INSTALLER $(cat $DI/INSTALLER 2>/dev/null), direct_url.json $( [ -e $DI/direct_url.json ] && echo present || echo 'absent (installed from an index, not from a file or a URL)')"
echo "  index settings of uv in this environment: UV_INDEX_URL=${UV_INDEX_URL:-unset}, UV_DEFAULT_INDEX=${UV_DEFAULT_INDEX:-unset}, UV_EXTRA_INDEX_URL=${UV_EXTRA_INDEX_URL:-unset} (unset: uv uses pypi.org)"
