#!/bin/bash
# M5, review 2: is gp_elite/ of 1771664 the 1.5.0 published on PyPI (and
# installed in /venv15p)? Is the wheel of the candidate (/venv151r) HEAD?
# Writes nothing in the repository but its output (s01_identity.txt).
set -u
REPO=/home/user/gp-elite
W=/tmp/m5r2/s01
rm -rf "$W"; mkdir -p "$W/pypi" "$W/pypi_unz" "$W/a1771664" "$W/head"
cd "$W"
REV=00f6209   # the HEAD named for the review
echo "== review 2, s01, $(date -u '+%Y-%m-%d %H:%M UTC'), reviewed $REV; HEAD of the branch now $(git -C $REPO rev-parse --short HEAD)"
echo "gp_elite/ and tests/ between $REV and the HEAD of now: $(git -C $REPO diff --stat $REV HEAD -- gp_elite tests | wc -l) lines of diff"
echo
echo "== 1. the wheel of 1.5.0 downloaded from PyPI now, against the SHA-256 recorded at publication"
/venv15s/bin/python -I -m pip download gp-elite==1.5.0 --no-deps --no-cache-dir -d "$W/pypi" -q 2>&1 | grep -v notice
sha256sum "$W"/pypi/*.whl | sed "s#$W/pypi/##"
grep "gp_elite-1.5.0-py3-none-any.whl" $REPO/benchmarks/results_1.5/release/publish/files.txt | sed 's/^/recorded: /'
/venv15s/bin/python -I -c "import zipfile,sys; zipfile.ZipFile(sys.argv[1]).extractall(sys.argv[2])" "$W"/pypi/*.whl "$W/pypi_unz"
git -C $REPO archive 1771664 gp_elite | tar -x -C "$W/a1771664"
git -C $REPO archive $REV gp_elite | tar -x -C "$W/head"
echo
echo "== 2. gp_elite/ of the PyPI wheel against gp_elite/ of 1771664"
if diff -r "$W/pypi_unz/gp_elite" "$W/a1771664/gp_elite"; then echo "identical: $(ls "$W/a1771664/gp_elite" | wc -l) files"; fi
echo
echo "== 3. /venv15p: its installed files against its RECORD, and against 1771664"
/venv15s/bin/python -I - <<'EOF'
import base64, csv, hashlib, os
site = "/venv15p/lib/python3.11/site-packages"
n = bad = 0
for path, h, size in csv.reader(open(os.path.join(site, "gp_elite-1.5.0.dist-info/RECORD"))):
    if not h or "__pycache__" in path or path.startswith(".."):
        continue
    algo, val = h.split("=", 1)
    data = open(os.path.join(site, path), "rb").read()
    d = base64.urlsafe_b64encode(hashlib.new(algo, data).digest()).rstrip(b"=").decode()
    n += 1
    bad += (d != val or int(size) != len(data))
print("RECORD of /venv15p: %d files checked, %d differ" % (n, bad))
print("direct_url.json (an install from a file or URL):",
      os.path.exists(os.path.join(site, "gp_elite-1.5.0.dist-info/direct_url.json")))
EOF
if diff -r -x __pycache__ /venv15p/lib/python3.11/site-packages/gp_elite "$W/a1771664/gp_elite"; then echo "/venv15p gp_elite/ == 1771664 gp_elite/"; fi
echo
echo "== 4. /venv151r (the wheel of the candidate) and the working tree against $REV"
if diff -r -x __pycache__ /venv151r/lib/python3.11/site-packages/gp_elite "$W/head/gp_elite"; then echo "/venv151r gp_elite/ == $REV gp_elite/"; fi
if diff -r -x __pycache__ $REPO/gp_elite "$W/head/gp_elite"; then echo "working tree gp_elite/ == $REV gp_elite/"; fi
echo "gp_elite/ and tests/ between f3eb5d3 (the candidate) and $REV: $(git -C $REPO diff --stat f3eb5d3 $REV -- gp_elite tests | wc -l) lines of diff"
echo "tests/test_corrections_1_5_1.py between 2ce686a (written first) and $REV: $(git -C $REPO diff --stat 2ce686a $REV -- tests/test_corrections_1_5_1.py | wc -l) lines of diff"
echo
echo "== 5. the versions each environment imports (run from $W)"
for v in /venv15p /venv151r /venv15s; do
  PYTHONDONTWRITEBYTECODE=1 $v/bin/python -I -c "import gp_elite, sys; print('$v', gp_elite.__version__, gp_elite.__file__, sys.version.split()[0])"
done
echo
echo "== 6. what each correction commit touches in gp_elite/"
for c in 1dc3886 792e24e 0cad0c4 2c258f2 cedd715 6a34791 3cae5f7 f3eb5d3; do
  echo "$c $(git -C $REPO show --format= --numstat $c -- gp_elite | awk '{printf "%s(+%s -%s) ", $3, $1, $2}')"
done
