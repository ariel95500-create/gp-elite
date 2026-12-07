#!/bin/sh
# The files to publish of 1.6.0 "Sieve", built from the commit of gate 18,
# as for 1.5.1 (../../../results_1.5.1/release/publish/build.sh): uv build
# from a clean export (git archive), with SOURCE_DATE_EPOCH set to the time
# of that commit, so that the wheel can be built again to the byte
# (../rebuild/reproducible.sh); the 29 files of gp_elite/ in the wheel
# compared with those of the candidate M1 measured (../environments.txt);
# twine check --strict; the wheel installed alone in a fresh environment,
# with the packages of /venv16r (../rebuild/req_venv16r.txt), and imported.
#   sh build.sh <commit> > build.out 2>&1
C=$1
D=$(cd "$(dirname "$0")" && pwd)
S=/tmp/claude-0/-home-user/bc0c332b-bd15-5108-8e98-a0d2a0e03650/scratchpad/rel160pub
T=$(git -C /home/user/gp-elite log -1 --format=%ct $C)
rm -rf $S && mkdir -p $S/src && (cd /home/user/gp-elite && git archive $C) | tar -x -C $S/src
cd $S/src && SOURCE_DATE_EPOCH=$T uv build -q > $S/build.log 2>&1
W=$S/src/dist/gp_elite-1.6.0-py3-none-any.whl
E=$D/files.txt
echo "The files to publish of 1.6.0 \"Sieve\": commit $C, built with uv build from a clean export (git archive), SOURCE_DATE_EPOCH=$T ($(date -u -d @$T +'%d %B %Y at %H:%M:%S UTC'), the time of the commit), on $(date -u +'%d %B %Y at %H:%M UTC')." > $E
echo >> $E
(cd $S/src/dist && sha256sum gp_elite-1.6.0-py3-none-any.whl gp_elite-1.6.0.tar.gz) >> $E
echo >> $E
echo "== the files of gp_elite/ in the wheel against those of the candidate M1 measured (../environments.txt)" >> $E
python3 - "$W" "$D/../environments.txt" >> $E <<'PYEOF'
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
print("%d files in the wheel, %d in the candidate, %d identical" % (len(names), len(want), len(same)))
for n in names:
    if n not in same:
        print("   DIFFERENT:", n)
meta = [n for n in z.namelist() if n.endswith("METADATA")]
print("METADATA:", meta[0], "%d bytes" % len(z.read(meta[0])))
PYEOF
echo >> $E
echo "== twine check --strict" >> $E
(cd $S/src/dist && uvx twine check --strict gp_elite-1.6.0* 2>&1 | grep -v "UV_NATIVE_TLS\|Downloading\|Downloaded\|Installed") >> $E
echo >> $E
echo "== the wheel alone in a fresh environment (/venv160pub), with the packages of /venv16r" >> $E
rm -rf /venv160pub && uv venv -q --python /usr/bin/python3.11 /venv160pub
uv pip install -q --python /venv160pub/bin/python -r $D/../rebuild/req_venv16r.txt
uv pip install -q --python /venv160pub/bin/python --no-deps $W
(cd $S && /venv160pub/bin/python -I -c "import platform, gp_elite; print('imports', gp_elite.__version__, 'from', gp_elite.__file__, 'under Python', platform.python_version())") >> $E 2>&1
echo "built: $(grep identical $E)"
