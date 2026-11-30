"""M5 review 1: the 1.5.0 that the criteria and M1 compare with, as installed
in /venv15p (OUTSIDE the repository): are its files of gp_elite/ those of
main (1771664), of the published build (327b8c7) and of the second candidate
(96ce1b6) whose run a1_rel2 C2 uses? Read-only; imports nothing of gp_elite
(the files are read as bytes from site-packages).
    PYTHONDONTWRITEBYTECODE=1 python3 venv15p_check.py > venv15p_check.txt
"""
import glob
import hashlib
import os
import subprocess

REPO = "/home/user/gp-elite"
SP = glob.glob("/venv15p/lib/python3*/site-packages")


def git(*a):
    return subprocess.run(["git", "-C", REPO] + list(a), capture_output=True).stdout


if not SP:
    print("/venv15p not found")
    raise SystemExit
sp = SP[0]
pkg = os.path.join(sp, "gp_elite")
files = sorted(os.path.relpath(os.path.join(d, f), sp)
               for d, _, fs in os.walk(pkg) for f in fs
               if "__pycache__" not in d)
print("/venv15p (outside the repository): %d files under gp_elite/ (no __pycache__)" % len(files))
for commit in ("1771664", "327b8c7", "96ce1b6"):
    tree = sorted(git("ls-tree", "-r", "--name-only", commit, "gp_elite/").decode().split())
    same = sum(1 for f in files if open(os.path.join(sp, f), "rb").read()
               == git("show", "%s:%s" % (commit, f)))
    print("   against %s: %d files in its tree, %d of the installed equal" % (commit, len(tree), same))
dist = glob.glob(os.path.join(sp, "gp_elite-*.dist-info"))
for d in dist:
    print("dist-info: %s" % os.path.basename(d))
    for n in ("INSTALLER", "direct_url.json"):
        p = os.path.join(d, n)
        if os.path.exists(p):
            print("   %s: %s" % (n, open(p).read().strip()[:200]))
    meta = open(os.path.join(d, "METADATA"), encoding="utf-8").read()
    print("   METADATA Version: %s" % [l for l in meta.splitlines() if l.startswith("Version:")][0])
