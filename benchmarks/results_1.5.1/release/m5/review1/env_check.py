"""M5 review 1: check release/environments.txt against the files of the
commits, and the claims of the release README on what the candidate changes.

Read-only: git show / git diff, hashlib, zipfile, tarfile; imports nothing of
gp_elite. The wheel and the source archive are read OUTSIDE the repository
(the scratchpad folder where build.sh built them), if they are still there.
    PYTHONDONTWRITEBYTECODE=1 python3 env_check.py > env_check.txt
"""
import hashlib
import os
import re
import subprocess
import tarfile
import zipfile

REPO = "/home/user/gp-elite"
ENV = os.path.join(REPO, "benchmarks/results_1.5.1/release/environments.txt")
DIST = ("/tmp/claude-0/-home-user/bc0c332b-bd15-5108-8e98-a0d2a0e03650/"
        "scratchpad/rel151/src/dist")


def git(*a):
    return subprocess.run(["git", "-C", REPO] + list(a), capture_output=True).stdout


def sha(b):
    return hashlib.sha256(b).hexdigest()


text = open(ENV, encoding="utf-8").read()
listed = re.findall(r"^([0-9a-f]{64}) (gp_elite/\S+) (same|DIFFERENT)$", text, re.M)
art = dict((n, h) for h, n in re.findall(r"^([0-9a-f]{64})  (\S+)$", text, re.M))
print("environments.txt: %d files of gp_elite/ listed, %d marked same" %
      (len(listed), sum(1 for x in listed if x[2] == "same")))

# 1. each listed SHA-256 against the file of f3eb5d3
tree = sorted(l.decode() for l in git("ls-tree", "-r", "--name-only", "f3eb5d3", "gp_elite/").split())
ok = 0
for h, n, _ in listed:
    ok += sha(git("show", "f3eb5d3:" + n)) == h
print("files of gp_elite/ in the tree of f3eb5d3: %d; listed: %d; same names: %s"
      % (len(tree), len(listed), tree == sorted(n for _, n, _ in listed)))
print("listed SHA-256 equal to the file of f3eb5d3: %d of %d" % (ok, len(listed)))

# 2. the candidate against the commit of the criteria (3cae5f7) and HEAD
for a, b in (("3cae5f7", "f3eb5d3"), ("f3eb5d3", "00f6209")):
    d = git("diff", "--name-only", a, b).decode().split()
    print("files changed %s..%s: %d; of them outside benchmarks/ and docs/: %s"
          % (a, b, len(d), [x for x in d if not x.startswith(("benchmarks/", "docs/"))]))
print("f3eb5d3 itself changes: %s" % git("show", "--name-only", "--format=", "f3eb5d3").decode().split())
d = git("diff", "3cae5f7", "f3eb5d3", "--", "gp_elite/").decode()
print("diff of gp_elite/ 3cae5f7..f3eb5d3, the changed lines:")
for l in d.splitlines():
    if l.startswith(("+", "-")) and not l.startswith(("+++", "---")):
        print("   " + l)

# 3. the wheel and the source archive, OUTSIDE the repository
if os.path.isdir(DIST):
    for name in ("gp_elite-1.5.1-py3-none-any.whl", "gp_elite-1.5.1.tar.gz"):
        p = os.path.join(DIST, name)
        h = sha(open(p, "rb").read())
        print("%s: SHA-256 %s, as listed: %s" % (name, h[:16], h == art.get(name)))
    z = zipfile.ZipFile(os.path.join(DIST, "gp_elite-1.5.1-py3-none-any.whl"))
    names = sorted(n for n in z.namelist() if n.startswith("gp_elite/"))
    same = sum(1 for h, n, _ in listed if n in names and sha(z.read(n)) == h)
    print("the wheel: %d files of gp_elite/; listed SHA-256 equal to the wheel's: %d"
          % (len(names), same))
    meta = [n for n in z.namelist() if n.endswith("METADATA")]
    m = z.read(meta[0]).decode()
    print("wheel METADATA: Version %s" % re.search(r"^Version: (\S+)", m, re.M).group(1))
    t = tarfile.open(os.path.join(DIST, "gp_elite-1.5.1.tar.gz"))
    tn = [n for n in t.getnames() if "/gp_elite/" in n and n.endswith(".py")]
    eq = 0
    for n in tn:
        rel = n.split("/", 1)[1]
        eq += t.extractfile(n).read() == git("show", "f3eb5d3:" + rel)
    print("the source archive: %d .py files of gp_elite/, equal to f3eb5d3: %d" % (len(tn), eq))
else:
    print("the dist folder is gone: the SHA-256 of the wheel and archive not recomputed")
