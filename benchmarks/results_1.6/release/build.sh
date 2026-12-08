#!/bin/sh
# The release candidate of 1.6.0 (../PLAN_RELEASE_1.6.md, "The release
# candidate"), as the candidates of 1.5.1 (../../results_1.5.1/release/
# candidate2/build.sh): its wheel and source archive, built with uv build
# from a clean export (git archive) of the commit given; twine check
# --strict on both; the environments /venv16r (the wheel alone, --no-deps,
# with the packages of /venv14p) and /venv16rx (the same, with the packages
# of /venv14rx, which the scripts of M3 use); the gp_elite/ of 1.5.1 from
# PyPI (/venv151p) checked against the wheel published; and
# environments.txt. The files stay in $S/src/dist for M4. The check of
# 1.5.1 runs from /tmp and isolated (-I), so that it imports the gp_elite of
# /venv151p and not the source tree of the candidate.
#   sh build.sh <commit>
C=$1
D=$(cd "$(dirname "$0")" && pwd)
S=/tmp/claude-0/-home-user/bc0c332b-bd15-5108-8e98-a0d2a0e03650/scratchpad/rel16
rm -rf $S && mkdir -p $S/src && (cd /home/user/gp-elite && git archive $C) | tar -x -C $S/src
cd $S/src && uv build -q > $S/build.log 2>&1
W=$S/src/dist/gp_elite-1.6.0-py3-none-any.whl
P=/home/user/release_151/gp_elite-1.5.1-py3-none-any.whl
/venv14p/bin/python -m pip freeze 2>/dev/null | grep -v "^gp-elite" > $S/req14p.txt
/venv14rx/bin/python -m pip freeze 2>/dev/null | grep -v "^gp-elite" > $S/req14rx.txt
for V in /venv16r:$S/req14p.txt /venv16rx:$S/req14rx.txt; do
  rm -rf ${V%%:*}
  uv venv -q --python /usr/bin/python3.11 ${V%%:*}
  uv pip install -q --python ${V%%:*}/bin/python -r ${V##*:}
  uv pip install -q --python ${V%%:*}/bin/python --no-deps $W
done
E=$D/environments.txt
echo "The release candidate of 1.6.0: commit $C, built with uv build from a clean export (git archive) on $(date -u +'%d %B %Y at %H:%M UTC')." > $E
echo >> $E
(cd $S/src/dist && sha256sum gp_elite-1.6.0-py3-none-any.whl gp_elite-1.6.0.tar.gz) >> $E
echo >> $E
echo "== twine check --strict" >> $E
(cd $S/src/dist && uvx twine check --strict gp_elite-1.6.0* 2>&1 | grep -v UV_NATIVE_TLS) >> $E
for V in /venv16r /venv16rx /venv151p; do
  echo >> $E
  echo "== $V ($($V/bin/python -V)), gp_elite from $($V/bin/python -I -c 'import gp_elite; print(gp_elite.__version__, gp_elite.__file__)')" >> $E
  uv pip freeze --python $V/bin/python 2>/dev/null >> $E
done
echo >> $E
echo "== the files of gp_elite/ in the wheel (SHA-256), and whether each equals the file of $C" >> $E
/venv16r/bin/python - "$W" "$C" >> $E <<'EOF'
import hashlib, subprocess, sys, zipfile
whl, commit = sys.argv[1], sys.argv[2]
z = zipfile.ZipFile(whl)
names = sorted(n for n in z.namelist() if n.startswith("gp_elite/"))
same = 0
for n in names:
    data = z.read(n)
    ref = subprocess.run(["git", "-C", "/home/user/gp-elite", "show", "%s:%s" % (commit, n)],
                         capture_output=True).stdout
    eq = data == ref
    same += eq
    print(hashlib.sha256(data).hexdigest(), n, "same" if eq else "DIFFERENT")
print("%d files, %d equal to the commit" % (len(names), same))
EOF
echo >> $E
echo "== 1.5.1 from PyPI (/venv151p): its gp_elite/ files against those of the wheel published ($(sha256sum $P | cut -c1-64))" >> $E
(cd /tmp && /venv151p/bin/python -I - "$P") >> $E <<'EOF'
import os, sys, zipfile
import gp_elite
z = zipfile.ZipFile(sys.argv[1])
root = os.path.dirname(os.path.dirname(gp_elite.__file__))
names = sorted(n for n in z.namelist() if n.startswith("gp_elite/"))
same = sum(z.read(n) == open(os.path.join(root, n), "rb").read() for n in names)
print("%d files, %d identical in /venv151p" % (len(names), same))
EOF
echo "built: $(grep -c 'same$' $E) files the same; $(tail -1 $E)"
