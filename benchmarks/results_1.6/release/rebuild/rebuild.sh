#!/bin/sh
# The machine of the release, rebuilt after the restart of the container on
# 4 December 2026 (between 06:36 and 11:05 UTC), which erased everything
# outside the repository: M2 under way (its records, never read), the
# environments, the files of the candidate and the data cache. Rebuilt as
# ../build.sh and the campaigns left them, and set beside what M1 recorded
# (../environments.txt):
# 1. the wheel and the source archive of 22cfebd, built as ../build.sh
#    builds them (uv build on a clean export), in the same folder, their
#    SHA-256 beside M1's;
# 2. /venv16r, /venv16rx and /venv151p on /usr/bin/python3.11, each with
#    the packages its freeze in ../environments.txt lists, then the wheel of
#    the candidate, or gp-elite 1.5.1 from PyPI, without dependencies; each
#    freeze compared with M1's, line for line;
# 3. the wheel of 1.5.1 as published on PyPI, its SHA-256 beside M1's, and
#    the gp_elite/ files of /venv151p against it;
# 4. the Pythons of M4, 3.9.25 and 3.14.6 (uv python install);
# 5. the data cache of the campaigns, /home/user/rel14_m2_run/benchmarks/
#    _pmlb_cache, where the drivers of M2 and M3 take it: the 124 files of
#    PMLB the benches use (the 117 of the frozen test set and the 7 of
#    pmlb_frozen.py), downloaded, each checked against the SHA-256 its
#    loader pins, as at every load during the benches.
#   sh rebuild.sh > rebuild.txt 2>&1
C=22cfebd
D=$(cd "$(dirname "$0")" && pwd)
R=$(dirname "$D")
E=$R/environments.txt
S=/tmp/claude-0/-home-user/bc0c332b-bd15-5108-8e98-a0d2a0e03650/scratchpad/rel16
echo "--- rebuild $(date -u +%Y-%m-%dT%H:%M:%SZ), $(lscpu | grep 'Model name' | sed 's/  */ /g'), $(nproc) cores, kernel $(uname -r), up since $(uptime -s)"
lscpu > $D/machine_$(date -u +%Y%m%dT%H%M).txt

echo "== 1. the files of the candidate, rebuilt from $C, then as M1 recorded them"
rm -rf $S && mkdir -p $S/src && (cd /home/user/gp-elite && git archive $C) | tar -x -C $S/src
(cd $S/src && uv build -q > $S/build.log 2>&1)
W=$S/src/dist/gp_elite-1.6.0-py3-none-any.whl
(cd $S/src/dist && sha256sum gp_elite-1.6.0-py3-none-any.whl gp_elite-1.6.0.tar.gz)
grep -E "^[0-9a-f]{64}  gp_elite-1.6.0" $E

echo "== 2. the environments, from the freezes of M1"
python3 - "$E" "$D" <<'EOF'
import re, sys
sections, cur = {}, None
for line in open(sys.argv[1], encoding="utf-8").read().split("\n"):
    m = re.match(r"== (/venv\w+) \(", line)
    if m:
        cur = m.group(1)
        sections[cur] = []
        continue
    if line.startswith("=="):
        cur = None
        continue
    if cur and line.strip():
        sections[cur].append(line)
for v in ("/venv16r", "/venv16rx", "/venv151p"):
    with open("%s/freeze_m1_%s.txt" % (sys.argv[2], v[1:]), "w") as fh:
        fh.write("\n".join(sections[v]) + "\n")
    with open("%s/req_%s.txt" % (sys.argv[2], v[1:]), "w") as fh:
        fh.write("\n".join(l for l in sections[v] if not l.startswith("gp-elite")) + "\n")
    print(v, len(sections[v]), "packages in the freeze of M1")
