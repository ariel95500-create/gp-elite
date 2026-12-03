#!/bin/sh
# The files to publish of 1.5.1, built again from the commit of gate 16, as
# for 1.5.0: uv build from a clean export (git archive); the 29 files of
# gp_elite/ in the wheel compared with those of the second candidate, which
# M1 and M4 measured (../candidate2/environments.txt); twine check --strict;
# the wheel installed alone in a fresh environment, with the packages of
# /venv14p, and imported.
#   sh build.sh <commit>
C=$1
D=$(cd "$(dirname "$0")" && pwd)
S=/tmp/claude-0/-home-user/bc0c332b-bd15-5108-8e98-a0d2a0e03650/scratchpad/rel151pub
rm -rf $S && mkdir -p $S/src && (cd /home/user/gp-elite && git archive $C) | tar -x -C $S/src
cd $S/src && uv build -q > $S/build.log 2>&1
W=$S/src/dist/gp_elite-1.5.1-py3-none-any.whl
E=$D/files.txt
echo "The files to publish of 1.5.1 \"Grout\": commit $C, built with uv build from a clean export (git archive) on $(date -u +'%d %B %Y at %H:%M UTC')." > $E
echo >> $E
(cd $S/src/dist && sha256sum gp_elite-1.5.1-py3-none-any.whl gp_elite-1.5.1.tar.gz) >> $E
echo >> $E
echo "== the files of gp_elite/ in the wheel against those of the second candidate (../candidate2/environments.txt)" >> $E
python3 - "$W" "$D/../candidate2/environments.txt" >> $E <<'PYEOF'
import hashlib, sys, zipfile
whl, ref = sys.argv[1], sys.argv[2]
want = {}
for line in open(ref):
    parts = line.split()
    if len(parts) >= 2 and parts[1].startswith("gp_elite/"):
        want[parts[1]] = parts[0]
z = zipfile.ZipFile(whl)
names = sorted(n for n in z.namelist() if n.startswith("gp_elite/"))
same = [n for n in names if hashlib.sha256(z.read(n)).hexdigest() == want.get(n)]
print("%d files in the wheel, %d in the second candidate, %d identical" % (len(names), len(want), len(same)))
for n in names:
    if n not in same:
        print("   DIFFERENT:", n)
meta = [n for n in z.namelist() if n.endswith("METADATA")]
print("METADATA:", meta[0], "%d bytes" % len(z.read(meta[0])))
PYEOF
echo >> $E
echo "== twine check --strict" >> $E
(cd $S/src/dist && uvx twine check --strict gp_elite-1.5.1* 2>&1 | grep -v UV_NATIVE_TLS) >> $E
echo >> $E
echo "== the wheel alone in a fresh environment (/venv151pub), with the packages of /venv14p" >> $E
/venv14p/bin/python -m pip freeze 2>/dev/null | grep -v "^gp-elite" > $S/req14p.txt
rm -rf /venv151pub && uv venv -q --python /usr/bin/python3.11 /venv151pub
uv pip install -q --python /venv151pub/bin/python -r $S/req14p.txt
uv pip install -q --python /venv151pub/bin/python --no-deps $W
(cd $S && /venv151pub/bin/python -I -c "import platform, gp_elite; print('imports', gp_elite.__version__, 'from', gp_elite.__file__, 'under Python', platform.python_version())") >> $E 2>&1
echo "built: $(grep identical $E)"
