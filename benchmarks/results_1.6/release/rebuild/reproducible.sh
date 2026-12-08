#!/bin/sh
# The files of the candidate rebuilt by rebuild.sh hold the same 29 files of
# gp_elite/ as M1's, all equal to those of 22cfebd, but they are not the
# same bytes: the build writes the time it runs into both archives (the
# dates of the entries of the wheel, those of the files the source archive
# generates), so no later build can give M1's bytes again. They are built
# here with SOURCE_DATE_EPOCH set to the time of the commit, so that a build
# made after another restart gives the same bytes: twice, in two folders,
# the two compared, then put where ../build.sh puts them ($S/src/dist, the
# path the freezes of the environments name) and installed again in
# /venv16r and /venv16rx, without dependencies, their freezes compared with
# M1's once more.
#   sh reproducible.sh > reproducible.txt 2>&1
C=22cfebd
D=$(cd "$(dirname "$0")" && pwd)
S=/tmp/claude-0/-home-user/bc0c332b-bd15-5108-8e98-a0d2a0e03650/scratchpad/rel16
T=$(git -C /home/user/gp-elite log -1 --format=%ct $C)
echo "--- $(date -u +%Y-%m-%dT%H:%M:%SZ): $C built twice with SOURCE_DATE_EPOCH=$T ($(date -u -d @$T +%Y-%m-%dT%H:%M:%SZ), the time of the commit)"
for k in 1 2; do
  rm -rf $S/b$k && mkdir -p $S/b$k/src && (cd /home/user/gp-elite && git archive $C) | tar -x -C $S/b$k/src
  (cd $S/b$k/src && SOURCE_DATE_EPOCH=$T uv build -q > $S/b$k/build.log 2>&1)
  (cd $S/b$k/src/dist && sha256sum gp_elite-1.6.0-py3-none-any.whl gp_elite-1.6.0.tar.gz)
done
# The wheel must be the same bytes. The source archive cannot be: setuptools
# leaves SOURCE_DATE_EPOCH aside for it, and writes the time of the build in
# its gzip header and on the files and folders it generates (PKG-INFO,
# setup.cfg, the egg-info); its members must hold the same bytes.
cmp -s $S/b1/src/dist/gp_elite-1.6.0-py3-none-any.whl $S/b2/src/dist/gp_elite-1.6.0-py3-none-any.whl \
  && echo "the wheel: the same bytes in both builds" \
  || { echo "the wheel DIFFERS between the two builds: stop"; exit 1; }
python3 - $S/b1/src/dist/gp_elite-1.6.0.tar.gz $S/b2/src/dist/gp_elite-1.6.0.tar.gz <<'EOF' || exit 1
import sys, tarfile
a, b = tarfile.open(sys.argv[1]), tarfile.open(sys.argv[2])
ma, mb = a.getmembers(), b.getmembers()
same = [x.name == y.name and x.mode == y.mode and x.size == y.size
        and (not x.isfile() or a.extractfile(x).read() == b.extractfile(y).read())
        for x, y in zip(ma, mb)]
dates = sum(x.mtime != y.mtime for x, y in zip(ma, mb))
print("the source archive: %d members in each, %d with the same name, mode and bytes, in the same "
      "order; %d dated with the time of the build" % (len(ma), sum(same), dates))
sys.exit(0 if len(ma) == len(mb) and all(same) else 1)
EOF
rm -rf $S/src/dist && mkdir -p $S/src/dist && cp $S/b1/src/dist/gp_elite-1.6.0* $S/src/dist/
W=$S/src/dist/gp_elite-1.6.0-py3-none-any.whl
uvx twine check --strict $S/src/dist/gp_elite-1.6.0* 2>&1 | grep -v UV_NATIVE_TLS
for V in /venv16r /venv16rx; do
  uv pip install -q --python $V/bin/python --no-deps --reinstall $W
  uv pip freeze --python $V/bin/python 2>/dev/null > $S/freeze_${V#/}.txt
  if diff $D/freeze_m1_${V#/}.txt $S/freeze_${V#/}.txt > /dev/null; then
    echo "$V: the same packages as in M1, gp_elite $(cd /tmp && $V/bin/python -I -c 'import gp_elite; print(gp_elite.__version__, gp_elite.__file__)')"
  else
    echo "$V: DIFFERENT from M1:"; diff $D/freeze_m1_${V#/}.txt $S/freeze_${V#/}.txt
  fi
done
/venv16r/bin/python - "$W" "$C" <<'EOF'
import hashlib, os, subprocess, sys, zipfile
whl, commit = sys.argv[1], sys.argv[2]
z = zipfile.ZipFile(whl)
names = sorted(n for n in z.namelist() if n.startswith("gp_elite/"))
same = sum(z.read(n) == subprocess.run(["git", "-C", "/home/user/gp-elite", "show", "%s:%s" % (commit, n)],
                                       capture_output=True).stdout for n in names)
print("the wheel: %d files of gp_elite/, %d equal to the commit" % (len(names), same))
for v in ("/venv16r", "/venv16rx"):
    root = "%s/lib/python3.11/site-packages" % v
    inst = sum(z.read(n) == open(os.path.join(root, n), "rb").read() for n in names)
    print("%s: %d of them identical to the installed files" % (v, inst))
EOF
echo "--- end $(date -u +%Y-%m-%dT%H:%M:%SZ)"