EOF
for V in /venv16r /venv16rx /venv151p; do
  rm -rf $V
  uv venv -q --python /usr/bin/python3.11 $V
  uv pip install -q --python $V/bin/python -r $D/req_${V#/}.txt
done
uv pip install -q --python /venv16r/bin/python --no-deps $W
uv pip install -q --python /venv16rx/bin/python --no-deps $W
uv pip install -q --python /venv151p/bin/python --no-deps gp-elite==1.5.1
for V in /venv16r /venv16rx /venv151p; do
  uv pip freeze --python $V/bin/python 2>/dev/null > $D/freeze_rebuilt_${V#/}.txt
  if diff $D/freeze_m1_${V#/}.txt $D/freeze_rebuilt_${V#/}.txt > /dev/null; then
    echo "$V ($($V/bin/python -V)): the same $(wc -l < $D/freeze_rebuilt_${V#/}.txt) packages as in M1, gp_elite $(cd /tmp && $V/bin/python -I -c 'import gp_elite; print(gp_elite.__version__, gp_elite.__file__)')"
  else
    echo "$V: DIFFERENT from M1:"; diff $D/freeze_m1_${V#/}.txt $D/freeze_rebuilt_${V#/}.txt
  fi
done
echo "the gp_elite/ files of the wheel equal to those of $C:"
/venv16r/bin/python - "$W" "$C" <<'EOF'
import subprocess, sys, zipfile
whl, commit = sys.argv[1], sys.argv[2]
z = zipfile.ZipFile(whl)
names = sorted(n for n in z.namelist() if n.startswith("gp_elite/"))
same = sum(z.read(n) == subprocess.run(["git", "-C", "/home/user/gp-elite", "show", "%s:%s" % (commit, n)],
                                       capture_output=True).stdout for n in names)
print("%d files, %d equal to the commit" % (len(names), same))
EOF

echo "== 3. the wheel of 1.5.1 published on PyPI, then as M1 recorded it, and /venv151p against it"
P=/home/user/release_151/gp_elite-1.5.1-py3-none-any.whl
mkdir -p /home/user/release_151
U=$(curl -sS https://pypi.org/pypi/gp-elite/1.5.1/json | python3 -c "import json, sys; print([u['url'] for u in json.load(sys.stdin)['urls'] if u['filename'].endswith('.whl')][0])")
curl -sS -o $P "$U"
sha256sum $P | cut -c1-64
grep -o "wheel published ([0-9a-f]*)" $E
(cd /tmp && /venv151p/bin/python -I - "$P") <<'EOF'
import os, sys, zipfile
import gp_elite
z = zipfile.ZipFile(sys.argv[1])
root = os.path.dirname(os.path.dirname(gp_elite.__file__))
names = sorted(n for n in z.namelist() if n.startswith("gp_elite/"))
same = sum(z.read(n) == open(os.path.join(root, n), "rb").read() for n in names)
print("%d files, %d identical in /venv151p" % (len(names), same))
EOF

echo "== 4. the Pythons of M4"
uv python install -q 3.9.25 3.14.6
for p in /root/.local/share/uv/python/cpython-3.9.25-linux-x86_64-gnu/bin/python3.9 \
         /usr/bin/python3.11 \
         /root/.local/share/uv/python/cpython-3.14.6-linux-x86_64-gnu/bin/python3.14; do
  echo "$p: $($p -V 2>&1)"
done

echo "== 5. the data cache of the campaigns"
K=/home/user/rel14_m2_run
rm -rf $K && mkdir -p $K && (cd /home/user/gp-elite && git archive fdc4f9e benchmarks) | tar -x -C $K
(cd /tmp && /venv151p/bin/python -I - "$K/benchmarks") <<'EOF'
import os, sys
sys.path.insert(0, sys.argv[1])
import pmlb_frozen
import test_set
n = 0
for name in sorted(test_set.manifest()["datasets"]):
    test_set.load_frame(name)       # downloaded once, checked against the manifest
    n += 1
for name in sorted(pmlb_frozen.SHA256):
    pmlb_frozen.load_frame(name)    # downloaded once, checked against its pin
    n += 1
files = sorted(os.listdir(test_set.CACHE))
print("%d datasets loaded and checked; %d files in %s" % (n, len(files), test_set.CACHE))
EOF
echo "--- rebuild ends $(date -u +%Y-%m-%dT%H:%M:%SZ)"
